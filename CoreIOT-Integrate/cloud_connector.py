"""Bridge the local MQTT bus to the CoreIOT Gateway MQTT API."""

import argparse
from getpass import getpass
import json
import logging
import math
import os
from pathlib import Path
import signal
import sqlite3
import threading
import time
import uuid

import paho.mqtt.client as mqtt


LOG = logging.getLogger("cloud-connector")
FLUSH_BATCH_ROWS = 50


def encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def decode(payload):
    def invalid_number(value):
        raise ValueError("Non-finite JSON number")

    value = json.loads(payload, parse_constant=invalid_number)
    # Also catch numeric overflow such as 1e999, including nested values.
    encode(value)
    return value


def merge_telemetry(payloads):
    merged = {}
    for payload in payloads:
        for device, samples in json.loads(payload).items():
            merged[device] = [*merged.get(device, []), *samples]
    return encode(merged)


def load_config(path):
    config = decode(path.read_text(encoding="utf-8"))
    devices = config["devices"]
    if not devices or len(set(devices.values())) != len(devices):
        raise ValueError("Device names must be nonempty and unique")
    for device_id, name in devices.items():
        if not device_id or any(char in device_id for char in "/+#"):
            raise ValueError("Invalid local device ID")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Invalid CoreIOT device name")
    prefix = config["topic_prefix"]
    if not isinstance(prefix, str) or not prefix or any(c in prefix for c in "/+#"):
        raise ValueError("topic_prefix must be one MQTT topic segment")
    for broker in (config["local"], config["cloud"]):
        if not broker["host"] or not 1 <= broker["port"] <= 65535:
            raise ValueError("Invalid broker host/port")
        if not isinstance(broker["tls"], bool):
            raise ValueError("tls must be a boolean")
    timeout = config["rpc_timeout_seconds"]
    if not isinstance(timeout, (int, float)) or not math.isfinite(timeout) or timeout <= 0:
        raise ValueError("rpc_timeout_seconds must be positive")
    if not isinstance(config["outbox_max_rows"], int) or config["outbox_max_rows"] <= 0:
        raise ValueError("outbox_max_rows must be positive")
    return config


class Outbox:
    """Persist telemetry until the cloud broker acknowledges its publication."""

    def __init__(self, path, max_rows):
        self.lock = threading.Lock()
        self.connection = sqlite3.connect(path, check_same_thread=False)
        self.max_rows = max_rows
        self.connection.execute(
            "CREATE TABLE IF NOT EXISTS outbox "
            "(id INTEGER PRIMARY KEY, topic TEXT NOT NULL, payload TEXT NOT NULL)"
        )
        self.connection.commit()

    def append(self, topic, payload):
        with self.lock, self.connection:
            count = self.connection.execute("SELECT count(*) FROM outbox").fetchone()[0]
            if count >= self.max_rows:
                raise ValueError("Outbox full; incoming telemetry rejected")
            self.connection.execute(
                "INSERT INTO outbox(topic, payload) VALUES (?, ?)", (topic, encode(payload))
            )

    def batch(self, limit):
        with self.lock:
            rows = self.connection.execute(
                "SELECT id, topic, payload FROM outbox ORDER BY id LIMIT ?", (limit,)
            ).fetchall()
        if not rows:
            return None
        topic = rows[0][1]
        same_topic = []
        for row in rows:
            if row[1] != topic:
                break
            same_topic.append(row)
        return [row[0] for row in same_topic], topic, [row[2] for row in same_topic]

    def remove(self, row_ids):
        with self.lock, self.connection:
            self.connection.executemany(
                "DELETE FROM outbox WHERE id = ?", [(row_id,) for row_id in row_ids]
            )

    def close(self):
        self.connection.close()


def make_client(client_id, settings):
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=client_id)
    client.reconnect_delay_set(min_delay=1, max_delay=30)
    client.max_queued_messages_set(100)
    if settings["tls"]:
        client.tls_set()
    return client


