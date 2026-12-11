import threading

import pytest

from web_ui.state import (
    FAN_TIMEOUT_MS,
    NODE_TIMEOUT_MS,
    SOURCE_LOCAL,
    SOURCE_REMOTE,
    FanCommands,
    Layout,
    RoomState,
)


NOW = 1_900_000_000_000
LAYOUT = Layout(prefix="iot", nodes=("env-01", "env-02"), fan="fan-01")


@pytest.fixture
def state():
    return RoomState(LAYOUT)


def node(snapshot, device_id):
    return next(entry for entry in snapshot["nodes"] if entry["id"] == device_id)


def kinds(snapshot):
    return [event["kind"] for event in snapshot["events"]]


def test_snapshot_lists_configured_nodes_before_any_message(state):
    snapshot = state.snapshot(NOW)

    assert [entry["id"] for entry in snapshot["nodes"]] == ["env-01", "env-02"]
    assert node(snapshot, "env-01") == {
        "id": "env-01", "online": False, "temperature": None, "humidity": None,
        "led_on": None, "age_ms": None, "anomaly": None, "score": None,
        "edge_anomaly": None, "edge_score": None,
    }
    assert snapshot["fan"] == {"id": "fan-01", "online": False, "fan_on": None, "age_ms": None}


def test_telemetry_shows_the_reading_and_its_age(state):
    state.on_message("iot/env-01/telemetry", {"temperature": 31.4, "humidity": 65.1}, NOW)

    entry = node(state.snapshot(NOW + 1_500), "env-01")

    assert entry["temperature"] == 31.4
    assert entry["humidity"] == 65.1
    assert entry["online"] is True
    assert entry["age_ms"] == 1_500


def test_node_goes_offline_when_its_reading_is_stale(state):
    state.on_message("iot/env-01/telemetry", {"temperature": 31.4, "humidity": 65.1}, NOW)

    entry = node(state.snapshot(NOW + NODE_TIMEOUT_MS + 1), "env-01")

    assert entry["online"] is False
    assert entry["temperature"] == 31.4


def test_node_state_reports_the_led(state):
    state.on_message("iot/env-01/state", {"led_on": True, "neo_on": False, "rgb": [0, 0, 255]}, NOW)

    assert node(state.snapshot(NOW), "env-01")["led_on"] is True


def test_telemetry_from_an_unconfigured_device_is_ignored(state):
    state.on_message("iot/hr-01/telemetry", {"heart_rate": 60}, NOW)

    assert [entry["id"] for entry in state.snapshot(NOW)["nodes"]] == ["env-01", "env-02"]


@pytest.mark.parametrize("payload", [
    {"temperature": "hot", "humidity": 65.1},
    {"temperature": True, "humidity": 65.1},
    {"humidity": 65.1},
    ["not", "an", "object"],
])
def test_malformed_telemetry_is_rejected(state, payload):
    with pytest.raises(ValueError):
        state.on_message("iot/env-01/telemetry", payload, NOW)


def test_fan_telemetry_sets_the_fan_state_and_logs_changes_only(state):
    state.on_message("iot/fan-01/telemetry", {"fan_on": True}, NOW)
    state.on_message("iot/fan-01/telemetry", {"fan_on": True}, NOW + 30_000)

    snapshot = state.snapshot(NOW + 31_000)

    assert snapshot["fan"] == {"id": "fan-01", "online": True, "fan_on": True, "age_ms": 1_000}
    assert kinds(snapshot) == ["fan"]


def test_fan_goes_offline_when_it_stops_reporting(state):
    state.on_message("iot/fan-01/telemetry", {"fan_on": True}, NOW)

    assert state.snapshot(NOW + FAN_TIMEOUT_MS + 1)["fan"]["online"] is False


def test_fan_telemetry_requires_a_boolean(state):
    with pytest.raises(ValueError):
        state.on_message("iot/fan-01/telemetry", {"fan_on": 1}, NOW)


def test_commands_are_logged_with_their_source(state):
    request = {"request_id": "a", "method": "setFan", "params": {"on": True}, "expires_at": NOW + 5_000}
    state.on_message("iot/fan-01/rpc/request", request, NOW)
    state.on_message("iot/fan-01/rpc/request", {**request, "request_id": "b"}, NOW + 1, local_request=True)

    events = state.snapshot(NOW + 2)["events"]

    assert [(event["kind"], event["source"], event["on"]) for event in events] == [
        ("command", SOURCE_LOCAL, True),
        ("command", SOURCE_REMOTE, True),
    ]


def test_results_are_logged_with_the_adapter_error(state):
    state.on_message(
        "iot/fan-01/rpc/response",
        {"request_id": "a", "data": {"success": False, "error": "fan_unreachable"}},
        NOW,
    )

    event = state.snapshot(NOW)["events"][0]

    assert (event["kind"], event["success"], event["error"]) == ("result", False, "fan_unreachable")


def test_module_status_is_listed_and_logged_when_it_changes(state):
    state.on_message("sys/serial-bridge/status", {"ts": NOW, "status": "online"}, NOW)
    state.on_message("sys/serial-bridge/status", {"ts": NOW + 1, "status": "online"}, NOW + 1)
    state.on_message("sys/serial-bridge/status", {"status": "offline"}, NOW + 2)

    snapshot = state.snapshot(NOW + 3)

    assert snapshot["modules"] == [{"name": "serial-bridge", "status": "offline"}]
    assert kinds(snapshot) == ["module", "module"]


