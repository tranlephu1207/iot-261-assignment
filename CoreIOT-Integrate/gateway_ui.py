"""Serve the local Gateway monitor using only Python and paho-mqtt."""

import argparse
from collections import deque
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
from threading import Lock, RLock
from types import SimpleNamespace

from demo_gateway import ENV_DEVICE, FAN_DEVICE, RPC_TOPIC, GatewayDemo, parse_measurements


WEB = Path(__file__).with_name("gateway_web")


class PreviewGateway(GatewayDemo):
    """Run the same RPC handling without opening an MQTT connection."""

    def publish(self, topic, payload):
        self.event("tx", topic, payload)
        return True


class Monitor:
    def __init__(self):
        self.events = deque(maxlen=200)
        self.event_lock = Lock()
        self.lock = RLock()
        self.sequence = 0
        self.gateway = None
        self.mode = "idle"
        self.last_sample = None
        self.demo_id = 0

    def record(self, direction, label, payload=None):
        with self.event_lock:
            self.sequence += 1
            self.events.append({
                "id": self.sequence, "time": datetime.now().strftime("%H:%M:%S.%f")[:-3],
                "mode": self.mode, "direction": direction, "label": label, "payload": payload,
            })

    def stop(self):
        if self.gateway and self.mode == "live":
            self.gateway.client.disconnect()
            self.gateway.client.loop_stop()
        self.gateway = None
        self.mode = "idle"
        self.last_sample = None

    def connect(self, body):
        mode = body.get("mode")
        if mode == "preview":
            self.stop()
            self.mode = mode
            self.gateway = PreviewGateway("", False, self.record)
            self.gateway.status = "connected"
            self.record("system", "Simulating the whole flow on this machine.")
            return
        if mode != "live":
            raise ValueError("Choose a connection mode.")
        token = (body.get("token") or os.getenv("COREIOT_GATEWAY_TOKEN", "")).strip()
        host = body.get("host", "").strip()
        port = body.get("port")
        tls = body.get("tls", False)
        if not token:
            raise ValueError("Enter the Gateway access token.")
        if not host or any(char.isspace() or char in "/:@\\" for char in host):
            raise ValueError("Enter the MQTT host name, e.g. app.coreiot.io.")
        if type(port) is not int or not 1 <= port <= 65535 or type(tls) is not bool:
            raise ValueError("The MQTT port or TLS option is not valid.")
        self.stop()
        self.mode = mode
        self.gateway = GatewayDemo(token, tls, self.record)
        self.record("system", f"Connecting over {'MQTTS' if tls else 'MQTT'} to {host}:{port}.")
        self.gateway.client.connect_async(host, port, keepalive=30)
        self.gateway.client.loop_start()

    def send(self, body):
        if not self.gateway or self.gateway.status != "connected":
            raise ValueError("Connect the Gateway or start the simulation first.")
        fields = [body.get(key) for key in ("temperature", "humidity", "pm25")]
        if any(not isinstance(value, str) or len(value.split()) != 1 for value in fields):
            raise ValueError("Enter all three readings.")
        values = parse_measurements(" ".join(fields))
        if not self.gateway.send_telemetry(ENV_DEVICE, values):
            raise ValueError("The Gateway could not send the message.")
        self.last_sample = values
        if self.mode == "preview":
            temperature = values["temperature"]
            if temperature > 30 or temperature < 29:
                self.demo_id += 1
                rpc = {"device": FAN_DEVICE, "data": {
                    "id": self.demo_id, "method": "setFan", "params": {"on": temperature > 30},
                }}
                self.gateway.on_rpc(None, None, SimpleNamespace(payload=json.dumps(rpc), retain=False))
            else:
                self.record("system", "Between 29 and 30 °C. The fan state is kept.")

    def state(self):
        with self.lock, self.event_lock:
            return {
                "mode": self.mode, "status": self.gateway.status if self.gateway else "offline",
                "fan_on": self.gateway.fan_on if self.gateway else None,
                "last_sample": self.last_sample, "events": list(self.events),
            }


class Handler(BaseHTTPRequestHandler):
    def log_message(self, _format, *args):
        pass

    def write(self, content, content_type, status=200):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(content)

    def reply(self, data, status=200):
        self.write(json.dumps(data).encode(), "application/json", status)

    def valid_host(self):
        port = self.server.server_port
        return self.headers.get("Host") in {f"127.0.0.1:{port}", f"localhost:{port}"}

    def do_GET(self):
        if not self.valid_host():
            self.send_error(403)
            return
        files = {"/": ("index.html", "text/html"), "/style.css": ("style.css", "text/css"),
                 "/app.js": ("app.js", "text/javascript")}
        if self.path == "/api/state":
            self.reply(self.server.monitor.state())
        elif self.path in files:
            filename, content_type = files[self.path]
            self.write((WEB / filename).read_bytes(), content_type + "; charset=utf-8")
        else:
            self.send_error(404)

    def do_POST(self):
        origin = self.headers.get("Origin")
        if not self.valid_host() or (origin and origin != f"http://{self.headers.get('Host')}"):
            self.send_error(403)
            return
        if self.headers.get_content_type() != "application/json":
            self.send_error(415)
            return
        actions = {
            "/api/connect": self.server.monitor.connect, "/api/send": self.server.monitor.send,
            "/api/disconnect": lambda _body: self.server.monitor.stop(),
        }
        if self.path not in actions:
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 4096:
                raise ValueError("The request body is not valid.")
            body = json.loads(self.rfile.read(length))
            if not isinstance(body, dict):
                raise ValueError("The request body is not valid.")
            with self.server.monitor.lock:
                actions[self.path](body)
        except (ValueError, TypeError, AttributeError) as error:
            self.reply({"error": str(error)}, 400)
            return
        except OSError:
            self.reply({"error": "Could not set up the MQTT connection."}, 502)
            return
        self.reply({"ok": True})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    options = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", options.port), Handler) as server:
        server.monitor = Monitor()
        print(f"Open http://127.0.0.1:{server.server_port} to view the Gateway.", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            with server.monitor.lock:
                server.monitor.stop()


if __name__ == "__main__":
    main()
