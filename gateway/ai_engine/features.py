"""Turn a stream of readings into the features the anomaly detector sees."""

from collections import deque
from collections.abc import Iterable
from statistics import median


WINDOW_SIZE = 10
MIN_HISTORY = 5

Features = tuple[float, float]


class FeatureWindow:
    """Features are how far a reading sits from the median of the readings before it.

    The median ignores a lone spike, so one bad reading does not shift the
    baseline for the readings that follow it.
    """

    def __init__(self, size: int = WINDOW_SIZE, min_history: int = MIN_HISTORY) -> None:
        self._history: deque[tuple[float, float]] = deque(maxlen=size)
        self._min_history = min_history

    def push(self, temperature: float, humidity: float) -> Features | None:
        features = None
        if len(self._history) >= self._min_history:
            features = (
                temperature - median(reading[0] for reading in self._history),
                humidity - median(reading[1] for reading in self._history),
            )
        self._history.append((temperature, humidity))
        return features


def feature_rows(readings: Iterable[tuple[float, float]]) -> list[tuple[int, Features]]:
    """Return (index of the reading, its features) for every reading that has enough history."""
    window = FeatureWindow()
    rows = []
    for index, (temperature, humidity) in enumerate(readings):
        features = window.push(temperature, humidity)
        if features is not None:
            rows.append((index, features))
    return rows
