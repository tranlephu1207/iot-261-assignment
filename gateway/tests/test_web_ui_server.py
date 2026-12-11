import http.client
import json
import threading

import pytest

from web_ui.server import build_server


SNAPSHOT = {"nodes": [], "fan": {"id": "fan-01", "online": True, "fan_on": False, "age_ms": 10},
            "modules": [], "events": []}


class FakeFan:
    def __init__(self):
        self.reply = {"success": True, "fan_on": True}
        self.calls = []

    def __call__(self, on):
        self.calls.append(on)
        return self.reply


@pytest.fixture
def fan():
    return FakeFan()


@pytest.fixture
def port(fan):
    server = build_server("127.0.0.1", 0, snapshot=lambda: SNAPSHOT, send_fan=fan)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield server.server_port
    server.shutdown()
    server.server_close()
    thread.join(timeout=2)


def call(port, method, path, body=None, headers=None):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        connection.request(method, path, body=body, headers=headers or {})
        response = connection.getresponse()
        return response.status, dict(response.getheaders()), response.read()
    finally:
        connection.close()


def post_fan(port, body, content_type="application/json"):
    status, _headers, raw = call(port, "POST", "/api/fan", body=body, headers={"Content-Type": content_type})
    return status, json.loads(raw)


def test_state_returns_the_snapshot_in_an_envelope(port):
    status, headers, raw = call(port, "GET", "/api/state")

    assert status == 200
    assert headers["Cache-Control"] == "no-store"
    assert json.loads(raw) == {"success": True, "data": SNAPSHOT, "error": None}


def test_page_is_served_with_a_content_security_policy(port):
    status, headers, raw = call(port, "GET", "/")

    assert status == 200
    assert headers["Content-Type"].startswith("text/html")
    assert "default-src 'self'" in headers["Content-Security-Policy"]
    assert b"<main" in raw


@pytest.mark.parametrize("path", ["/app.js", "/style.css"])
def test_static_assets_are_served(port, path):
    status, _headers, raw = call(port, "GET", path)

    assert status == 200
    assert raw


@pytest.mark.parametrize("path", ["/missing", "/../state.py", "/static/../../.env"])
def test_unknown_paths_are_not_found(port, path):
    status, _headers, raw = call(port, "GET", path)

    assert status == 404
    assert json.loads(raw)["error"] == "not_found"


def test_fan_command_is_sent_and_the_adapter_reply_returned(port, fan):
    status, body = post_fan(port, json.dumps({"on": True}))

    assert status == 200
    assert body == {"success": True, "data": {"fan_on": True}, "error": None}
    assert fan.calls == [True]


def test_adapter_error_is_passed_to_the_page(port, fan):
    fan.reply = {"success": False, "error": "fan_unreachable"}

    status, body = post_fan(port, json.dumps({"on": False}))

    assert status == 502
    assert body == {"success": False, "data": None, "error": "fan_unreachable"}


def test_no_adapter_reply_is_a_timeout(port, fan):
    fan.reply = None

    status, body = post_fan(port, json.dumps({"on": True}))

    assert status == 504
    assert body["error"] == "adapter_timeout"


@pytest.mark.parametrize("body", ["{", json.dumps({"on": "yes"}), json.dumps({}), json.dumps([True])])
def test_invalid_fan_body_is_rejected_before_sending(port, fan, body):
    status, reply = post_fan(port, body)

    assert status == 400
    assert reply["error"] == "body_requires_boolean_on"
    assert fan.calls == []


def test_fan_command_requires_json_so_other_sites_cannot_post_it(port, fan):
    status, reply = post_fan(port, "on=true", content_type="application/x-www-form-urlencoded")

    assert status == 415
    assert reply["error"] == "json_required"
    assert fan.calls == []


def test_oversized_fan_body_is_rejected(port, fan):
    status, reply = post_fan(port, json.dumps({"on": True, "padding": "x" * 2_000}))

    assert status == 413
    assert fan.calls == []


def test_requests_for_another_host_name_are_refused(port, fan):
    status, _headers, raw = call(port, "GET", "/api/state", headers={"Host": "evil.example"})

    assert status == 403
    assert json.loads(raw)["error"] == "forbidden_host"
