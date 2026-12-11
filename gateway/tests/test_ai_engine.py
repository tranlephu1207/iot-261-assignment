import pytest

from ai_engine.engine import Engine
from ai_engine.features import MIN_HISTORY
from ai_engine.model import Verdict
from common.ai import anomaly_key, score_key


class SpikeDetector:
    """Calls a reading an anomaly when its temperature is 5 degrees off the baseline."""

    def judge(self, features):
        off_by = abs(features[0])
        return Verdict(anomaly=off_by > 5, score=-off_by)


def reading(temperature=26.0, humidity=60.0):
    return {"temperature": temperature, "humidity": humidity}


@pytest.fixture
def engine():
    engine = Engine({"env-02": SpikeDetector()})
    for _ in range(MIN_HISTORY):
        engine.on_reading("env-02", reading())
    return engine


def test_result_keys_are_named_after_the_device():
    assert anomaly_key("env-02") == "env_02_anomaly"
    assert score_key("env-02") == "env_02_score"


def test_nothing_is_reported_while_the_window_fills():
    engine = Engine({"env-02": SpikeDetector()})

    assert engine.on_reading("env-02", reading()) is None


def test_normal_reading_is_reported_as_zero(engine):
    assert engine.on_reading("env-02", reading(26.0)) == {"env_02_anomaly": 0, "env_02_score": 0.0}


def test_anomalous_reading_is_reported_with_its_score(engine):
    assert engine.on_reading("env-02", reading(48.5)) == {"env_02_anomaly": 1, "env_02_score": -22.5}


def test_device_without_a_trained_detector_is_skipped(engine):
    for _ in range(MIN_HISTORY + 1):
        result = engine.on_reading("env-01", reading())

    assert result is None


def test_each_device_keeps_its_own_history():
    engine = Engine({"env-01": SpikeDetector(), "env-02": SpikeDetector()})
    for _ in range(MIN_HISTORY):
        engine.on_reading("env-01", reading(10.0))
        engine.on_reading("env-02", reading(30.0))

    assert engine.on_reading("env-02", reading(30.0))["env_02_anomaly"] == 0


@pytest.mark.parametrize("payload", [{"temperature": "hot", "humidity": 60.0}, {"humidity": 60.0}, [26.0, 60.0]])
def test_malformed_reading_is_rejected(engine, payload):
    with pytest.raises(ValueError):
        engine.on_reading("env-02", payload)
