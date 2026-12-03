"""Run anomaly detection on the node readings from the local MQTT bus."""

import logging
import os
from pathlib import Path
import queue
import signal
import threading

from ai_engine.engine import Engine
from ai_engine.model import load_detectors
from ai_engine.train import DEFAULT_MODEL_PATH, gateway_path
from common import bus, config
from common.ai import anomaly_key


MODULE = "ai-engine"
LOG = logging.getLogger(MODULE)
TICK_SECONDS = 0.5


def handle(engine: Engine, publish, result_topic: str, name: str, payload: bytes, retained: bool) -> None:
    device_id = name.split("/")[1]
    try:
        if retained:
            raise ValueError("retained messages are rejected")
        result = engine.on_reading(device_id, bus.decode(payload))
    except (ValueError, UnicodeError) as error:
        LOG.warning("Rejected message on %s: %s", name, error)
        return
    if result is None:
        return
    if result[anomaly_key(device_id)]:
        LOG.info("Anomaly on %s: %s", device_id, result)
    publish(result_topic, result)


def main() -> None:
    logging.basicConfig(
        level=os.getenv("LOG_LEVEL", "INFO"),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    config.load_env()
    settings = config.bus_settings()
    nodes = list(config.parse_node_map(os.getenv("NODE_MAP", "1:env-01,2:env-02")).values())
    ai_device = config.topic_segment(os.getenv("AI_DEVICE", "ai-01"), "AI_DEVICE")
    model_path: Path = gateway_path(os.getenv("AI_MODEL_PATH", DEFAULT_MODEL_PATH))

    detectors = load_detectors(model_path)
    watched = [node for node in nodes if node in detectors]
    if not watched:
        raise SystemExit(f"{model_path} has no detector for any of {nodes}; train it again")
    for node in nodes:
        if node not in detectors:
            LOG.warning("No detector for %s in %s; its readings are not checked", node, model_path)

    stop = threading.Event()
    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, lambda *_: stop.set())

    inbox: queue.Queue = queue.Queue()
    client = bus.connect(
        MODULE,
        settings,
        [bus.topic(settings.prefix, node, "telemetry") for node in watched],
        lambda name, payload, retained: inbox.put((name, payload, retained)),
    )
    engine = Engine(detectors)
    result_topic = bus.topic(settings.prefix, ai_device, "telemetry")
    LOG.info("Checking %s; results go to %s", ", ".join(watched), result_topic)
    try:
        while not stop.is_set():
            try:
                message = inbox.get(timeout=TICK_SECONDS)
            except queue.Empty:
                continue
            handle(engine, lambda name, payload: bus.publish(client, name, payload), result_topic, *message)
    finally:
        bus.close(client, MODULE)


if __name__ == "__main__":
    main()
