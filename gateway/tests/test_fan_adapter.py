import pytest

from fan_adapter.adapter import FanAdapter, Topics


TOPICS = Topics(
    request="iot/fan-01/rpc/request",
    response="iot/fan-01/rpc/response",
    telemetry="iot/fan-01/telemetry",
    actuator_state="iot/env-01/state",
    actuator_command="iot/env-01/cmd",
)
NOW = 1_900_000_000_000
CONFIRM_TIMEOUT_MS = 6_000
REPORT_INTERVAL_MS = 30_000


@pytest.fixture
def sent():
    return []


@pytest.fixture
def adapter(sent):
    return FanAdapter(
        publish=lambda topic, payload: sent.append((topic, payload)),
        topics=TOPICS,
        confirm_timeout_ms=CONFIRM_TIMEOUT_MS,
        report_interval_ms=REPORT_INTERVAL_MS,
    )


def request(request_id="abc", on=True, expires_in_ms=10_000, **overrides):
    payload = {
        "request_id": request_id,
        "method": "setFan",
        "params": {"on": on},
        "expires_at": NOW + expires_in_ms,
    }
    return {**payload, **overrides}


def replies(sent):
    return [payload for topic, payload in sent if topic == TOPICS.response]


def commands(sent):
    return [payload["command"] for topic, payload in sent if topic == TOPICS.actuator_command]


def reports(sent):
    return [payload for topic, payload in sent if topic == TOPICS.telemetry]


def test_request_turns_the_led_on_without_replying_yet(adapter, sent):
    adapter.on_request(request(on=True), NOW)

    assert commands(sent) == ["LED_ON"]
    assert replies(sent) == []


def test_replies_success_only_after_the_node_reports_the_led_state(adapter, sent):
    adapter.on_request(request(on=True), NOW)

    adapter.on_actuator_state({"led_on": True}, NOW + 1_500)

    assert replies(sent) == [{"request_id": "abc", "data": {"success": True, "fan_on": True}}]
    assert reports(sent) == [{"fan_on": True}]


def test_resends_the_command_when_the_node_still_reports_the_old_state(adapter, sent):
    adapter.on_request(request(on=True), NOW)

    adapter.on_actuator_state({"led_on": False}, NOW + 500)

    assert commands(sent) == ["LED_ON", "LED_ON"]
    assert replies(sent) == []


def test_replies_fan_unreachable_when_no_confirmation_arrives(adapter, sent):
    adapter.on_request(request(on=True), NOW)

    adapter.tick(NOW + CONFIRM_TIMEOUT_MS - 1)
    assert replies(sent) == []
    adapter.tick(NOW + CONFIRM_TIMEOUT_MS)

    assert replies(sent) == [
        {"request_id": "abc", "data": {"success": False, "error": "fan_unreachable"}}
    ]


def test_deadline_never_exceeds_the_request_expiry(adapter, sent):
    adapter.on_request(request(expires_in_ms=2_000), NOW)

    adapter.tick(NOW + 2_000)

    assert replies(sent)[0]["data"]["error"] == "fan_unreachable"


def test_drops_requests_that_already_expired(adapter, sent):
    adapter.on_request(request(expires_in_ms=0), NOW)

    assert sent == []


def test_duplicate_of_a_pending_request_is_ignored(adapter, sent):
    adapter.on_request(request(), NOW)

    adapter.on_request(request(), NOW + 100)

    assert commands(sent) == ["LED_ON"]


def test_duplicate_of_a_finished_request_gets_the_same_reply(adapter, sent):
    adapter.on_request(request(), NOW)
    adapter.on_actuator_state({"led_on": True}, NOW + 1_000)

    adapter.on_request(request(), NOW + 2_000)

    assert replies(sent) == [
        {"request_id": "abc", "data": {"success": True, "fan_on": True}},
        {"request_id": "abc", "data": {"success": True, "fan_on": True}},
    ]
    assert commands(sent) == ["LED_ON"]


def test_repeated_requests_for_the_same_state_are_all_confirmed(adapter, sent):
    adapter.on_request(request("a", on=True), NOW)
    adapter.on_request(request("b", on=True), NOW + 100)

    adapter.on_actuator_state({"led_on": True}, NOW + 1_000)

    assert [reply["request_id"] for reply in replies(sent)] == ["a", "b"]
    assert all(reply["data"]["success"] for reply in replies(sent))


def test_newer_opposite_request_supersedes_the_pending_one(adapter, sent):
    adapter.on_request(request("a", on=True), NOW)

    adapter.on_request(request("b", on=False), NOW + 100)
    adapter.on_actuator_state({"led_on": False}, NOW + 1_000)

    assert replies(sent) == [
        {"request_id": "a", "data": {"success": False, "error": "superseded"}},
        {"request_id": "b", "data": {"success": True, "fan_on": False}},
    ]


@pytest.mark.parametrize(
    ("overrides", "error"),
    [
        ({"method": "setSpeed"}, "unsupported_method"),
        ({"params": {"on": 1}}, "params_require_boolean_on"),
        ({"params": None}, "params_require_boolean_on"),
    ],
)
def test_replies_with_an_error_for_unsupported_requests(adapter, sent, overrides, error):
    adapter.on_request(request(**overrides), NOW)

    assert replies(sent) == [{"request_id": "abc", "data": {"success": False, "error": error}}]
    assert commands(sent) == []


@pytest.mark.parametrize(
    "payload",
    [
        "setFan",
        {"method": "setFan"},
        {"request_id": 7, "expires_at": NOW + 1},
        {"request_id": "abc"},
        {"request_id": "abc", "expires_at": "soon"},
    ],
)
def test_rejects_requests_it_cannot_answer(adapter, payload):
    with pytest.raises(ValueError):
        adapter.on_request(payload, NOW)


def test_rejects_state_without_boolean_led(adapter):
    with pytest.raises(ValueError):
        adapter.on_actuator_state({"led_on": 1}, NOW)


def test_reports_fan_state_only_when_it_changes(adapter, sent):
    adapter.on_actuator_state({"led_on": False}, NOW)
    adapter.on_actuator_state({"led_on": False}, NOW + 2_000)
    adapter.on_actuator_state({"led_on": True}, NOW + 4_000)

    assert reports(sent) == [{"fan_on": False}, {"fan_on": True}]


def test_repeats_the_report_on_the_interval_while_state_is_fresh(adapter, sent):
    adapter.on_actuator_state({"led_on": True}, NOW)
    adapter.on_actuator_state({"led_on": True}, NOW + REPORT_INTERVAL_MS - 1_000)

    adapter.tick(NOW + REPORT_INTERVAL_MS)

    assert reports(sent) == [{"fan_on": True}, {"fan_on": True}]


def test_stops_reporting_when_the_node_goes_silent(adapter, sent):
    adapter.on_actuator_state({"led_on": True}, NOW)

    adapter.tick(NOW + REPORT_INTERVAL_MS * 3)

    assert reports(sent) == [{"fan_on": True}]
