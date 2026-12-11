"""Run the gateway web page against the local MQTT bus."""

import logging
import os
import signal
import threading

from common import bus, config
from web_ui.server import build_server
from web_ui.state import FanCommands, Layout, RoomState


MODULE = "web-ui"
LOG = logging.getLogger(MODULE)
# Give the adapter its whole confirmation window before the page reports a timeout.
REPLY_MARGIN_S = 2


def web_port() -> int:
    port = int(os.getenv("WEB_UI_PORT", "8770"))
    if not 1 <= port <= 65535:
        raise ValueError("WEB_UI_PORT must be between 1 and 65535")
    return port


def main() -> None:
    logging.basicConfig(
        level=os.getenv("LOG_LEVEL", "INFO"),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    config.load_env()
    settings = config.bus_settings()
    layout = Layout(
        prefix=settings.prefix,
        nodes=tuple(config.parse_node_map(os.getenv("NODE_MAP", "1:env-01,2:env-02")).values()),
        fan=config.topic_segment(os.getenv("FAN_DEVICE", "fan-01"), "FAN_DEVICE"),
        ai=config.topic_segment(os.getenv("AI_DEVICE", "ai-01"), "AI_DEVICE"),
    )
    reply_timeout_s = config.positive_seconds("FAN_CONFIRM_TIMEOUT_S", "6") + REPLY_MARGIN_S
    host = os.getenv("WEB_UI_HOST", "127.0.0.1").strip() or "127.0.0.1"

    state = RoomState(layout)
    commands = FanCommands(ttl_ms=int(reply_timeout_s * 1000))

    def on_message(name: str, payload: bytes, retained: bool) -> None:
        try:
            if retained and not name.startswith("sys/"):
                raise ValueError("retained messages are rejected")
            message = bus.decode(payload)
            if name == layout.fan_response:
                commands.resolve(message)
            request_id = message.get("request_id") if isinstance(message, dict) else None
            state.on_message(name, message, bus.now_ms(), local_request=commands.is_local(request_id))
        except (ValueError, UnicodeError) as error:
            LOG.warning("Rejected message on %s: %s", name, error)

    client = bus.connect(MODULE, settings, layout.subscriptions(), on_message)

    def send_fan(on: bool) -> dict | None:
        request = commands.create(on, bus.now_ms())
        bus.publish(client, layout.fan_request, request)
        return commands.wait(request["request_id"], reply_timeout_s)

    server = build_server(host, web_port(), lambda: state.snapshot(bus.now_ms()), send_fan)
    stop = threading.Event()
    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, lambda *_: stop.set())
    thread = threading.Thread(target=server.serve_forever, name="web-ui-http", daemon=True)
    thread.start()
    LOG.info("Gateway page at http://%s:%d/", host, server.server_port)
    try:
        stop.wait()
    finally:
        server.shutdown()
        server.server_close()
        bus.close(client, MODULE)


if __name__ == "__main__":
    main()
