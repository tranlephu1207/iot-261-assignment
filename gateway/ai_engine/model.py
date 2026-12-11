"""The anomaly detector: a one-class SVM that learns what normal readings look like."""

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import joblib
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import OneClassSVM

from ai_engine.features import Features


MIN_TRAINING_ROWS = 40
NU = 0.02
# Scores run from 0 at the edge of the learned normal region down to -1 for a
# reading unlike anything in training. Sensor values repeat a lot, so many
# normal readings sit right on the edge; cutting at 0 would flag them.
ANOMALY_BELOW = -0.5
SCORE_DECIMALS = 3
MODEL_FORMAT = 1


@dataclass(frozen=True)
class Verdict:
    anomaly: bool
    score: float


@dataclass(frozen=True)
class Detector:
    pipeline: Pipeline
    novelty_level: float

    def judge(self, features: Features) -> Verdict:
        decision = float(self.pipeline.decision_function([list(features)])[0])
        score = round(decision / self.novelty_level, SCORE_DECIMALS)
        return Verdict(anomaly=score < ANOMALY_BELOW, score=score)


def fit_detector(rows: Sequence[Features]) -> Detector:
    """Fit on readings that are known to be normal."""
    if len(rows) < MIN_TRAINING_ROWS:
        raise ValueError(f"Need at least {MIN_TRAINING_ROWS} normal readings to train, got {len(rows)}")
    pipeline = make_pipeline(StandardScaler(), OneClassSVM(nu=NU, gamma="scale"))
    pipeline.fit([list(row) for row in rows])
    novelty_level = abs(float(pipeline[-1].intercept_[0]))
    if novelty_level == 0:
        raise ValueError("Training produced a detector that cannot tell readings apart")
    return Detector(pipeline=pipeline, novelty_level=novelty_level)


def _ratio(part: int, whole: int) -> float | None:
    return part / whole if whole else None


def evaluate(truth: Sequence[bool], predicted: Sequence[bool]) -> dict:
    pairs = list(zip(truth, predicted))
    tp = sum(actual and flagged for actual, flagged in pairs)
    fp = sum(not actual and flagged for actual, flagged in pairs)
    fn = sum(actual and not flagged for actual, flagged in pairs)
    tn = sum(not actual and not flagged for actual, flagged in pairs)
    return {
        "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        "precision": _ratio(tp, tp + fp), "recall": _ratio(tp, tp + fn),
    }


def save_detectors(path: Path, detectors: dict[str, Detector]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"format": MODEL_FORMAT, "detectors": detectors}, path)


def load_detectors(path: Path) -> dict[str, Detector]:
    """Load a model file written by save_detectors.

    joblib files run code when loaded, so only load one this gateway trained.
    """
    if not path.exists():
        raise FileNotFoundError(f"No model at {path}; train one with: python -m ai_engine.train")
    stored = joblib.load(path)
    if not isinstance(stored, dict) or stored.get("format") != MODEL_FORMAT:
        raise ValueError(f"{path} is not a model this version can read; train it again")
    return stored["detectors"]
