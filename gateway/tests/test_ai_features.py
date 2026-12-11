import pytest

from ai_engine.features import MIN_HISTORY, FeatureWindow, feature_rows


def warmed_up(temperature=26.0, humidity=60.0, **options):
    window = FeatureWindow(**options)
    for _ in range(options.get("min_history", MIN_HISTORY)):
        window.push(temperature, humidity)
    return window


def test_no_features_until_there_is_enough_history():
    window = FeatureWindow()

    results = [window.push(26.0, 60.0) for _ in range(MIN_HISTORY)]

    assert results == [None] * MIN_HISTORY


def test_features_are_the_deviation_from_the_recent_median():
    window = warmed_up(26.0, 60.0)

    assert window.push(28.0, 65.0) == pytest.approx((2.0, 5.0))


def test_one_spike_in_the_history_does_not_move_the_baseline():
    window = warmed_up(26.0, 60.0)
    window.push(48.5, 22.1)

    assert window.push(26.0, 60.0) == pytest.approx((0.0, 0.0))


def test_old_readings_leave_the_window():
    window = warmed_up(10.0, 10.0, size=3, min_history=3)
    for _ in range(3):
        window.push(20.0, 20.0)

    assert window.push(20.0, 20.0) == pytest.approx((0.0, 0.0))


def test_feature_rows_keep_the_index_of_each_reading():
    readings = [(26.0, 60.0)] * MIN_HISTORY + [(27.0, 61.0)]

    rows = feature_rows(readings)

    assert [index for index, _features in rows] == [MIN_HISTORY]
    assert rows[0][1] == pytest.approx((1.0, 1.0))
