import pytest

from ai_engine.features import feature_rows
from ai_engine.model import (
    MIN_TRAINING_ROWS,
    evaluate,
    fit_detector,
    load_detectors,
    save_detectors,
)
from ai_engine.train import parse_pairs, train_device


# The loop Node_2's firmware replays, as the serial line reports it (one decimal).
NODE_2_LOOP = [
    (26.5, 65.1), (26.6, 65.0), (26.8, 64.8), (26.8, 64.6), (48.5, 22.1),
    (26.9, 64.5), (26.9, 64.3), (27.1, 64.1), (27.1, 63.9), (27.0, 98.8),
    (27.1, 63.8), (27.2, 63.7), (27.1, 63.9), (27.0, 64.0), (5.2, 12.4),
]
KNOWN_ANOMALIES = [(48.5, 22.1), (27.0, 98.8), (5.2, 12.4)]
READINGS = NODE_2_LOOP * 20


def labelled_features():
    rows = feature_rows(READINGS)
    return [(features, READINGS[index] in KNOWN_ANOMALIES) for index, features in rows]


@pytest.fixture(scope="module")
def detector():
    return fit_detector([features for features, is_anomaly in labelled_features() if not is_anomaly])


def test_detector_flags_every_known_anomaly(detector):
    verdicts = [detector.judge(features) for features, is_anomaly in labelled_features() if is_anomaly]

    assert all(verdict.anomaly for verdict in verdicts)


def test_detector_accepts_every_normal_reading(detector):
    verdicts = [detector.judge(features) for features, is_anomaly in labelled_features() if not is_anomaly]

    assert not any(verdict.anomaly for verdict in verdicts)


def test_score_is_lower_for_an_anomaly_than_for_a_normal_reading(detector):
    assert detector.judge((21.6, -42.0)).score < detector.judge((0.0, 0.1)).score


def test_fitting_needs_enough_rows():
    with pytest.raises(ValueError, match=str(MIN_TRAINING_ROWS)):
        fit_detector([(0.0, 0.0)] * (MIN_TRAINING_ROWS - 1))


def test_evaluate_counts_each_outcome():
    truth = [True, True, False, False, False]
    predicted = [True, False, True, False, False]

    assert evaluate(truth, predicted) == {
        "tp": 1, "fp": 1, "fn": 1, "tn": 2, "precision": 0.5, "recall": 0.5,
    }


def test_evaluate_leaves_undefined_ratios_empty():
    report = evaluate([False, False], [False, False])

    assert report["precision"] is None
    assert report["recall"] is None


def test_saved_detectors_judge_the_same_after_loading(tmp_path, detector):
    path = tmp_path / "data" / "model.joblib"

    save_detectors(path, {"env-02": detector})
    loaded = load_detectors(path)

    assert loaded["env-02"].judge((21.6, -42.0)) == detector.judge((21.6, -42.0))


def test_loading_a_missing_model_says_how_to_make_one(tmp_path):
    with pytest.raises(FileNotFoundError, match="ai_engine.train"):
        load_detectors(tmp_path / "missing.joblib")


def test_parse_pairs_reads_temperature_humidity_pairs():
    assert parse_pairs("48.5:22.1, 5.2:12.4") == [(48.5, 22.1), (5.2, 12.4)]
    assert parse_pairs("") == []


@pytest.mark.parametrize("raw", ["48.5", "a:b", "1:2:3"])
def test_parse_pairs_rejects_malformed_input(raw):
    with pytest.raises(ValueError):
        parse_pairs(raw)


def test_training_holds_out_readings_and_reports_how_the_detector_did():
    _detector, report = train_device(READINGS, KNOWN_ANOMALIES, holdout=0.3)

    assert report["recall"] == 1.0
    assert report["fp"] == 0
    assert report["fn"] == 0
    assert report["trained_on"] + report["tn"] == sum(not flag for _f, flag in labelled_features())


def test_training_refuses_too_little_data():
    with pytest.raises(ValueError):
        train_device(NODE_2_LOOP * 2, KNOWN_ANOMALIES, holdout=0.3)
