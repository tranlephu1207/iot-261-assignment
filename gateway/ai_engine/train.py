"""Train the anomaly detectors from the bus log and report how they do on held-out readings."""

import argparse
from collections.abc import Sequence
import logging
import os
from pathlib import Path

from ai_engine.features import feature_rows
from ai_engine.model import Detector, evaluate, fit_detector, save_detectors
from common import bus, config
from logger.store import BusLog


LOG = logging.getLogger("ai-train")
GATEWAY_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = "data/bus.sqlite3"
DEFAULT_MODEL_PATH = "data/anomaly_model.joblib"
MATCH_TOLERANCE = 0.05

Reading = tuple[float, float]


def gateway_path(raw: str) -> Path:
    path = Path(raw)
    return path if path.is_absolute() else GATEWAY_DIR / path


def parse_pairs(raw: str) -> list[Reading]:
    """Parse "48.5:22.1,5.2:12.4" into [(48.5, 22.1), (5.2, 12.4)]."""
    pairs = []
    for entry in raw.split(","):
        if not entry.strip():
            continue
        parts = entry.split(":")
        if len(parts) != 2:
            raise ValueError(f"{entry.strip()!r} must look like TEMPERATURE:HUMIDITY")
        pairs.append((float(parts[0]), float(parts[1])))
    return pairs


def _is_known_anomaly(reading: Reading, known: Sequence[Reading]) -> bool:
    return any(
        abs(reading[0] - temperature) <= MATCH_TOLERANCE and abs(reading[1] - humidity) <= MATCH_TOLERANCE
        for temperature, humidity in known
    )


def train_device(readings: Sequence[Reading], known_anomalies: Sequence[Reading], holdout: float) -> tuple[Detector, dict]:
    """Fit on the earlier normal readings; test on the later ones plus every known anomaly.

    The known anomalies never reach training, so the report shows how the
    detector handles readings it has not seen.
    """
    rows = feature_rows(readings)
    normal = [features for index, features in rows if not _is_known_anomaly(readings[index], known_anomalies)]
    anomalous = [features for index, features in rows if _is_known_anomaly(readings[index], known_anomalies)]
    split = len(normal) - int(len(normal) * holdout)
    training, held_out = normal[:split], normal[split:]

    detector = fit_detector(training)
    tested = held_out + anomalous
    truth = [False] * len(held_out) + [True] * len(anomalous)
    report = evaluate(truth, [detector.judge(features).anomaly for features in tested])
    return detector, {"trained_on": len(training), **report}


def _percent(value: float | None) -> str:
    return "n/a" if value is None else f"{value:.1%}"


def _load_readings(log: BusLog, topic: str) -> list[Reading]:
    readings = []
    for _ts, payload in log.readings(topic):
        temperature, humidity = payload.get("temperature"), payload.get("humidity")
        if isinstance(temperature, (int, float)) and isinstance(humidity, (int, float)):
            readings.append((float(temperature), float(humidity)))
    return readings


def main() -> None:
    config.load_env()
    default_devices = ",".join(config.parse_node_map(os.getenv("NODE_MAP", "1:env-01,2:env-02")).values())
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default=os.getenv("LOG_DB_PATH", DEFAULT_DB_PATH), help="Bus log written by the logger module")
    parser.add_argument("--model", default=os.getenv("AI_MODEL_PATH", DEFAULT_MODEL_PATH), help="Where to save the detectors")
    parser.add_argument("--devices", default=default_devices, help="Comma-separated device IDs to train")
    parser.add_argument(
        "--known-anomalies", default="",
        help="Readings to keep out of training and use as test anomalies, as TEMP:HUMIDITY pairs "
             "exactly as they appear on the bus, e.g. 48.5:22.1,27.0:98.8,5.2:12.4",
    )
    parser.add_argument("--holdout", type=float, default=0.3, help="Share of the normal readings kept for testing")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    if not 0 <= args.holdout < 1:
        parser.error("--holdout must be at least 0 and below 1")

    known = parse_pairs(args.known_anomalies)
    prefix = config.bus_settings().prefix
    db = gateway_path(args.db)
    if not db.exists():
        parser.error(f"No bus log at {db}; run the logger module first")

    detectors = {}
    with BusLog(db) as log:
        for device_id in (config.topic_segment(name, "--devices") for name in args.devices.split(",") if name.strip()):
            readings = _load_readings(log, bus.topic(prefix, device_id, "telemetry"))
            try:
                detectors[device_id], report = train_device(readings, known, args.holdout)
            except ValueError as error:
                LOG.warning("%s: skipped, %s (%d readings in the log)", device_id, error, len(readings))
                continue
            LOG.info(
                "%s: %d readings, trained on %d normal | test: TP %d, FP %d, FN %d, TN %d | precision %s, recall %s",
                device_id, len(readings), report["trained_on"], report["tp"], report["fp"], report["fn"],
                report["tn"], _percent(report["precision"]), _percent(report["recall"]),
            )

    if not detectors:
        parser.error("No device had enough data; nothing was saved")
    model = gateway_path(args.model)
    save_detectors(model, detectors)
    LOG.info("Saved detectors for %s to %s", ", ".join(detectors), model)


if __name__ == "__main__":
    main()