class Connector:
    def __init__(self, config, token, outbox):
        self.config = config
        self.outbox = outbox
        self.cloud_ready = threading.Event()
        self.local_ready = threading.Event()
        self.pending_lock = threading.Lock()
        self.pending = {}
        self.telemetry_in_flight = None
        self.reverse_devices = {name: key for key, name in config["devices"].items()}
        suffix = uuid.uuid4().hex[:10]
        self.local = make_client("coreiot-local-" + suffix, config["local"])
        self.cloud = make_client("coreiot-cloud-" + suffix, config["cloud"])
        self.cloud.username_pw_set(token)
        local_user = os.getenv(config["local"]["username_env"])
        if local_user:
            self.local.username_pw_set(local_user, os.getenv(config["local"]["password_env"]))
        self.local.on_connect = self.on_local_connect
        self.local.on_disconnect = self.on_local_disconnect
        self.local.on_message = self.on_local_message
        self.cloud.on_connect = self.on_cloud_connect
        self.cloud.on_disconnect = self.on_cloud_disconnect
        self.cloud.on_message = self.on_cloud_message

    def topic(self, device_id, kind):
        return f'{self.config["topic_prefix"]}/{device_id}/{kind}'

    def on_local_connect(self, client, userdata, flags, reason, properties):
        if reason.is_failure:
            LOG.error("Local broker rejected connection (%s)", reason)
            return
        subscriptions = [
            (self.topic(device_id, kind), 1)
            for device_id in self.config["devices"]
            for kind in ("telemetry", "rpc/response")
        ]
        result, _ = client.subscribe(subscriptions)
        if result != mqtt.MQTT_ERR_SUCCESS:
            LOG.error("Could not subscribe to local MQTT topics (%s)", mqtt.error_string(result))
            return
        self.local_ready.set()
        LOG.info("Local broker connected")

    def on_local_disconnect(self, client, userdata, flags, reason, properties):
        self.local_ready.clear()
        LOG.warning("Local broker disconnected (%s)", reason)

    def on_cloud_connect(self, client, userdata, flags, reason, properties):
        if reason.is_failure:
            LOG.error("CoreIOT rejected connection (%s); check gateway token", reason)
            return
        result, _ = client.subscribe("v1/gateway/rpc", qos=1)
        if result != mqtt.MQTT_ERR_SUCCESS:
            LOG.error("Could not subscribe to CoreIOT RPC (%s)", mqtt.error_string(result))
            return
        for name in self.config["devices"].values():
            info = client.publish("v1/gateway/connect", encode({"device": name}), qos=1)
            if info.rc != mqtt.MQTT_ERR_SUCCESS:
                LOG.error("Could not queue CoreIOT registration for %s", name)
                return
        self.cloud_ready.set()
        LOG.info("CoreIOT connected; queued registration for %d devices", len(self.reverse_devices))

    def on_cloud_disconnect(self, client, userdata, flags, reason, properties):
        self.cloud_ready.clear()
        # Do not replay a command across cloud sessions. Device state telemetry
        # will still report a command's result if an adapter was already acting.
        with self.pending_lock:
            self.pending.clear()
        LOG.warning("CoreIOT disconnected (%s); telemetry stays in SQLite outbox", reason)

    def on_local_message(self, client, userdata, message):
        try:
            payload = decode(message.payload)
            parts = message.topic.split("/")
            device_id = parts[1]
            name = self.config["devices"][device_id]
            if not isinstance(payload, dict) or not payload:
                raise ValueError("Expected a nonempty JSON object")
            if message.topic == self.topic(device_id, "telemetry"):
                if message.retain:
                    raise ValueError("Retained telemetry has no reliable capture time; use retain=false")
                # Contract: flat measurements. Timestamp here is gateway receipt time.
                if any(not isinstance(v, (str, int, float, bool)) for v in payload.values()):
                    raise ValueError("Telemetry values must be scalar")
                sample = {"ts": int(time.time() * 1000), "values": payload}
                self.outbox.append("v1/gateway/telemetry", {name: [sample]})
            elif message.topic == self.topic(device_id, "rpc/response"):
                if message.retain:
                    raise ValueError("Retained RPC response rejected")
                request_id = payload["request_id"]
                result = payload["data"]
                if not isinstance(request_id, str) or not isinstance(result, dict):
                    raise ValueError("Invalid RPC response schema")
                with self.pending_lock:
                    request = self.pending.get(request_id)
                    if request is None or request["device"] != name:
                        LOG.warning("Ignored unknown or mismatched RPC reply")
                        return
                    self.pending.pop(request_id)
                if request["deadline"] <= time.monotonic():
                    result = {"success": False, "error": "adapter_timeout"}
                self.reply(request, result)
        except (ValueError, KeyError, IndexError, TypeError, UnicodeError):
            LOG.warning("Rejected local message on %s; check schema/outbox capacity", message.topic)

    def on_cloud_message(self, client, userdata, message):
        if message.retain:
            return
        try:
            payload = decode(message.payload)
            # RPC responses share this topic; they have top-level id, no data.id.
            if not isinstance(payload, dict) or not isinstance(payload.get("data"), dict):
                return
            data = payload["data"]
            if "id" not in data:
                return
            name = payload["device"]
            request = {"device": name, "id": data["id"]}
            if self.reverse_devices.get(name) != "fan-01" or data.get("method") != "setFan":
                self.reply(request, {"success": False, "error": "unsupported_device_or_method"})
                return
            params = data.get("params")
            if not isinstance(params, dict) or type(params.get("on")) is not bool:
                self.reply(request, {"success": False, "error": "params_require_boolean_on"})
                return
            if not self.local_ready.is_set():
                self.reply(request, {"success": False, "error": "local_broker_unavailable"})
                return
            with self.pending_lock:
                # QoS 1 can redeliver a command while its adapter is processing it.
                if any(r["device"] == name and r["id"] == data["id"] for r in self.pending.values()):
                    return
                if len(self.pending) >= 100:
                    self.reply(request, {"success": False, "error": "busy"})
                    return
                request_id = uuid.uuid4().hex
                request["deadline"] = time.monotonic() + self.config["rpc_timeout_seconds"]
                self.pending[request_id] = request
            command = {
                "request_id": request_id, "method": "setFan", "params": params,
                "expires_at": int((time.time() + self.config["rpc_timeout_seconds"]) * 1000),
            }
            info = self.local.publish(
                self.topic(self.reverse_devices[name], "rpc/request"), encode(command), qos=1, retain=False
            )
            if info.rc != mqtt.MQTT_ERR_SUCCESS:
                with self.pending_lock:
                    self.pending.pop(request_id, None)
                self.reply(request, {"success": False, "error": "local_publish_failed"})
            else:
                LOG.info("Forwarded setFan to %s; waiting for adapter confirmation", name)
        except (ValueError, KeyError, TypeError, UnicodeError):
            LOG.warning("Rejected malformed CoreIOT RPC")

    def reply(self, request, result):
        if self.cloud_ready.is_set():
            info = self.cloud.publish("v1/gateway/rpc", encode({
                "device": request["device"], "id": request["id"], "data": result,
            }), qos=1)
            if info.rc != mqtt.MQTT_ERR_SUCCESS:
                LOG.warning("RPC reply could not be queued")

    def expire_requests(self):
        with self.pending_lock:
            expired = [key for key, value in self.pending.items() if value["deadline"] <= time.monotonic()]
            requests = [self.pending.pop(key) for key in expired]
        for request in requests:
            self.reply(request, {"success": False, "error": "adapter_timeout"})

    def flush_one(self):
        if self.telemetry_in_flight is None:
            if not self.cloud_ready.is_set():
                return
            batch = self.outbox.batch(FLUSH_BATCH_ROWS)
            if batch is None:
                return
            row_ids, topic, payloads = batch
            info = self.cloud.publish(topic, merge_telemetry(payloads), qos=1)
            # Paho retains QoS 1 publications when a connection drops.
            if info.rc not in (mqtt.MQTT_ERR_SUCCESS, mqtt.MQTT_ERR_NO_CONN):
                return
            if info.rc == mqtt.MQTT_ERR_NO_CONN:
                # Paho queued the QoS 1 message but leaves this immediate send
                # error on the receipt, which would make is_published() raise.
                info.rc = mqtt.MQTT_ERR_SUCCESS
            self.telemetry_in_flight = (row_ids, info)
        row_ids, info = self.telemetry_in_flight
        # Let Paho retry the same publish without building a queue of duplicates.
        if info.is_published():
            self.outbox.remove(row_ids)
            self.telemetry_in_flight = None
            LOG.info("Telemetry acknowledged by cloud broker (%d samples)", len(row_ids))

    def run(self, stop):
        clients = ((self.local, self.config["local"]), (self.cloud, self.config["cloud"]))
        try:
            for client, settings in clients:
                client.connect_async(settings["host"], settings["port"], keepalive=30)
                client.loop_start()
            while not stop.wait(0.1):
                self.expire_requests()
                try:
                    self.flush_one()
                except (RuntimeError, ValueError, OSError):
                    LOG.warning("Cloud send interrupted; sample remains in outbox")
        finally:
            for client, settings in clients:
                client.disconnect()
                client.loop_stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path(__file__).with_name("config.json"))
    parser.add_argument("--check-config", action="store_true")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        config = load_config(args.config)
    except (OSError, ValueError, KeyError, TypeError):
        parser.exit(1, "Invalid config; copy config.example.json to config.json and check its fields.\n")
    if args.check_config:
        print("Config OK; network and credentials have not been checked.")
        return
    token = os.getenv(config["cloud"]["token_env"]) or getpass("CoreIOT GATEWAY access token: ")
    if not token.strip():
        parser.error("Gateway access token is required")
    stop = threading.Event()
    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, lambda *_: stop.set())
    outbox = Outbox(args.config.resolve().parent / config["outbox_path"], config["outbox_max_rows"])
    try:
        Connector(config, token.strip(), outbox).run(stop)
    finally:
        outbox.close()


if __name__ == "__main__":
    main()
