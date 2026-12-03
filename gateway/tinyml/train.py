"""Train the on-device anomaly model from the bus log and export it for the node firmware.

The model is a small autoencoder: it learns to reproduce windows of readings from a
calm room, and a window it reproduces badly is reported as an anomaly.
"""

import argparse
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
import json
import logging
import os
from pathlib import Path

from common import bus, config
from logger.store import BusLog
from tinyml.export import render_header
from tinyml.windows import (
    FEATURE_COUNT,
    WINDOW_SIZE,
    Reading,
    Stamped,
    TimeRange,
    in_any_range,
    sliding_windows,
    split_segments,
    window_features,
)


LOG = logging.getLogger("tinyml-train")
GATEWAY_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = "data/bus.sqlite3"
DEFAULT_TFLITE_PATH = "data/anomaly_autoencoder.tflite"
DEFAULT_REPORT_PATH = "data/tinyml_report.json"
DEFAULT_HEADER_PATH = "../Things/Node_1/include/anomaly_model.h"

TRAIN_SHARE = 0.6
VALIDATION_SHARE = 0.2
HIDDEN_UNITS = (8, 4, 8)
BATCH_SIZE = 32
EARLY_STOP_PATIENCE = 20
# Sensor jitter of this size (in scaled units) is added to training windows so
# the model does not treat a 0.1 °C flicker as something new.
NOISE_STD = 0.1
NOISE_COPIES = 4
THRESHOLD_MARGIN = 1.5
MIN_TRAINING_WINDOWS = 200

SYNTHETIC_FAULTS = (
    ("temperature +1.0 C", 1.0, 0.0),
    ("temperature -1.0 C", -1.0, 0.0),
    ("humidity +5 %RH", 0.0, 5.0),
    ("humidity -5 %RH", 0.0, -5.0),
)
SELF_TEST_WINDOW = [(28.0, 45.0)] * (WINDOW_SIZE - 1) + [(29.0, 50.0)]

Window = list[Reading]


@dataclass(frozen=True)
class TrainingResult:
    model: bytes
    header: str
    report: dict


def gateway_path(raw: str) -> Path:
    path = Path(raw)
    return path if path.is_absolute() else GATEWAY_DIR / path


def parse_ranges(raw: str) -> list[TimeRange]:
    """Parse "2026-01-01T10:00/2026-01-01T10:20,..." (local time) into millisecond ranges."""
    ranges = []
    for entry in raw.split(","):
        if not entry.strip():
            continue
        start_text, separator, end_text = entry.strip().partition("/")
        if not separator:
            raise ValueError(f"{entry.strip()!r} must look like START/END")
        start = int(datetime.fromisoformat(start_text).timestamp() * 1000)
        end = int(datetime.fromisoformat(end_text).timestamp() * 1000)
        if end <= start:
            raise ValueError(f"{entry.strip()!r}: the end must be after the start")
        ranges.append((start, end))
    return ranges


def split_three(segment: Sequence[Reading]) -> tuple[list[Reading], list[Reading], list[Reading]]:
    """Earliest readings train, the next ones set the threshold, the latest ones test."""
    train_end = int(len(segment) * TRAIN_SHARE)
    validation_end = train_end + int(len(segment) * VALIDATION_SHARE)
    return list(segment[:train_end]), list(segment[train_end:validation_end]), list(segment[validation_end:])


def shift_newest(window: Sequence[Reading], temperature_delta: float, humidity_delta: float) -> Window:
    temperature, humidity = window[-1]
    return [*window[:-1], (temperature + temperature_delta, humidity + humidity_delta)]


def _features(windows: Sequence[Window]) -> list[list[float]]:
    return [window_features(window) for window in windows]


def _with_jitter(features: Sequence[Sequence[float]], seed: int):
    import numpy as np

    rows = np.asarray(features, dtype="float32")
    generator = np.random.default_rng(seed)
    copies = [rows + generator.normal(0.0, NOISE_STD, rows.shape).astype("float32") for _ in range(NOISE_COPIES)]
    return np.concatenate([rows, *copies])


def _fit(training, validation, epochs: int, seed: int):
    import tensorflow as tf

    tf.keras.utils.set_random_seed(seed)
    layers = [tf.keras.layers.Input(shape=(FEATURE_COUNT,))]
    layers += [tf.keras.layers.Dense(units, activation="tanh") for units in HIDDEN_UNITS]
    layers.append(tf.keras.layers.Dense(FEATURE_COUNT))
    model = tf.keras.Sequential(layers)
    model.compile(optimizer="adam", loss="mse")
    model.fit(
        training, training,
        validation_data=(validation, validation),
        epochs=epochs,
        batch_size=BATCH_SIZE,
        verbose=0,
        callbacks=[tf.keras.callbacks.EarlyStopping(patience=EARLY_STOP_PATIENCE, restore_best_weights=True)],
    )
    return model


def _to_tflite(model) -> bytes:
    import tensorflow as tf

    return tf.lite.TFLiteConverter.from_keras_model(model).convert()


def reconstruction_errors(model: bytes, features: Sequence[Sequence[float]]) -> list[float]:
    """Mean squared error per window, computed by the exported model itself."""
    import numpy as np
    import tensorflow as tf

    interpreter = tf.lite.Interpreter(model_content=model)
    interpreter.allocate_tensors()
    input_index = interpreter.get_input_details()[0]["index"]
    output_index = interpreter.get_output_details()[0]["index"]
    errors = []
    for row in np.asarray(features, dtype="float32").reshape(-1, FEATURE_COUNT):
        interpreter.set_tensor(input_index, row.reshape(1, FEATURE_COUNT))
        interpreter.invoke()
        rebuilt = interpreter.get_tensor(output_index)[0]
        errors.append(float(np.mean((row - rebuilt) ** 2)))
    return errors


