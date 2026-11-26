"""Bridge the Master YoloUNO on USB serial to the local MQTT bus."""

import logging
import os
import queue
import signal
import threading

import serial

from common import bus, config
from serial_bridge.protocol import LineBuffer, build_command, parse_telemetry


MODULE = "serial-bridge"
LOG = logging.getLogger(MODULE)
SERIAL_READ_TIMEOUT_S = 0.2
SERIAL_RETRY_DELAY_S = 3


def drain(commands: queue.Queue) -> list:
    items = []
    while True:
        try:
            items.append(commands.get_nowait())
        except queue.Empty:
            return items


def send_commands(link, commands: queue.Queue, devices: dict[str, int]) -> None:
    for name, payload, retained in drain(commands):
        try:
            if retained:
                raise ValueError("retained commands are rejected")
            line = build_command(devices[name.split("/")[1]], bus.decode(payload))
        except (ValueError, KeyError, IndexError, UnicodeError) as error:
            LOG.warning("Rejected command on %s: %s", name, error)
            continue
        link.write((line + "\n").encode("utf-8"))
        LOG.info("-> Master: %s", line)


def publish_line(client, line: str, nodes: dict[int, str], prefix: str) -> None:
    reading = parse_telemetry(line)
    if reading is None:
        LOG.debug("Master: %s", line)
        return
    device_id = nodes.get(reading.node)
    if device_id is None:
        LOG.debug("Ignored telemetry from unmapped node %d", reading.node)
        return
    bus.publish(client, bus.topic(prefix, device_id, "state"), reading.state())
    if reading.has_measurement:
        bus.publish(client, bus.topic(prefix, device_id, "telemetry"), reading.telemetry())
    else:
        LOG.warning("%s reported no valid sensor reading", device_id)


def pump(link, client, commands, nodes, devices, prefix, stop) -> None:
    lines = LineBuffer()
    drain(commands)
    while not stop.is_set():
        send_commands(link, commands, devices)
        chunk = link.read(link.in_waiting or 1)
        for line in lines.feed(chunk):
            publish_line(client, line, nodes, prefix)


def main() -> None:
    logging.basicConfig(
        level=os.getenv("LOG_LEVEL", "INFO"),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    config.load_env()
    settings = config.bus_settings()
    nodes = config.parse_node_map(os.getenv("NODE_MAP", "1:env-01,2:env-02"))
    devices = {device_id: node for node, device_id in nodes.items()}
    port = os.getenv("SERIAL_PORT", "").strip()
    baud = int(os.getenv("SERIAL_BAUD", "115200"))
    if not port:
        raise SystemExit("SERIAL_PORT is not set; list ports with: ls /dev/cu.*")

    stop = threading.Event()
    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, lambda *_: stop.set())

    commands: queue.Queue = queue.Queue()
    client = bus.connect(
        MODULE,
        settings,
        [bus.topic(settings.prefix, device_id, "cmd") for device_id in devices],
        lambda name, payload, retained: commands.put((name, payload, retained)),
    )
    try:
        while not stop.is_set():
            try:
                with serial.Serial(port, baud, timeout=SERIAL_READ_TIMEOUT_S) as link:
                    LOG.info("Serial %s open at %d baud", port, baud)
                    pump(link, client, commands, nodes, devices, settings.prefix, stop)
            except (serial.SerialException, OSError) as error:
                LOG.warning(
                    "Serial %s unavailable (%s); retrying in %ds", port, error, SERIAL_RETRY_DELAY_S
                )
                stop.wait(SERIAL_RETRY_DELAY_S)
    finally:
        bus.close(client, MODULE)


if __name__ == "__main__":
    main()
