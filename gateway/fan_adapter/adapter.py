"""Serve setFan RPCs by driving a node LED and confirming from its reported state."""

from collections import OrderedDict
from dataclasses import dataclass
import logging


LOG = logging.getLogger("fan-adapter")
MAX_PENDING = 100
MAX_REMEMBERED_REPLIES = 100


@dataclass(frozen=True)
class Topics:
    request: str
    response: str
    telemetry: str
    actuator_state: str
    actuator_command: str


@dataclass(frozen=True)
class Pending:
    desired: bool
    deadline_ms: int


class FanAdapter:
    def __init__(self, publish, topics: Topics, confirm_timeout_ms: int, report_interval_ms: int):
        self._publish = publish
        self._topics = topics
        self._confirm_timeout_ms = confirm_timeout_ms
        self._report_interval_ms = report_interval_ms
        self._pending: dict[str, Pending] = {}
        self._replies: OrderedDict[str, dict] = OrderedDict()
        self._fan_on: bool | None = None
        self._last_state_ms = 0
        self._last_report_ms = 0

    def on_request(self, payload, now_ms: int) -> None:
        if not isinstance(payload, dict) or not isinstance(payload.get("request_id"), str):
            raise ValueError("RPC request needs a string request_id")
        request_id = payload["request_id"]
        expires_at = payload.get("expires_at")
        if type(expires_at) not in (int, float):
            raise ValueError("RPC request needs a numeric expires_at")
        if expires_at <= now_ms:
            LOG.warning("Dropped expired request %s", request_id)
            return
        if request_id in self._replies:
            self._send_reply(request_id, self._replies[request_id])
            return
        if request_id in self._pending:
            return
        if payload.get("method") != "setFan":
            self._reply(request_id, {"success": False, "error": "unsupported_method"})
            return
        params = payload.get("params")
        if not isinstance(params, dict) or type(params.get("on")) is not bool:
            self._reply(request_id, {"success": False, "error": "params_require_boolean_on"})
            return
        if len(self._pending) >= MAX_PENDING:
            self._reply(request_id, {"success": False, "error": "busy"})
            return
        desired = params["on"]
        for other_id in [key for key, value in self._pending.items() if value.desired != desired]:
            del self._pending[other_id]
            self._reply(other_id, {"success": False, "error": "superseded"})
        deadline = min(int(expires_at), now_ms + self._confirm_timeout_ms)
        self._pending[request_id] = Pending(desired, deadline)
        self._command(desired)

    def on_actuator_state(self, payload, now_ms: int) -> None:
        if not isinstance(payload, dict) or type(payload.get("led_on")) is not bool:
            raise ValueError("Actuator state needs a boolean led_on")
        led_on = payload["led_on"]
        self._last_state_ms = now_ms
        if led_on != self._fan_on:
            self._fan_on = led_on
            self._report(now_ms)
        confirmed = [key for key, value in self._pending.items() if value.desired == led_on]
        for request_id in confirmed:
            del self._pending[request_id]
            self._reply(request_id, {"success": True, "fan_on": led_on})
        if self._pending:
            self._command(not led_on)

    def tick(self, now_ms: int) -> None:
        expired = [key for key, value in self._pending.items() if value.deadline_ms <= now_ms]
        for request_id in expired:
            del self._pending[request_id]
            self._reply(request_id, {"success": False, "error": "fan_unreachable"})
        is_state_fresh = now_ms - self._last_state_ms <= self._report_interval_ms
        is_report_due = now_ms - self._last_report_ms >= self._report_interval_ms
        if self._fan_on is not None and is_state_fresh and is_report_due:
            self._report(now_ms)

    def _command(self, on: bool) -> None:
        self._publish(self._topics.actuator_command, {"command": "LED_ON" if on else "LED_OFF"})

    def _report(self, now_ms: int) -> None:
        self._last_report_ms = now_ms
        self._publish(self._topics.telemetry, {"fan_on": self._fan_on})

    def _reply(self, request_id: str, data: dict) -> None:
        self._replies[request_id] = data
        while len(self._replies) > MAX_REMEMBERED_REPLIES:
            self._replies.popitem(last=False)
        self._send_reply(request_id, data)
        LOG.info("RPC %s -> %s", request_id, data)

    def _send_reply(self, request_id: str, data: dict) -> None:
        self._publish(self._topics.response, {"request_id": request_id, "data": data})