def test_event_log_keeps_only_the_newest_entries():
    state = RoomState(LAYOUT, max_events=2)
    for index, on in enumerate([True, False, True]):
        state.on_message("iot/fan-01/telemetry", {"fan_on": on}, NOW + index)

    events = state.snapshot(NOW + 10)["events"]

    assert [event["ts"] for event in events] == [NOW + 2, NOW + 1]


def test_ai_result_is_shown_on_the_node_it_is_about(state):
    state.on_message("iot/ai-01/telemetry", {"env_02_anomaly": 1, "env_02_score": -0.93}, NOW)

    snapshot = state.snapshot(NOW + 500)

    assert (node(snapshot, "env-02")["anomaly"], node(snapshot, "env-02")["score"]) == (True, -0.93)
    assert (node(snapshot, "env-01")["anomaly"], node(snapshot, "env-01")["score"]) == (None, None)


def test_ai_result_expires_with_the_readings(state):
    state.on_message("iot/ai-01/telemetry", {"env_02_anomaly": 1, "env_02_score": -0.93}, NOW)

    entry = node(state.snapshot(NOW + NODE_TIMEOUT_MS + 1), "env-02")

    assert (entry["anomaly"], entry["score"]) == (None, None)


def test_anomaly_is_logged_once_when_it_starts(state):
    for offset, flag in enumerate([0, 1, 1, 0, 1]):
        state.on_message("iot/ai-01/telemetry", {"env_02_anomaly": flag, "env_02_score": -float(flag)}, NOW + offset)

    events = state.snapshot(NOW + 10)["events"]

    assert [(event["kind"], event["device"]) for event in events] == [("anomaly", "env-02")] * 2


def test_ai_result_with_a_wrong_type_is_rejected(state):
    with pytest.raises(ValueError):
        state.on_message("iot/ai-01/telemetry", {"env_02_anomaly": "yes", "env_02_score": -0.93}, NOW)


def test_layout_subscribes_to_everything_the_page_shows():
    assert LAYOUT.subscriptions() == [
        "iot/+/telemetry",
        "iot/+/state",
        "iot/fan-01/rpc/request",
        "iot/fan-01/rpc/response",
        "sys/+/status",
    ]


def test_fan_command_follows_the_bus_contract():
    commands = FanCommands(ttl_ms=8_000)

    request = commands.create(True, NOW)

    assert request["method"] == "setFan"
    assert request["params"] == {"on": True}
    assert request["expires_at"] == NOW + 8_000
    assert commands.is_local(request["request_id"]) is True
    assert commands.is_local("someone-else") is False


def test_wait_returns_the_adapter_reply_for_that_request():
    commands = FanCommands(ttl_ms=8_000)
    request = commands.create(True, NOW)
    reply = {"request_id": request["request_id"], "data": {"success": True, "fan_on": True}}

    threading.Timer(0.05, commands.resolve, args=(reply,)).start()

    assert commands.wait(request["request_id"], timeout_s=2) == {"success": True, "fan_on": True}


def test_wait_gives_up_when_no_adapter_answers():
    commands = FanCommands(ttl_ms=8_000)
    request = commands.create(True, NOW)
    commands.resolve({"request_id": "someone-else", "data": {"success": True, "fan_on": True}})

    assert commands.wait(request["request_id"], timeout_s=0.05) is None


def test_on_device_verdict_is_shown_with_the_reading(state):
    state.on_message(
        "iot/env-01/telemetry",
        {"temperature": 28.6, "humidity": 43.2, "tinyml_anomaly": 0, "tinyml_score": 0.015},
        NOW,
    )

    entry = node(state.snapshot(NOW), "env-01")

    assert (entry["edge_anomaly"], entry["edge_score"]) == (False, 0.015)


def test_node_without_its_own_model_has_no_on_device_verdict(state):
    state.on_message("iot/env-02/telemetry", {"temperature": 27.0, "humidity": 64.0}, NOW)

    entry = node(state.snapshot(NOW), "env-02")

    assert (entry["edge_anomaly"], entry["edge_score"]) == (None, None)


def test_on_device_verdict_expires_with_the_reading(state):
    state.on_message(
        "iot/env-01/telemetry",
        {"temperature": 28.6, "humidity": 43.2, "tinyml_anomaly": 1, "tinyml_score": 7.3},
        NOW,
    )

    entry = node(state.snapshot(NOW + NODE_TIMEOUT_MS + 1), "env-01")

    assert (entry["edge_anomaly"], entry["edge_score"]) == (None, None)


def test_on_device_anomaly_is_logged_once_when_it_starts(state):
    for offset, flag in enumerate([0, 1, 1, 0, 1]):
        state.on_message(
            "iot/env-01/telemetry",
            {"temperature": 28.6, "humidity": 43.2, "tinyml_anomaly": flag, "tinyml_score": float(flag)},
            NOW + offset,
        )

    events = state.snapshot(NOW + 5)["events"]

    assert [(event["kind"], event["device"]) for event in events] == [("edge_anomaly", "env-01")] * 2


def test_on_device_verdict_with_a_wrong_type_is_rejected(state):
    with pytest.raises(ValueError, match="tinyml_anomaly"):
        state.on_message(
            "iot/env-01/telemetry",
            {"temperature": 28.6, "humidity": 43.2, "tinyml_anomaly": "yes", "tinyml_score": 1.0},
            NOW,
        )
