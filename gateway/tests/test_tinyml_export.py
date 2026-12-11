import re

import pytest

from tinyml.export import render_header
from tinyml.windows import FEATURE_COUNT, WINDOW_SIZE


def header(model: bytes = b"\x01\x02\xff", threshold: float = 0.04) -> str:
    return render_header(
        model=model,
        error_threshold=threshold,
        self_test_input=[0.5] * FEATURE_COUNT,
        self_test_error=0.125,
    )


def test_header_carries_the_model_bytes_and_their_count():
    text = header(model=b"\x01\x02\xff")

    assert "ANOMALY_MODEL_SIZE = 3;" in text
    assert "0x01, 0x02, 0xff" in text


def test_header_carries_the_window_size_and_threshold():
    text = header(threshold=0.04)

    assert f"ANOMALY_WINDOW_SIZE = {WINDOW_SIZE};" in text
    assert "ANOMALY_ERROR_THRESHOLD = 4.000000000e-02f;" in text


def test_every_float_literal_is_valid_c():
    text = header()

    literals = re.findall(r"(?<=[ ={])-?\d[\d.e+-]*f\b", text)
    assert literals
    assert all(re.fullmatch(r"-?\d\.\d+e[+-]\d+f", literal) for literal in literals)


def test_self_test_vector_has_one_value_per_feature():
    text = header()

    body = re.search(r"ANOMALY_SELF_TEST_INPUT\[\d+\] = \{(.*?)\};", text, re.S).group(1)
    assert len(body.split(",")) == FEATURE_COUNT


def test_long_models_wrap_onto_several_lines():
    text = header(model=bytes(range(40)))

    assert max(len(line) for line in text.splitlines()) < 100


def test_empty_model_is_rejected():
    with pytest.raises(ValueError, match="empty"):
        header(model=b"")


def test_self_test_vector_of_the_wrong_length_is_rejected():
    with pytest.raises(ValueError, match="self-test"):
        render_header(model=b"\x00", error_threshold=0.1, self_test_input=[0.0], self_test_error=0.0)


def test_threshold_must_be_positive():
    with pytest.raises(ValueError, match="threshold"):
        header(threshold=0.0)
