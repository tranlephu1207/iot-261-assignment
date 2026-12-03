import pytest

from common.config import parse_node_map
from serial_bridge.protocol import LineBuffer, build_command, parse_telemetry


MASTER_LINE = (
    "TELEMETRY node: 1, Single LED: 1, Neo LED: 0, rgb: (0,0,255), "
    "temperature: 26.5 °C, humidity: 65.1 %"
)


def test_parses_master_telemetry_line():
    reading = parse_telemetry(MASTER_LINE)

    assert reading.node == 1
    assert reading.telemetry() == {"temperature": 26.5, "humidity": 65.1}
    assert reading.state() == {"led_on": True, "neo_on": False, "rgb": [0, 0, 255]}
    assert reading.has_measurement


def test_parses_telemetry_after_interleaved_garbage():
    reading = parse_telemetry("SEND_STATUS SUCC" + MASTER_LINE)

    assert reading.node == 1


def test_parses_telemetry_when_degree_sign_is_mangled():
    reading = parse_telemetry(MASTER_LINE.replace("°", "��"))

    assert reading.telemetry() == {"temperature": 26.5, "humidity": 65.1}


def test_parses_negative_temperature():
    reading = parse_telemetry(MASTER_LINE.replace("26.5", "-3.2"))

    assert reading.temperature == -3.2


@pytest.mark.parametrize(
    "line",
    [
        "PONG NODE = 1, SEQUENCE = 4",
        "ACK QUEUE_OK CMD = LED, NODE = 1, ACTION = LED_ON, SEQUENCE = 9",
        "TELEMETRY node: 1, Single LED: 1, Neo LED: 0, rgb: (0,0,255), temperature: nan",
        "",
    ],
)
def test_returns_none_for_lines_that_are_not_telemetry(line):
    assert parse_telemetry(line) is None


def test_zero_zero_reading_is_treated_as_sensor_failure():
    line = MASTER_LINE.replace("26.5", "0.0").replace("65.1", "0.0")

    assert not parse_telemetry(line).has_measurement


@pytest.mark.parametrize(
    ("payload", "expected"),
    [
        ({"command": "LED_ON"}, "NODE1 LED_ON"),
        ({"command": "led_off"}, "NODE1 LED_OFF"),
        ({"command": "PING"}, "NODE1 PING"),
        ({"command": "RGB", "rgb": [255, 0, 16]}, "NODE1 RGB 255 0 16"),
    ],
)
def test_builds_master_command_lines(payload, expected):
    assert build_command(1, payload) == expected


@pytest.mark.parametrize(
    "payload",
    [
        {"command": "REBOOT"},
        {"command": "LED_ON\nNODE2 LED_ON"},
        {"command": "RGB"},
        {"command": "RGB", "rgb": [256, 0, 0]},
        {"command": "RGB", "rgb": [1, 2]},
        {"command": "RGB", "rgb": [True, 0, 0]},
        {"command": 5},
        "LED_ON",
    ],
)
def test_rejects_invalid_command_payloads(payload):
    with pytest.raises(ValueError):
        build_command(1, payload)


def test_rejects_nodes_the_master_would_broadcast():
    with pytest.raises(ValueError):
        build_command(3, {"command": "LED_ON"})


def test_line_buffer_joins_chunks_split_mid_line():
    lines = LineBuffer()

    assert lines.feed(b"TELEMETRY node") == []
    assert lines.feed(b": 1\r\nPONG NODE = 2\r\nACK") == ["TELEMETRY node: 1", "PONG NODE = 2"]
    assert lines.feed(b" QUEUE_OK\n") == ["ACK QUEUE_OK"]


def test_line_buffer_drops_runaway_data_without_newline():
    lines = LineBuffer()

    lines.feed(b"x" * 5000)

    assert lines.feed(b"PONG\n") == ["PONG"]


def test_parses_node_map():
    assert parse_node_map("1:env-01, 2:env-02") == {1: "env-01", 2: "env-02"}


@pytest.mark.parametrize("raw", ["", "1", "1:a/b", "1:env-01,2:env-01", "x:env-01"])
def test_rejects_invalid_node_map(raw):
    with pytest.raises(ValueError):
        parse_node_map(raw)


def test_line_without_an_on_device_verdict_adds_no_tinyml_keys():
    reading = parse_telemetry(MASTER_LINE + ", tinyml: 0, score: 0.000")

    assert reading.telemetry() == {"temperature": 26.5, "humidity": 65.1}


def test_on_device_normal_verdict_reaches_the_telemetry():
    reading = parse_telemetry(MASTER_LINE + ", tinyml: 1, score: 0.123")

    assert reading.telemetry() == {
        "temperature": 26.5, "humidity": 65.1, "tinyml_anomaly": 0, "tinyml_score": 0.123,
    }


def test_on_device_anomaly_verdict_reaches_the_telemetry():
    reading = parse_telemetry(MASTER_LINE + ", tinyml: 2, score: 3.417")

    assert reading.telemetry()["tinyml_anomaly"] == 1
    assert reading.telemetry()["tinyml_score"] == 3.417


def test_unreadable_on_device_score_keeps_the_measurement():
    reading = parse_telemetry(MASTER_LINE + ", tinyml: 2, score: nan")

    assert reading.telemetry() == {"temperature": 26.5, "humidity": 65.1}
