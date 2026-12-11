"""Translate between the Master's serial text protocol and bus payloads."""

from dataclasses import dataclass
import re


TELEMETRY_PATTERN = re.compile(
    r"TELEMETRY node: (\d+), Single LED: ([01]), Neo LED: ([01]), "
    r"rgb: \((\d+),(\d+),(\d+)\), "
    r"temperature: (-?\d+(?:\.\d+)?)[^,]*, humidity: (-?\d+(?:\.\d+)?)"
)

SIMPLE_COMMANDS = frozenset({"PING", "LED_ON", "LED_OFF", "NEO_ON", "NEO_OFF"})

# The Master firmware only routes NODE1 and NODE2; any other target falls
# through to device ID 0 and is broadcast to every peer.
MASTER_NODES = frozenset({1, 2})

MAX_LINE_BYTES = 1024


@dataclass(frozen=True)
class Reading:
    node: int
    led_on: bool
    neo_on: bool
    rgb: tuple[int, int, int]
    temperature: float
    humidity: float

    @property
    def has_measurement(self) -> bool:
        # Node firmware reports a failed sensor read as exactly 0.0 / 0.0.
        return not (self.temperature == 0.0 and self.humidity == 0.0)

    def telemetry(self) -> dict:
        return {"temperature": self.temperature, "humidity": self.humidity}

    def state(self) -> dict:
        return {"led_on": self.led_on, "neo_on": self.neo_on, "rgb": list(self.rgb)}


def parse_telemetry(line: str) -> Reading | None:
    match = TELEMETRY_PATTERN.search(line)
    if match is None:
        return None
    node, led, neo, red, green, blue, temperature, humidity = match.groups()
    return Reading(
        node=int(node),
        led_on=led == "1",
        neo_on=neo == "1",
        rgb=(int(red), int(green), int(blue)),
        temperature=float(temperature),
        humidity=float(humidity),
    )


def build_command(node: int, payload) -> str:
    """Turn a bus command such as {"command": "LED_ON"} into a Master line."""
    if node not in MASTER_NODES:
        raise ValueError(f"Master cannot address node {node}")
    if not isinstance(payload, dict) or not isinstance(payload.get("command"), str):
        raise ValueError('Command payload must look like {"command": "LED_ON"}')
    command = payload["command"].strip().upper()
    if command in SIMPLE_COMMANDS:
        return f"NODE{node} {command}"
    if command != "RGB":
        raise ValueError(f"Unsupported command {command!r}")
    rgb = payload.get("rgb")
    if (
        not isinstance(rgb, list)
        or len(rgb) != 3
        or any(type(part) is not int or not 0 <= part <= 255 for part in rgb)
    ):
        raise ValueError("RGB needs rgb: [r, g, b] with integers 0-255")
    return f"NODE{node} RGB {rgb[0]} {rgb[1]} {rgb[2]}"


class LineBuffer:
    """Reassemble serial chunks into text lines."""

    def __init__(self) -> None:
        self._pending = b""

    def feed(self, chunk: bytes) -> list[str]:
        *complete, self._pending = (self._pending + chunk).split(b"\n")
        if len(self._pending) > MAX_LINE_BYTES:
            self._pending = b""
        lines = (raw.decode("utf-8", errors="replace").strip() for raw in complete)
        return [line for line in lines if line]
