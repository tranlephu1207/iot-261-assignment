"""Emulate the Master YoloUNO on a pseudo serial port for development without the board."""

import argparse
import logging
import os
from pathlib import Path
import select
import signal
import sys
import time
import tty


LOG = logging.getLogger("fake-master")
NODES = (1, 2)
NODE_2_TEMPERATURE = 26.8
NODE_2_HUMIDITY = 64.5


def telemetry_line(node: int, led_on: bool, temperature: float, humidity: float) -> str:
    return (
        f"TELEMETRY node: {node}, Single LED: {int(led_on)}, Neo LED: 0, rgb: (0,0,255), "
        f"temperature: {temperature:.1f} °C, humidity: {humidity:.1f} %"
    )


def apply_command(line: str, leds: dict[int, bool]) -> list[str]:
    words = line.strip().upper().split()
    if not words:
        return []
    targets = NODES
    if words[0] in ("NODE1", "NODE2"):
        targets = (int(words[0][-1]),)
        words = words[1:]
    action = words[0] if words else ""
    if action not in ("LED_ON", "LED_OFF"):
        return [f"ACK QUEUE_OK CMD = {action}, IGNORED BY FAKE MASTER"]
    for node in targets:
        leds[node] = action == "LED_ON"
    return [
        f"ACK QUEUE_OK CMD = LED, NODE = {node}, ACTION = {action}, SEQUENCE = 0"
        for node in targets
    ]


def write_line(master_fd: int, line: str) -> None:
    os.write(master_fd, (line + "\n").encode("utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--temperature", type=float, default=28.0, help="Node 1 temperature in °C")
    parser.add_argument("--humidity", type=float, default=65.0)
    parser.add_argument("--interval", type=float, default=2.0, help="Seconds between telemetry")
    parser.add_argument("--link", type=Path, help="Symlink to the port, for a stable SERIAL_PORT")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")

    master_fd, slave_fd = os.openpty()
    tty.setraw(slave_fd)
    port = os.ttyname(slave_fd)
    if args.link:
        args.link.unlink(missing_ok=True)
        args.link.symlink_to(port)
        port = str(args.link.absolute())
    LOG.info("Set SERIAL_PORT=%s", port)
    LOG.info("Type a number and press Enter to change node 1 temperature; Ctrl+C to stop")

    signal.signal(signal.SIGTERM, signal.default_int_handler)
    signal.signal(signal.SIGINT, signal.default_int_handler)
    leds = {node: False for node in NODES}
    temperature = args.temperature
    watched = [master_fd, sys.stdin]
    received = b""
    next_send = time.monotonic()
    try:
        while True:
            wait = max(0.0, next_send - time.monotonic())
            readable, _, _ = select.select(watched, [], [], wait)
            if master_fd in readable:
                *lines, received = (received + os.read(master_fd, 1024)).split(b"\n")
                for raw in lines:
                    command = raw.decode("utf-8", errors="replace").strip()
                    LOG.info("<- %s", command)
                    for reply in apply_command(command, leds):
                        write_line(master_fd, reply)
            if sys.stdin in readable:
                typed = sys.stdin.readline()
                if not typed:
                    watched.remove(sys.stdin)
                else:
                    try:
                        temperature = float(typed.replace(",", "."))
                        LOG.info("Node 1 temperature is now %.1f °C", temperature)
                    except ValueError:
                        LOG.info("Not a number: %s", typed.strip())
            if time.monotonic() >= next_send:
                next_send = time.monotonic() + args.interval
                write_line(master_fd, telemetry_line(1, leds[1], temperature, args.humidity))
                write_line(master_fd, telemetry_line(2, leds[2], NODE_2_TEMPERATURE, NODE_2_HUMIDITY))
    except KeyboardInterrupt:
        pass
    finally:
        if args.link:
            args.link.unlink(missing_ok=True)
        os.close(master_fd)
        os.close(slave_fd)


if __name__ == "__main__":
    main()
