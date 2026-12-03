"""Record every message on the local MQTT bus."""

import logging
import os
from pathlib import Path
import queue
import signal
import threading

from common import bus, config
from logger.store import BusLog


MODULE = "logger"
LOG = logging.getLogger(MODULE)
COMMIT_SECONDS = 1.0
GATEWAY_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = "data/bus.sqlite3"


def db_path() -> Path:
    path = Path(os.getenv("LOG_DB_PATH", DEFAULT_DB_PATH))
    return path if path.is_absolute() else GATEWAY_DIR / path


def record(log: BusLog, name: str, payload: bytes, retained: bool) -> None:
    try:
        # A retained message is an old value replayed on connect, except module status.
        if retained and not name.startswith("sys/"):
            return
        message = bus.decode(payload)
        if not isinstance(message, dict):
            raise ValueError("payload must be a JSON object")
        log.append(bus.now_ms(), name, message)
    except (ValueError, UnicodeError) as error:
        LOG.warning("Skipped message on %s: %s", name, error)


def main() -> None:
    logging.basicConfig(
        level=os.getenv("LOG_LEVEL", "INFO"),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    config.load_env()
    settings = config.bus_settings()

    stop = threading.Event()
    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, lambda *_: stop.set())

    inbox: queue.Queue = queue.Queue()
    path = db_path()
    with BusLog(path) as log:
        LOG.info("Recording to %s (%d messages so far)", path, log.count())
        client = bus.connect(
            MODULE,
            settings,
            [f"{settings.prefix}/#", "sys/#"],
            lambda name, payload, retained: inbox.put((name, payload, retained)),
        )
        try:
            while not stop.is_set():
                try:
                    record(log, *inbox.get(timeout=COMMIT_SECONDS))
                    while True:
                        record(log, *inbox.get_nowait())
                except queue.Empty:
                    pass
                log.commit()
        finally:
            bus.close(client, MODULE)


if __name__ == "__main__":
    main()
