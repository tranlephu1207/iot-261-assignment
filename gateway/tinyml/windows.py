"""Turn logged readings into the fixed-size windows the on-device model sees.

The node firmware repeats this arithmetic in C++ (Things/Node_1/src/tinyml_detector.cpp);
the constants reach it through the generated header, so change them here and retrain.
"""

from collections.abc import Sequence
from statistics import median


WINDOW_SIZE = 10
FEATURE_COUNT = WINDOW_SIZE * 2
# One unit is a change the room does not make on its own within one window.
TEMPERATURE_SCALE = 0.5
HUMIDITY_SCALE = 2.0
MAX_GAP_MS = 10_000

Reading = tuple[float, float]
Stamped = tuple[int, float, float]
TimeRange = tuple[int, int]


def window_features(window: Sequence[Reading]) -> list[float]:
    """Each reading's distance from the window median, temperature and humidity interleaved."""
    if len(window) != WINDOW_SIZE:
        raise ValueError(f"A window holds exactly {WINDOW_SIZE} readings, got {len(window)}")
    temperature_median = median(temperature for temperature, _ in window)
    humidity_median = median(humidity for _, humidity in window)
    features = []
    for temperature, humidity in window:
        features.append((temperature - temperature_median) / TEMPERATURE_SCALE)
        features.append((humidity - humidity_median) / HUMIDITY_SCALE)
    return features


def sliding_windows(segment: Sequence[Reading]) -> list[list[Reading]]:
    return [list(segment[start:start + WINDOW_SIZE]) for start in range(len(segment) - WINDOW_SIZE + 1)]


def split_segments(readings: Sequence[Stamped], max_gap_ms: int = MAX_GAP_MS) -> list[list[Reading]]:
    """Group readings into runs with no pause, so no window straddles a gap in the log."""
    segments: list[list[Reading]] = []
    previous_ts = None
    for ts_ms, temperature, humidity in readings:
        if previous_ts is None or ts_ms - previous_ts > max_gap_ms:
            segments.append([])
        segments[-1].append((temperature, humidity))
        previous_ts = ts_ms
    return segments


def in_any_range(ts_ms: int, ranges: Sequence[TimeRange]) -> bool:
    return any(start <= ts_ms < end for start, end in ranges)
