"""Serve the gateway web page and its two JSON endpoints."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import ipaddress
import json
import logging
from pathlib import Path
from typing import Callable


LOG = logging.getLogger("web-ui.http")
STATIC = Path(__file__).with_name("static")
ASSETS = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
}
MAX_BODY_BYTES = 1024
CONTENT_SECURITY_POLICY = "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"

Snapshot = Callable[[], dict]
SendFan = Callable[[bool], dict | None]


def envelope(data: dict | None = None, error: str | None = None) -> dict:
    return {"success": error is None, "data": data, "error": error}


def _is_loopback(host: str) -> bool:
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return host == "localhost"


def _make_handler(snapshot: Snapshot, send_fan: SendFan, allowed_hosts: frozenset[str] | None):
    class Handler(BaseHTTPRequestHandler):
        server_version = "GatewayWebUI"

        def do_GET(self) -> None:
            if not self._host_allowed():
                return
            if self.path == "/api/state":
                self._send_json(200, envelope(data=snapshot()))
                return
            asset = ASSETS.get(self.path)
            if asset is None:
                self._send_json(404, envelope(error="not_found"))
                return
            name, content_type = asset
            self._send(200, content_type, (STATIC / name).read_bytes())

        def do_POST(self) -> None:
            if not self._host_allowed():
                return
            if self.path != "/api/fan":
                self._send_json(404, envelope(error="not_found"))
                return
            # A page on another site can only send "simple" content types without
            # a CORS preflight, so requiring JSON keeps it from switching the fan.
            if self.headers.get_content_type() != "application/json":
                self._send_json(415, envelope(error="json_required"))
                return
            length = self._content_length()
            if length is None or length > MAX_BODY_BYTES:
                self._send_json(413, envelope(error="body_too_large"))
                return
            on = self._read_on(length)
            if on is None:
                self._send_json(400, envelope(error="body_requires_boolean_on"))
                return
            self._send_fan_result(send_fan(on))

        def _send_fan_result(self, result: dict | None) -> None:
            if result is None:
                self._send_json(504, envelope(error="adapter_timeout"))
            elif result.get("success") is True:
                self._send_json(200, envelope(data={"fan_on": result.get("fan_on")}))
            else:
                self._send_json(502, envelope(error=str(result.get("error") or "adapter_error")))

        def _content_length(self) -> int | None:
            try:
                length = int(self.headers.get("Content-Length", ""))
            except ValueError:
                return None
            return length if length >= 0 else None

        def _read_on(self, length: int) -> bool | None:
            try:
                body = json.loads(self.rfile.read(length))
            except (ValueError, UnicodeError):
                return None
            on = body.get("on") if isinstance(body, dict) else None
            return on if isinstance(on, bool) else None

        def _host_allowed(self) -> bool:
            if allowed_hosts is None or self.headers.get("Host", "") in allowed_hosts:
                return True
            self._send_json(403, envelope(error="forbidden_host"))
            return False

        def _send_json(self, status: int, body: dict) -> None:
            self._send(status, "application/json", json.dumps(body, ensure_ascii=False).encode())

        def _send(self, status: int, content_type: str, body: bytes) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Security-Policy", CONTENT_SECURITY_POLICY)
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format: str, *args) -> None:
            LOG.debug("%s %s", self.address_string(), format % args)

    return Handler


class _Server(ThreadingHTTPServer):
    daemon_threads = True


def build_server(host: str, port: int, snapshot: Snapshot, send_fan: SendFan) -> ThreadingHTTPServer:
    """Bind the server; the caller runs serve_forever().

    On a loopback address the Host header must name this machine, which blocks
    DNS-rebinding pages. On a LAN address any Host is accepted.
    """
    server = _Server((host, port), BaseHTTPRequestHandler)
    allowed_hosts = None
    if _is_loopback(host):
        allowed_hosts = frozenset(f"{name}:{server.server_port}" for name in ("127.0.0.1", "localhost", "[::1]"))
    server.RequestHandlerClass = _make_handler(snapshot, send_fan, allowed_hosts)
    return server
