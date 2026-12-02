"""Serve the fan RPC contract with a Xiaomi MIoT fan on the LAN."""

import logging
import os
import queue
import signal
import threading

from common import bus, config
from fan_adapter.adapter import FanAdapter
from xiaomi_fan import settings as fan_config
from xiaomi_fan.device import open_fan
from xiaomi_fan.discovery import find_miio_hosts
from xiaomi_fan.link import FanLink
from xiaomi_fan.roaming import RoamingFan
from xiaomi_fan.wiring import build_topics, route


MODULE = "xiaomi-fan"
LOG = logging.getLogger(MODULE)
TICK_SECONDS = 0.2
DEVICE_TIMEOUT_S = 2
RETRY_S = 0.5
SCAN_TIMEOUT_S = 3
RESCAN_INTERVAL_S = 30
LINK_JOIN_S = 1


def dispatch(adapter: FanAdapter, name: str, payload: bytes, retained: bool) -> None:
    try:
        if retained:
            raise ValueError("retained messages are rejected")
        adapter.on_request(bus.decode(payload), bus.now_ms())
    except (ValueError, UnicodeError) as error:
        LOG.warning("Rejected message on %s: %s", name, error)


def main() -> None:
    logging.basicConfig(
        level=os.getenv("LOG_LEVEL", "INFO"),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    # At DEBUG, python-miio logs the handshake checksum, which is the fan's token.
    logging.getLogger("miio").setLevel(logging.WARNING)
    config.load_env()
    settings = config.bus_settings()
    fan_settings = fan_config.fan_settings()
    fan = config.topic_segment(os.getenv("FAN_DEVICE", "fan-01"), "FAN_DEVICE")
    topics = build_topics(settings.prefix, fan)

    stop = threading.Event()
    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, lambda *_: stop.set())

    confirm_timeout_s = config.positive_seconds("FAN_CONFIRM_TIMEOUT_S", "6")
    requests: queue.Queue = queue.Queue()
    states: queue.Queue[bool] = queue.Queue()
    link = FanLink(
        RoamingFan(
            open_at=lambda host: open_fan(host, fan_settings.token, DEVICE_TIMEOUT_S),
            scan=lambda: find_miio_hosts(SCAN_TIMEOUT_S),
            ip=fan_settings.ip,
            rescan_interval_s=RESCAN_INTERVAL_S,
        ),
        states.put,
        stop,
        poll_s=fan_settings.poll_s,
        retry_s=RETRY_S,
        max_command_age_s=confirm_timeout_s,
    )
    client = bus.connect(
        MODULE,
        settings,
        [topics.request],
        lambda name, payload, retained: requests.put((name, payload, retained)),
    )
    adapter = FanAdapter(
        publish=lambda name, payload: route(
            name, payload, link.request, lambda *message: bus.publish(client, *message)
        ),
        topics=topics,
        confirm_timeout_ms=int(confirm_timeout_s * 1000),
        report_interval_ms=int(config.positive_seconds("FAN_REPORT_INTERVAL_S", "30") * 1000),
    )
    worker = threading.Thread(target=link.run, name="fan-link", daemon=True)
    worker.start()
    LOG.info("Fan %s is the Xiaomi fan at %s", fan, fan_settings.ip or "an address found by scanning")
    try:
        while not stop.is_set():
            try:
                dispatch(adapter, *requests.get(timeout=TICK_SECONDS))
            except queue.Empty:
                pass
            while not states.empty():
                adapter.on_actuator_state({"led_on": states.get_nowait()}, bus.now_ms())
            adapter.tick(bus.now_ms())
    finally:
        stop.set()
        worker.join(timeout=LINK_JOIN_S)
        bus.close(client, MODULE)


if __name__ == "__main__":
    main()
