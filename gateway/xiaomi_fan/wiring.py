"""Let FanAdapter drive the Xiaomi fan in place of a node LED."""

from collections.abc import Callable

from common import bus
from fan_adapter.adapter import Topics


# FanAdapter addresses its actuator by topic. These two never reach the broker:
# commands go to the fan link and states come back from it inside this process.
TOPIC_COMMAND = "local/xiaomi-fan/cmd"
TOPIC_STATE = "local/xiaomi-fan/state"
COMMAND_ON = "LED_ON"


def build_topics(prefix: str, fan: str) -> Topics:
    return Topics(
        request=bus.topic(prefix, fan, "rpc/request"),
        response=bus.topic(prefix, fan, "rpc/response"),
        telemetry=bus.topic(prefix, fan, "telemetry"),
        actuator_state=TOPIC_STATE,
        actuator_command=TOPIC_COMMAND,
    )


def route(
    name: str,
    payload: dict,
    request_power: Callable[[bool], None],
    publish: Callable[[str, dict], None],
) -> None:
    if name == TOPIC_COMMAND:
        request_power(payload["command"] == COMMAND_ON)
        return
    publish(name, payload)
