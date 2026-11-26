"""Read gateway settings from the environment and gateway/.env."""

from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv


FORBIDDEN_TOPIC_CHARS = "/+#"


@dataclass(frozen=True)
class BusSettings:
    host: str
    port: int
    username: str | None
    password: str | None
    prefix: str


def load_env() -> None:
    load_dotenv(Path(__file__).resolve().parent.parent / ".env")


def topic_segment(value: str, label: str) -> str:
    value = value.strip()
    if not value or any(char in value for char in FORBIDDEN_TOPIC_CHARS):
        raise ValueError(f"{label} must be one MQTT topic segment, got {value!r}")
    return value


def bus_settings() -> BusSettings:
    port = int(os.getenv("LOCAL_MQTT_PORT", "1883"))
    if not 1 <= port <= 65535:
        raise ValueError("LOCAL_MQTT_PORT must be between 1 and 65535")
    return BusSettings(
        host=os.getenv("LOCAL_MQTT_HOST", "127.0.0.1").strip() or "127.0.0.1",
        port=port,
        username=os.getenv("LOCAL_MQTT_USERNAME") or None,
        password=os.getenv("LOCAL_MQTT_PASSWORD") or None,
        prefix=topic_segment(os.getenv("TOPIC_PREFIX", "iot"), "TOPIC_PREFIX"),
    )


def parse_node_map(raw: str) -> dict[int, str]:
    """Parse "1:env-01,2:env-02" into {1: "env-01", 2: "env-02"}."""
    nodes: dict[int, str] = {}
    for entry in raw.split(","):
        if not entry.strip():
            continue
        node, separator, device_id = entry.partition(":")
        if not separator:
            raise ValueError(f"NODE_MAP entry {entry!r} must look like 1:env-01")
        nodes[int(node)] = topic_segment(device_id, "NODE_MAP device ID")
    if not nodes or len(set(nodes.values())) != len(nodes):
        raise ValueError("NODE_MAP must list unique device IDs")
    return nodes


def positive_seconds(name: str, default: str) -> float:
    value = float(os.getenv(name, default))
    if not value > 0:
        raise ValueError(f"{name} must be positive")
    return value
