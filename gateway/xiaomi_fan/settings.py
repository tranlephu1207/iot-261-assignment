"""Read the Xiaomi fan's address and token from the environment."""

from dataclasses import dataclass
import ipaddress
import os
import string

from common import config


TOKEN_LENGTH = 32
MIN_POLL_S = 1
MAX_POLL_S = 3600


@dataclass(frozen=True)
class FanSettings:
    ip: str | None
    token: str
    poll_s: float


def fan_settings() -> FanSettings:
    raw_ip = os.getenv("XIAOMI_FAN_IP", "").strip()
    try:
        ip = str(ipaddress.ip_address(raw_ip)) if raw_ip else None
    except ValueError:
        raise ValueError(f"XIAOMI_FAN_IP must be the fan's LAN IP address, got {raw_ip!r}") from None
    token = os.getenv("XIAOMI_FAN_TOKEN", "").strip().lower()
    if len(token) != TOKEN_LENGTH or any(char not in string.hexdigits for char in token):
        raise ValueError(f"XIAOMI_FAN_TOKEN must be {TOKEN_LENGTH} hex characters")
    poll_s = config.positive_seconds("XIAOMI_FAN_POLL_S", "5")
    if not MIN_POLL_S <= poll_s <= MAX_POLL_S:
        raise ValueError(f"XIAOMI_FAN_POLL_S must be between {MIN_POLL_S} and {MAX_POLL_S}")
    return FanSettings(ip, token, poll_s)
