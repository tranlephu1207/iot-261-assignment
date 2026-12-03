import pytest

from tinyml.windows import (
    FEATURE_COUNT,
    HUMIDITY_SCALE,
    TEMPERATURE_SCALE,
    WINDOW_SIZE,
    in_any_range,
    sliding_windows,
    split_segments,
    window_features,
)


def steady(count: int, temperature: float = 28.0, humidity: float = 45.0) -> list[tuple[float, float]]:
    return [(temperature, humidity)] * count


def test_steady_window_has_all_zero_features():
    assert window_features(steady(WINDOW_SIZE)) == [0.0] * FEATURE_COUNT


def test_features_are_scaled_distance_from_the_window_median():
    window = steady(WINDOW_SIZE - 1) + [(29.0, 49.0)]

    features = window_features(window)

    assert features[:-2] == [0.0] * (FEATURE_COUNT - 2)
    assert features[-2] == pytest.approx(1.0 / TEMPERATURE_SCALE)
    assert features[-1] == pytest.approx(4.0 / HUMIDITY_SCALE)


def test_median_of_an_even_window_is_the_mean_of_the_two_middle_values():
    window = [(28.0, 45.0)] * 5 + [(28.2, 45.0)] * 5

    features = window_features(window)

    assert features[0] == pytest.approx(-0.1 / TEMPERATURE_SCALE)
    assert features[-2] == pytest.approx(0.1 / TEMPERATURE_SCALE)


def test_window_of_the_wrong_length_is_rejected():
    with pytest.raises(ValueError, match="exactly"):
        window_features(steady(WINDOW_SIZE - 1))


def test_sliding_windows_cover_every_position():
    segment = steady(WINDOW_SIZE + 2)

    windows = sliding_windows(segment)

    assert len(windows) == 3
    assert all(len(window) == WINDOW_SIZE for window in windows)


def test_segment_shorter_than_a_window_gives_no_windows():
    assert sliding_windows(steady(WINDOW_SIZE - 1)) == []


def test_readings_split_where_the_log_has_a_gap():
    stamped = [(0, 28.0, 45.0), (2000, 28.1, 45.0), (60_000, 28.5, 44.0), (62_000, 28.5, 44.1)]

    segments = split_segments(stamped, max_gap_ms=10_000)

    assert segments == [[(28.0, 45.0), (28.1, 45.0)], [(28.5, 44.0), (28.5, 44.1)]]


def test_no_readings_give_no_segments():
    assert split_segments([]) == []


def test_range_check_includes_the_start_and_excludes_the_end():
    ranges = [(1000, 2000)]

    assert in_any_range(1000, ranges)
    assert in_any_range(1999, ranges)
    assert not in_any_range(2000, ranges)
    assert not in_any_range(999, ranges)
