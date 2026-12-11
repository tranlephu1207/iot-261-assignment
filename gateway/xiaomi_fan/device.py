"""Switch a Xiaomi MIoT fan over the LAN and read its power state back."""

from collections.abc import Callable
from typing import Any

from miio import Device


# On/off of the MIoT fan service, as exposed by dmaker.fan.1c (Mi Smart Standing Fan 2 Lite).
POWER_PROPERTY = {"did": "power", "siid": 2, "piid": 1}
MIOT_OK = 0
SEND_RETRIES = 0

Send = Callable[[str, list[dict]], Any]


class FanError(Exception):
    """The fan did not answer or refused the request."""


class FanUnreachable(FanError):
    """Nothing at the fan's address answered with the fan's token."""


class MiotFan:
    def __init__(self, send: Send) -> None:
        self._send = send

    def read_power(self) -> bool:
        answer = self._first_result("get_properties", [dict(POWER_PROPERTY)])
        if type(answer.get("value")) is not bool:
            raise FanError("Fan answered without a boolean power value")
        return answer["value"]

    def set_power(self, on: bool) -> None:
        self._first_result("set_properties", [{**POWER_PROPERTY, "value": on}])

    def _first_result(self, command: str, parameters: list[dict]) -> dict:
        response = self._send(command, parameters)
        if not isinstance(response, list) or not response or not isinstance(response[0], dict):
            raise FanError(f"Fan gave an unexpected answer to {command}")
        if response[0].get("code") != MIOT_OK:
            raise FanError(f"Fan refused {command} with code {response[0].get('code')}")
        return response[0]


class _Session:
    def __init__(self, connect: Callable[[], Device]) -> None:
        self._connect = connect
        self._device: Device | None = connect()

    def send(self, command: str, parameters: list[dict]) -> Any:
        if self._device is None:
            self._device = self._connect()
        try:
            return self._device.send(command, parameters, retry_count=SEND_RETRIES)
        # python-miio lets parser errors (construct, KeyError) escape when a stray
        # or truncated UDP packet arrives, so DeviceException alone is not enough.
        except Exception as error:
            # Without retries python-miio never repeats its handshake, so a session
            # whose fan restarted would stay unanswered for good.
            self._device = None
            raise FanUnreachable(f"{type(error).__name__}: {error}") from error


def open_fan(ip: str, token: str, timeout_s: int) -> MiotFan:
    session = _Session(lambda: Device(ip=ip, token=token, timeout=timeout_s))
    return MiotFan(session.send)
