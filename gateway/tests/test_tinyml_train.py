from datetime import datetime

import pytest

from tinyml.train import parse_ranges, shift_newest, split_three, train_and_export
from tinyml.windows import WINDOW_SIZE


def test_ranges_are_read_as_local_time_in_milliseconds():
    ranges = parse_ranges("2026-01-01T10:00/2026-01-01T10:20")

    start = int(datetime(2026, 1, 1, 10, 0).timestamp() * 1000)
    assert ranges == [(start, start + 20 * 60 * 1000)]


def test_several_ranges_are_separated_by_commas():
    ranges = parse_ranges("2026-01-01T10:00/2026-01-01T10:20, 2026-01-01T11:00/2026-01-01T11:05")

    assert len(ranges) == 2


def test_empty_text_means_no_ranges():
    assert parse_ranges("") == []


def test_range_without_an_end_is_rejected():
    with pytest.raises(ValueError, match="START/END"):
        parse_ranges("2026-01-01T10:00")


def test_range_that_ends_before_it_starts_is_rejected():
    with pytest.raises(ValueError, match="after"):
        parse_ranges("2026-01-01T10:20/2026-01-01T10:00")


def test_segment_is_split_in_time_order_without_losing_readings():
    segment = [(float(index), 50.0) for index in range(100)]

    training, validation, test = split_three(segment)

    assert (len(training), len(validation), len(test)) == (60, 20, 20)
    assert training + validation + test == segment


def test_shift_changes_only_the_newest_reading():
    window = [(28.0, 45.0)] * WINDOW_SIZE

    shifted = shift_newest(window, 1.0, -5.0)

    assert shifted[:-1] == window[:-1]
    assert shifted[-1] == (29.0, 40.0)
    assert window[-1] == (28.0, 45.0)


def test_training_exports_a_model_that_tells_a_jump_from_a_calm_room():
    pytest.importorskip("tensorflow")
    readings = [
        (index * 2000, 28.0 + 0.1 * ((index // 40) % 2), 45.0 + 0.1 * ((index // 15) % 3))
        for index in range(600)
    ]

    result = train_and_export(readings, disturbed=[], epochs=30, seed=1)

    assert result.model[4:8] == b"TFL3"
    assert result.report["test_normal"]["flagged"] <= result.report["test_normal"]["windows"] * 0.05
    for fault in result.report["synthetic"]:
        assert fault["flagged"] == fault["windows"]
    assert "ANOMALY_MODEL[]" in result.header
