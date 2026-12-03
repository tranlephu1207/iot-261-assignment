"""Score each node reading and build the result to publish."""

from typing import Protocol

from ai_engine.features import Features, FeatureWindow
from ai_engine.model import Verdict
from common.ai import anomaly_key, score_key


class Judge(Protocol):
    def judge(self, features: Features) -> Verdict: ...


def _number(payload: dict, key: str) -> float:
    value = payload.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{key} must be a number")
    return value


class Engine:
    def __init__(self, detectors: dict[str, Judge]) -> None:
        self._detectors = detectors
        self._windows: dict[str, FeatureWindow] = {}

    def on_reading(self, device_id: str, payload: object) -> dict | None:
        """Return the telemetry to publish, or None when there is no verdict yet."""
        if not isinstance(payload, dict):
            raise ValueError("payload must be a JSON object")
        temperature = _number(payload, "temperature")
        humidity = _number(payload, "humidity")
        detector = self._detectors.get(device_id)
        if detector is None:
            return None
        features = self._windows.setdefault(device_id, FeatureWindow()).push(temperature, humidity)
        if features is None:
            return None
        verdict = detector.judge(features)
        return {anomaly_key(device_id): int(verdict.anomaly), score_key(device_id): verdict.score}
