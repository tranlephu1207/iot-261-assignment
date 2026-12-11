"""Shared access to the local MQTT bus."""

import json
import logging
import time
import uuid

import paho.mqtt.client as mqtt

from common.config import BusSettings


LOG = logging.getLogger("bus")
QOS = 1


def encode(value) -> str:
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def decode(payload):
    def reject(_constant):
        raise ValueError("Non-finite JSON number")

    value = json.loads(payload, parse_constant=reject)
    encode(value)
    return value


def topic(prefix: str, device_id: str, kind: str) -> str:
    return f"{prefix}/{device_id}/{kind}"


def now_ms() -> int:
    return int(time.time() * 1000)


def status_topic(module: str) -> str:
    return f"sys/{module}/status"


def connect(module: str, settings: BusSettings, subscriptions: list[str], on_message) -> mqtt.Client:
    """Start a background client that calls on_message(topic, payload, retained)."""
    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2, client_id=f"gw-{module}-{uuid.uuid4().hex[:8]}"
    )
    client.reconnect_delay_set(min_delay=1, max_delay=30)
    if settings.username:
        client.username_pw_set(settings.username, settings.password)
    client.will_set(status_topic(module), encode({"status": "offline"}), qos=QOS, retain=True)

    def handle_connect(client, _userdata, _flags, reason, _properties):
        if reason.is_failure:
            LOG.error("Broker rejected %s (%s); check LOCAL_MQTT_USERNAME/PASSWORD", module, reason)
            return
        if subscriptions:
            client.subscribe([(name, QOS) for name in subscriptions])
        client.publish(
            status_topic(module), encode({"ts": now_ms(), "status": "online"}), qos=QOS, retain=True
        )
        LOG.info("%s connected to broker %s:%d", module, settings.host, settings.port)

    def handle_disconnect(_client, _userdata, _flags, reason, _properties):
        if reason.is_failure:
            LOG.warning("%s lost the broker (%s); retrying", module, reason)

    def handle_message(_client, _userdata, message):
        on_message(message.topic, message.payload, message.retain)

    client.on_connect = handle_connect
    client.on_disconnect = handle_disconnect
    client.on_message = handle_message
    client.connect_async(settings.host, settings.port, keepalive=30)
    client.loop_start()
    return client


def publish(client: mqtt.Client, name: str, payload: dict) -> None:
    result = client.publish(name, encode(payload), qos=QOS, retain=False)
    if result.rc not in (mqtt.MQTT_ERR_SUCCESS, mqtt.MQTT_ERR_NO_CONN):
        LOG.warning("Could not queue %s (%s)", name, mqtt.error_string(result.rc))


def close(client: mqtt.Client, module: str) -> None:
    info = client.publish(
        status_topic(module), encode({"ts": now_ms(), "status": "offline"}), qos=QOS, retain=True
    )
    try:
        info.wait_for_publish(timeout=2)
    except (RuntimeError, ValueError):
        LOG.debug("Offline status for %s was not delivered", module)
    client.disconnect()
    client.loop_stop()
