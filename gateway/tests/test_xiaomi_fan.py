import threading

from miio import DeviceException
import pytest

from fan_adapter.adapter import FanAdapter
from xiaomi_fan import device, settings
from xiaomi_fan.device import FanError, MiotFan
from xiaomi_fan.link import FanLink
from xiaomi_fan.wiring import TOPIC_COMMAND, build_topics, route


NOW = 1_900_000_000_000
TOKEN = "0123456789abcdef0123456789abcdef"


class FakeFan:
    def __init__(self, power=False, obeys=True):
        self.power = power
        self.obeys = obeys
        self.error = None
        self.calls = []

    def set_power(self, on):
        self.calls.append(("set", on))
        if self.error:
            raise self.error
        if self.obeys:
            self.power = on

    def read_power(self):
        self.calls.append(("read",))
        if self.error:
            raise self.error
        return self.power


@pytest.fixture
def states():
    return []


MAX_COMMAND_AGE_S = 6.0


class Clock:
    def __init__(self):
        self.now = 100.0

    def __call__(self):
        return self.now


def make_link(fan, on_state, stop=None, clock=None):
    return FanLink(
        fan,
        on_state,
        stop or threading.Event(),
        poll_s=0.01,
        retry_s=0.01,
        max_command_age_s=MAX_COMMAND_AGE_S,
        clock=clock or Clock(),
    )


def test_reads_power_from_the_miot_power_property():
    sent = []

    def send(command, parameters):
        sent.append((command, parameters))
        return [{"did": "power", "siid": 2, "piid": 1, "code": 0, "value": True}]

    assert MiotFan(send).read_power() is True
    assert sent == [("get_properties", [{"did": "power", "siid": 2, "piid": 1}])]


def test_sets_power_through_the_miot_power_property():
    sent = []

    def send(command, parameters):
        sent.append((command, parameters))
        return [{"did": "power", "siid": 2, "piid": 1, "code": 0}]

    MiotFan(send).set_power(False)

    assert sent == [("set_properties", [{"did": "power", "siid": 2, "piid": 1, "value": False}])]


@pytest.mark.parametrize(
    "response",
    [
        [],
        None,
        "ok",
        [{"did": "power", "siid": 2, "piid": 1, "code": -4001}],
        [{"did": "power", "siid": 2, "piid": 1, "code": 0, "value": 1}],
        [{"did": "power", "siid": 2, "piid": 1, "code": 0}],
    ],
)
def test_read_fails_on_an_answer_without_a_boolean_power(response):
    with pytest.raises(FanError):
        MiotFan(lambda _command, _parameters: response).read_power()


@pytest.mark.parametrize("response", [[], None, [{"did": "power", "code": -4003}]])
def test_set_fails_when_the_fan_refuses(response):
    with pytest.raises(FanError):
        MiotFan(lambda _command, _parameters: response).set_power(True)


@pytest.mark.parametrize("failure", [DeviceException("no reply"), OSError("down"), KeyError("id")])
def test_any_failure_inside_the_miio_library_becomes_a_fan_error(monkeypatch, failure):
    class BrokenDevice:
        def __init__(self, **_kwargs):
            pass

        def send(self, _command, _parameters, retry_count):
            assert retry_count == 0
            raise failure

    monkeypatch.setattr(device, "Device", BrokenDevice)

    with pytest.raises(FanError):
        device.open_fan("192.168.1.50", TOKEN, 2).read_power()


def test_poll_reports_the_fan_state(states):
    fan = FakeFan(power=True)

    make_link(fan, states.append).step(None)

    assert fan.calls == [("read",)]
    assert states == [True]


def test_command_is_sent_then_confirmed_by_reading_back(states):
    fan = FakeFan(power=False)

    make_link(fan, states.append).step(True)

    assert fan.calls == [("read",), ("set", True), ("read",)]
    assert states == [True]


@pytest.mark.parametrize("power", [True, False])
def test_command_for_the_state_the_fan_is_already_in_is_not_sent(states, power):
    fan = FakeFan(power=power)

    make_link(fan, states.append).step(power)

    assert fan.calls == [("read",)]
    assert states == [power]


def test_reports_the_real_state_when_the_fan_ignores_the_command(states):
    fan = FakeFan(power=False, obeys=False)

    make_link(fan, states.append).step(True)

    assert states == [False]


def test_reports_nothing_while_the_fan_is_unreachable(states):
    fan = FakeFan()
    fan.error = FanError("timeout")
    link = make_link(fan, states.append)

    link.step(True)
    link.step(None)

    assert states == []


def test_reports_again_once_the_fan_is_back(states):
    fan = FakeFan(power=True)
    fan.error = FanError("timeout")
    link = make_link(fan, states.append)
    link.step(None)

    fan.error = None
    link.step(None)

    assert states == [True]


def stop_after_first_state(states, stop):
    def on_state(power):
        states.append(power)
        stop.set()

    return on_state


def test_only_the_newest_queued_command_is_sent(states):
    fan = FakeFan(power=False)
    stop = threading.Event()
    link = make_link(fan, stop_after_first_state(states, stop), stop)
    link.request(True)
    link.request(False)
    link.request(True)

    link.run()

    assert fan.calls == [("read",), ("set", True), ("read",)]


def test_command_that_waited_too_long_is_dropped_and_the_fan_is_only_polled(states):
    fan = FakeFan(power=False)
    stop = threading.Event()
    clock = Clock()
    link = make_link(fan, stop_after_first_state(states, stop), stop, clock)
    link.request(True)
    clock.now += MAX_COMMAND_AGE_S + 0.1

    link.run()

    assert fan.calls == [("read",)]
    assert states == [False]


