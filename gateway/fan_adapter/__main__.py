"""Run the fan adapter against the local MQTT bus."""

import logging
import os
import queue
import signal
import threading

from common import bus, config
from fan_adapter.adapter import FanAdapter, Topics


MODULE = "fan-adapter"
LOG = logging.getLogger(MODULE)
TICK_SECONDS = 0.2


def dispatch(adapter: FanAdapter, topics: Topics, name: str, payload: bytes, retained: bool) -> None:
    try:
        if retained:
            raise ValueError("retained messages are rejected")
        message = bus.decode(payload)
        if name == topics.request:
            adapter.on_request(message, bus.now_ms())
        else:
            adapter.on_actuator_state(message, bus.now_ms())
    except (ValueError, UnicodeError) as error:
        LOG.warning("Rejected message on %s: %s", name, error)


def main() -> None:
    logging.basicConfig(
        level=os.getenv("LOG_LEVEL", "INFO"),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    config.load_env()
    settings = config.bus_settings()
    fan = config.topic_segment(os.getenv("FAN_DEVICE", "fan-01"), "FAN_DEVICE")
    actuator = config.topic_segment(os.getenv("FAN_ACTUATOR", "env-01"), "FAN_ACTUATOR")
    topics = Topics(
        request=bus.topic(settings.prefix, fan, "rpc/request"),
        response=bus.topic(settings.prefix, fan, "rpc/response"),
        telemetry=bus.topic(settings.prefix, fan, "telemetry"),
        actuator_state=bus.topic(settings.prefix, actuator, "state"),
        actuator_command=bus.topic(settings.prefix, actuator, "cmd"),
    )

    stop = threading.Event()
    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, lambda *_: stop.set())

    inbox: queue.Queue = queue.Queue()
    client = bus.connect(
        MODULE,
        settings,
        [topics.request, topics.actuator_state],
        lambda name, payload, retained: inbox.put((name, payload, retained)),
    )
    adapter = FanAdapter(
        publish=lambda name, payload: bus.publish(client, name, payload),
        topics=topics,
        confirm_timeout_ms=int(config.positive_seconds("FAN_CONFIRM_TIMEOUT_S", "6") * 1000),
        report_interval_ms=int(config.positive_seconds("FAN_REPORT_INTERVAL_S", "30") * 1000),
    )
    LOG.info("Fan %s is the LED of %s", fan, actuator)
    try:
        while not stop.is_set():
            try:
                dispatch(adapter, topics, *inbox.get(timeout=TICK_SECONDS))
            except queue.Empty:
                pass
            adapter.tick(bus.now_ms())
    finally:
        bus.close(client, MODULE)


if __name__ == "__main__":
    main()