def _flagged(model: bytes, threshold: float, windows: Sequence[Window]) -> dict:
    errors = reconstruction_errors(model, _features(windows)) if windows else []
    return {"windows": len(windows), "flagged": sum(error > threshold for error in errors)}


def train_and_export(
    readings: Sequence[Stamped],
    disturbed: Sequence[TimeRange],
    epochs: int,
    seed: int,
) -> TrainingResult:
    calm = [reading for reading in readings if not in_any_range(reading[0], disturbed)]
    upset = [reading for reading in readings if in_any_range(reading[0], disturbed)]
    splits = [split_three(segment) for segment in split_segments(calm)]
    training = [window for part, _, _ in splits for window in sliding_windows(part)]
    validation = [window for _, part, _ in splits for window in sliding_windows(part)]
    test = [window for _, _, part in splits for window in sliding_windows(part)]
    if len(training) < MIN_TRAINING_WINDOWS or not validation or not test:
        raise ValueError(
            f"Need at least {MIN_TRAINING_WINDOWS} calm training windows, got {len(training)}; log more readings"
        )

    validation_rows = _with_jitter(_features(validation), seed + 1)
    model = _to_tflite(_fit(_with_jitter(_features(training), seed), validation_rows, epochs, seed))
    threshold = THRESHOLD_MARGIN * max(reconstruction_errors(model, validation_rows))

    self_test_input = window_features(SELF_TEST_WINDOW)
    self_test_error = reconstruction_errors(model, [self_test_input])[0]
    upset_windows = [window for segment in split_segments(upset) for window in sliding_windows(segment)]
    report = {
        "readings": len(readings),
        "windows": {"training": len(training), "validation": len(validation), "test": len(test)},
        "model_bytes": len(model),
        "error_threshold": threshold,
        "self_test_error": self_test_error,
        "test_normal": _flagged(model, threshold, test),
        "disturbed": _flagged(model, threshold, upset_windows),
        "synthetic": [
            {"fault": name, **_flagged(model, threshold, [shift_newest(window, dt, dh) for window in test])}
            for name, dt, dh in SYNTHETIC_FAULTS
        ],
    }
    header = render_header(model, threshold, self_test_input, self_test_error)
    return TrainingResult(model=model, header=header, report=report)


def _load_readings(log: BusLog, topic: str) -> list[Stamped]:
    readings = []
    for ts_ms, payload in log.readings(topic):
        temperature, humidity = payload.get("temperature"), payload.get("humidity")
        if isinstance(temperature, (int, float)) and isinstance(humidity, (int, float)):
            readings.append((ts_ms, float(temperature), float(humidity)))
    return readings


def _share(part: dict) -> str:
    if not part["windows"]:
        return "no windows"
    return f"{part['flagged']} of {part['windows']} ({part['flagged'] / part['windows']:.1%})"


def _log_report(report: dict) -> None:
    windows = report["windows"]
    LOG.info(
        "%d readings | windows: %d training, %d validation, %d test",
        report["readings"], windows["training"], windows["validation"], windows["test"],
    )
    LOG.info("Model: %d bytes | error threshold %.5f", report["model_bytes"], report["error_threshold"])
    LOG.info("False alarms on held-out calm windows: %s", _share(report["test_normal"]))
    LOG.info("Flagged in the disturbed periods: %s", _share(report["disturbed"]))
    for fault in report["synthetic"]:
        LOG.info("Caught, injected %s: %s", fault["fault"], _share(fault))
    LOG.info("Self-test error the node must reproduce: %.6f", report["self_test_error"])


def main() -> None:
    config.load_env()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default=os.getenv("LOG_DB_PATH", DEFAULT_DB_PATH), help="Bus log written by the logger module")
    parser.add_argument("--device", default="env-01", help="Device ID whose readings train the model")
    parser.add_argument(
        "--disturbed", default="",
        help="Periods when the sensor was disturbed on purpose, as START/END pairs in local time, "
             "e.g. 2026-12-03T22:01/2026-12-03T22:23; kept out of training and reported separately",
    )
    parser.add_argument("--epochs", type=int, default=300, help="Upper limit; training stops early once it stops improving")
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--tflite", default=DEFAULT_TFLITE_PATH, help="Where to save the .tflite model")
    parser.add_argument("--header", default=DEFAULT_HEADER_PATH, help="C header compiled into the node firmware")
    parser.add_argument("--report", default=DEFAULT_REPORT_PATH, help="Where to save the evaluation as JSON")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    db = gateway_path(args.db)
    if not db.exists():
        parser.error(f"No bus log at {db}; run the logger module first")
    try:
        disturbed = parse_ranges(args.disturbed)
        device_id = config.topic_segment(args.device, "--device")
        with BusLog(db) as log:
            readings = _load_readings(log, bus.topic(config.bus_settings().prefix, device_id, "telemetry"))
        result = train_and_export(readings, disturbed, args.epochs, args.seed)
    except ValueError as error:
        parser.error(str(error))

    _log_report(result.report)
    outputs = (
        (gateway_path(args.tflite), result.model),
        (gateway_path(args.header), result.header.encode("utf-8")),
        (gateway_path(args.report), json.dumps(result.report, indent=2).encode("utf-8")),
    )
    for path, content in outputs:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        LOG.info("Wrote %s", path)


if __name__ == "__main__":
    main()