def test_command_within_its_age_limit_is_still_sent(states):
    fan = FakeFan(power=False)
    stop = threading.Event()
    clock = Clock()
    link = make_link(fan, stop_after_first_state(states, stop), stop, clock)
    link.request(True)
    clock.now += MAX_COMMAND_AGE_S

    link.run()

    assert fan.calls == [("read",), ("set", True), ("read",)]


def test_run_polls_when_no_command_is_queued(states):
    fan = FakeFan(power=True)
    stop = threading.Event()
    link = make_link(fan, stop_after_first_state(states, stop), stop)

    link.run()

    assert fan.calls == [("read",)]
    assert states == [True]


def bus_request(on):
    return {
        "request_id": "abc",
        "method": "setFan",
        "params": {"on": on},
        "expires_at": NOW + 10_000,
    }


def wire(fan):
    published = []
    requested = []
    adapter = FanAdapter(
        publish=lambda name, payload: route(
            name, payload, requested.append, lambda *message: published.append(message)
        ),
        topics=build_topics("iot", "fan-01"),
        confirm_timeout_ms=6_000,
        report_interval_ms=30_000,
    )
    link = make_link(
        fan, lambda power: adapter.on_actuator_state({"led_on": power}, NOW + 1_000)
    )
    return adapter, link, requested, published


def test_set_fan_rpc_switches_the_fan_and_replies_after_confirmation():
    fan = FakeFan(power=False)
    adapter, link, requested, published = wire(fan)

    adapter.on_request(bus_request(True), NOW)
    assert requested == [True]
    assert published == []
    link.step(requested[0])

    assert fan.power is True
    assert published == [
        ("iot/fan-01/telemetry", {"fan_on": True}),
        ("iot/fan-01/rpc/response", {"request_id": "abc", "data": {"success": True, "fan_on": True}}),
    ]


def test_set_fan_rpc_fails_when_the_fan_never_answers():
    fan = FakeFan()
    fan.error = FanError("timeout")
    adapter, link, requested, published = wire(fan)

    adapter.on_request(bus_request(True), NOW)
    link.step(requested[0])
    adapter.tick(NOW + 6_000)

    assert published == [
        (
            "iot/fan-01/rpc/response",
            {"request_id": "abc", "data": {"success": False, "error": "fan_unreachable"}},
        )
    ]


def test_local_command_topic_never_reaches_the_bus():
    published = []
    requested = []

    route(TOPIC_COMMAND, {"command": "LED_OFF"}, requested.append, published.append)

    assert requested == [False]
    assert published == []


def test_reads_fan_settings_from_the_environment(monkeypatch):
    monkeypatch.setenv("XIAOMI_FAN_IP", " 192.168.1.50 ")
    monkeypatch.setenv("XIAOMI_FAN_TOKEN", TOKEN.upper())
    monkeypatch.delenv("XIAOMI_FAN_POLL_S", raising=False)

    assert settings.fan_settings() == settings.FanSettings("192.168.1.50", TOKEN, 5.0)


def test_address_may_be_left_empty_so_the_fan_is_found_by_scanning(monkeypatch):
    monkeypatch.setenv("XIAOMI_FAN_IP", "")
    monkeypatch.setenv("XIAOMI_FAN_TOKEN", TOKEN)

    assert settings.fan_settings().ip is None


def test_any_failure_inside_the_miio_library_means_the_fan_is_unreachable(monkeypatch):
    class BrokenDevice:
        def __init__(self, **_kwargs):
            pass

        def send(self, _command, _parameters, retry_count):
            raise DeviceException("no reply")

    monkeypatch.setattr(device, "Device", BrokenDevice)

    with pytest.raises(device.FanUnreachable):
        device.open_fan("192.168.1.50", TOKEN, 2).read_power()


def test_a_failed_send_is_followed_by_a_fresh_session(monkeypatch):
    sessions = []

    class SessionDevice:
        def __init__(self, **_kwargs):
            sessions.append(self)
            self.is_stale = len(sessions) == 1

        def send(self, _command, _parameters, retry_count):
            if self.is_stale:
                raise DeviceException("no reply")
            return [{"code": 0, "value": True}]

    monkeypatch.setattr(device, "Device", SessionDevice)
    fan = device.open_fan("192.168.1.50", TOKEN, 2)

    with pytest.raises(device.FanUnreachable):
        fan.read_power()

    assert fan.read_power() is True
    assert len(sessions) == 2


@pytest.mark.parametrize(
    ("ip", "token"),
    [
        ("fan.local", TOKEN),
        ("192.168.1.50", ""),
        ("192.168.1.50", "abc123"),
        ("192.168.1.50", "z" * 32),
    ],
)
def test_rejects_a_malformed_address_or_token(monkeypatch, ip, token):
    monkeypatch.setenv("XIAOMI_FAN_IP", ip)
    monkeypatch.setenv("XIAOMI_FAN_TOKEN", token)

    with pytest.raises(ValueError):
        settings.fan_settings()


@pytest.mark.parametrize("poll", ["0.2", "inf", "nan", "3601"])
def test_rejects_a_poll_interval_outside_its_limits(monkeypatch, poll):
    monkeypatch.setenv("XIAOMI_FAN_IP", "192.168.1.50")
    monkeypatch.setenv("XIAOMI_FAN_TOKEN", TOKEN)
    monkeypatch.setenv("XIAOMI_FAN_POLL_S", poll)

    with pytest.raises(ValueError):
        settings.fan_settings()


def test_error_for_a_bad_token_does_not_echo_it(monkeypatch):
    monkeypatch.setenv("XIAOMI_FAN_IP", "192.168.1.50")
    monkeypatch.setenv("XIAOMI_FAN_TOKEN", "secret-token")

    with pytest.raises(ValueError) as error:
        settings.fan_settings()

    assert "secret-token" not in str(error.value)
