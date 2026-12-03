"""Keep the room's latest bus state for the gateway web page."""

from collections import deque
from dataclasses import dataclass
import threading
import uuid

from common.ai import anomaly_key, score_key


NODE_TIMEOUT_MS = 10_000
# The fan modules report at least every FAN_REPORT_INTERVAL_S (30 s by default).
FAN_TIMEOUT_MS = 75_000
MAX_EVENTS = 100
MAX_REMEMBERED_REQUESTS = 50
SOURCE_LOCAL = "local"
SOURCE_REMOTE = "remote"
EDGE_ANOMALY_KEY = "tinyml_anomaly"
EDGE_SCORE_KEY = "tinyml_score"


@dataclass(frozen=True)
class Layout:
    prefix: str
    nodes: tuple[str, ...]
    fan: str
    ai: str = "ai-01"

    def topic(self, device_id: str, kind: str) -> str:
        return f"{self.prefix}/{device_id}/{kind}"

    @property
    def fan_request(self) -> str:
        return self.topic(self.fan, "rpc/request")

    @property
    def fan_response(self) -> str:
        return self.topic(self.fan, "rpc/response")

    def subscriptions(self) -> list[str]:
        return [
            self.topic("+", "telemetry"),
            self.topic("+", "state"),
            self.fan_request,
            self.fan_response,
            "sys/+/status",
        ]


def _number(payload: dict, key: str) -> float:
    value = payload.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{key} must be a number")
    return value


def _boolean(payload: dict, key: str) -> bool:
    value = payload.get(key)
    if not isinstance(value, bool):
        raise ValueError(f"{key} must be a boolean")
    return value


def _edge_verdict(payload: dict) -> dict | None:
    """The verdict of the model on the node itself, when its telemetry carries one."""
    if EDGE_ANOMALY_KEY not in payload:
        return None
    flag = payload[EDGE_ANOMALY_KEY]
    if isinstance(flag, bool) or flag not in (0, 1):
        raise ValueError(f"{EDGE_ANOMALY_KEY} must be 0 or 1")
    return {"anomaly": bool(flag), "score": _number(payload, EDGE_SCORE_KEY)}


def _age(now_ms: int, seen_ms: int | None) -> int | None:
    return None if seen_ms is None else max(0, now_ms - seen_ms)


def _is_fresh(age_ms: int | None, timeout_ms: int) -> bool:
    return age_ms is not None and age_ms <= timeout_ms


class RoomState:
    """Thread-safe: the bus thread writes, HTTP threads read snapshots."""

    def __init__(self, layout: Layout, max_events: int = MAX_EVENTS) -> None:
        self._layout = layout
        self._lock = threading.Lock()
        self._readings: dict[str, dict] = {}
        self._leds: dict[str, bool] = {}
        self._fan: dict | None = None
        self._verdicts: dict[str, dict] = {}
        self._modules: dict[str, str] = {}
        self._events: deque[dict] = deque(maxlen=max_events)

    def on_message(self, name: str, payload: object, now_ms: int, local_request: bool = False) -> None:
        if not isinstance(payload, dict):
            raise ValueError("payload must be a JSON object")
        parts = name.split("/")
        with self._lock:
            if len(parts) == 3 and parts[0] == "sys" and parts[2] == "status":
                self._on_module(parts[1], payload, now_ms)
            elif len(parts) >= 3 and parts[0] == self._layout.prefix:
                self._on_device(parts[1], "/".join(parts[2:]), payload, now_ms, local_request)

    def _on_device(self, device_id: str, kind: str, payload: dict, now_ms: int, local_request: bool) -> None:
        if device_id == self._layout.fan:
            self._on_fan(kind, payload, now_ms, local_request)
        elif device_id == self._layout.ai and kind == "telemetry":
            self._on_ai(payload, now_ms)
        elif device_id in self._layout.nodes and kind == "telemetry":
            previous = self._readings.get(device_id)
            edge = _edge_verdict(payload)
            if edge and edge["anomaly"] and not (previous and previous["edge"] and previous["edge"]["anomaly"]):
                self._log(now_ms, "edge_anomaly", device=device_id)
            self._readings = {**self._readings, device_id: {
                "temperature": _number(payload, "temperature"),
                "humidity": _number(payload, "humidity"),
                "edge": edge,
                "ts": now_ms,
            }}
        elif device_id in self._layout.nodes and kind == "state":
            self._leds = {**self._leds, device_id: _boolean(payload, "led_on")}

    def _on_fan(self, kind: str, payload: dict, now_ms: int, local_request: bool) -> None:
        if kind == "telemetry":
            fan_on = _boolean(payload, "fan_on")
            if self._fan is None or self._fan["fan_on"] != fan_on:
                self._log(now_ms, "fan", fan_on=fan_on)
            self._fan = {"fan_on": fan_on, "ts": now_ms}
        elif kind == "rpc/request":
            params = payload.get("params")
            self._log(
                now_ms, "command",
                source=SOURCE_LOCAL if local_request else SOURCE_REMOTE,
                on=params.get("on") if isinstance(params, dict) else None,
            )
        elif kind == "rpc/response":
            data = payload.get("data")
            if not isinstance(data, dict):
                raise ValueError("data must be a JSON object")
            self._log(now_ms, "result", success=data.get("success") is True, error=data.get("error"))

    def _on_ai(self, payload: dict, now_ms: int) -> None:
        for device_id in self._layout.nodes:
            if anomaly_key(device_id) not in payload:
                continue
            flag = payload[anomaly_key(device_id)]
            if flag not in (0, 1):
                raise ValueError(f"{anomaly_key(device_id)} must be 0 or 1")
            previous = self._verdicts.get(device_id)
            if flag and not (previous and previous["anomaly"]):
                self._log(now_ms, "anomaly", device=device_id)
            self._verdicts = {**self._verdicts, device_id: {
                "anomaly": bool(flag), "score": _number(payload, score_key(device_id)), "ts": now_ms,
            }}

    def _on_module(self, module: str, payload: dict, now_ms: int) -> None:
        status = payload.get("status")
        if not isinstance(status, str):
            raise ValueError("status must be a string")
        if self._modules.get(module) != status:
            self._log(now_ms, "module", module=module, status=status)
        self._modules = {**self._modules, module: status}

    def _log(self, now_ms: int, kind: str, **details) -> None:
        self._events.appendleft({"ts": now_ms, "kind": kind, **details})

    def snapshot(self, now_ms: int) -> dict:
        with self._lock:
            fan_age = _age(now_ms, self._fan["ts"] if self._fan else None)
            return {
                "now": now_ms,
                "nodes": [self._node(device_id, now_ms) for device_id in self._layout.nodes],
                "fan": {
                    "id": self._layout.fan,
                    "online": _is_fresh(fan_age, FAN_TIMEOUT_MS),
                    "fan_on": self._fan["fan_on"] if self._fan else None,
                    "age_ms": fan_age,
                },
                "modules": [
                    {"name": module, "status": status} for module, status in sorted(self._modules.items())
                ],
                "events": list(self._events),
            }

    def _node(self, device_id: str, now_ms: int) -> dict:
        reading = self._readings.get(device_id)
        age = _age(now_ms, reading["ts"] if reading else None)
        verdict = self._verdicts.get(device_id)
        if verdict and not _is_fresh(_age(now_ms, verdict["ts"]), NODE_TIMEOUT_MS):
            verdict = None
        edge = reading["edge"] if reading and _is_fresh(age, NODE_TIMEOUT_MS) else None
        return {
            "id": device_id,
            "online": _is_fresh(age, NODE_TIMEOUT_MS),
            "temperature": reading["temperature"] if reading else None,
            "humidity": reading["humidity"] if reading else None,
            "led_on": self._leds.get(device_id),
            "age_ms": age,
            "anomaly": verdict["anomaly"] if verdict else None,
            "score": verdict["score"] if verdict else None,
            "edge_anomaly": edge["anomaly"] if edge else None,
            "edge_score": edge["score"] if edge else None,
        }


class FanCommands:
    """Issue setFan requests and hand each adapter reply to the thread waiting for it."""

    def __init__(self, ttl_ms: int) -> None:
        self._ttl_ms = ttl_ms
        self._lock = threading.Lock()
        self._waiting: dict[str, dict] = {}
        self._issued: deque[str] = deque(maxlen=MAX_REMEMBERED_REQUESTS)

    def create(self, on: bool, now_ms: int) -> dict:
        request_id = uuid.uuid4().hex
        with self._lock:
            self._waiting[request_id] = {"done": threading.Event(), "data": None}
            self._issued.append(request_id)
        return {
            "request_id": request_id,
            "method": "setFan",
            "params": {"on": on},
            "expires_at": now_ms + self._ttl_ms,
        }

    def is_local(self, request_id: object) -> bool:
        with self._lock:
            return request_id in self._issued

    def resolve(self, response: object) -> None:
        if not isinstance(response, dict) or not isinstance(response.get("data"), dict):
            return
        with self._lock:
            entry = self._waiting.get(response.get("request_id"))
        if entry is not None:
            entry["data"] = response["data"]
            entry["done"].set()

    def wait(self, request_id: str, timeout_s: float) -> dict | None:
        with self._lock:
            entry = self._waiting.get(request_id)
        if entry is None:
            return None
        entry["done"].wait(timeout_s)
        with self._lock:
            self._waiting.pop(request_id, None)
        return entry["data"]
