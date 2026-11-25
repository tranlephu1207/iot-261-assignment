"""Simulate a CoreIOT Gateway, environmental sensor and fan in one process."""

import argparse
from getpass import getpass
import json
import math
import os
import threading
import time
from uuid import uuid4

import paho.mqtt.client as mqtt


ENV_DEVICE = "Room-Environment"
FAN_DEVICE = "Room-Fan"
RPC_TOPIC = "v1/gateway/rpc"


def parse_measurements(value):
    fields = value.replace(",", ".").split()
    if len(fields) == 1:
        fields += ["65", "25"]
    if len(fields) != 3:
        raise ValueError("Nhập nhiệt độ hoặc ba số cách nhau bằng dấu cách.")
    try:
        temperature, humidity, pm25 = map(float, fields)
    except ValueError as error:
        raise ValueError("Số đo phải là số.") from error
    if not all(map(math.isfinite, (temperature, humidity, pm25))):
        raise ValueError("Số đo phải là số hữu hạn.")
    if not 0 <= humidity <= 100 or pm25 < 0:
        raise ValueError("Độ ẩm phải từ 0 đến 100 %, PM2.5 phải từ 0 µg/m³ trở lên.")
    return {"temperature": temperature, "humidity": humidity, "pm25": pm25}


class GatewayDemo:
    def __init__(self, token, tls, report=None):
        self.report = report
        self.status = "connecting"
        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2, client_id=f"coreiot-demo-{uuid4().hex[:12]}"
        )
        self.client.username_pw_set(token)
        if tls:
            self.client.tls_set()
        self.client.on_connect = self.on_connect
        self.client.on_disconnect = self.on_disconnect
        self.client.on_connect_fail = self.on_connect_fail
        self.client.on_message = self.on_rpc
        self.client.reconnect_delay_set(min_delay=1, max_delay=15)
        self.connection_result = threading.Event()
        self.connected = threading.Event()
        self.fan_on = False

    def event(self, direction, label, payload=None):
        if self.report:
            self.report(direction, label, payload)

    def publish(self, topic, payload):
        result = self.client.publish(topic, json.dumps(payload, allow_nan=False), qos=1)
        if result.rc != mqtt.MQTT_ERR_SUCCESS:
            self.event("error", f"{topic}: {mqtt.error_string(result.rc)}", payload)
            print(f"Không gửi được {topic}: {mqtt.error_string(result.rc)}", flush=True)
            return False
        self.event("tx", topic, payload)
        return True

    def send_telemetry(self, device, values):
        sample = {"ts": time.time_ns() // 1_000_000, "values": {**values, "simulated": True}}
        return self.publish("v1/gateway/telemetry", {device: [sample]})

    def on_connect(self, client, _userdata, _flags, reason, _properties):
        if reason.is_failure:
            self.status = "error"
            self.event("error", f"CoreIOT từ chối kết nối: {reason}")
            print(f"CoreIOT từ chối kết nối: {reason}. Kiểm tra token Gateway.", flush=True)
        else:
            result, _ = client.subscribe(RPC_TOPIC, qos=1)
            if result == mqtt.MQTT_ERR_SUCCESS and all(
                self.publish("v1/gateway/connect", {"device": name})
                for name in (ENV_DEVICE, FAN_DEVICE)
            ):
                self.send_telemetry(FAN_DEVICE, {"fan_on": self.fan_on})
                self.connected.set()
                self.status = "connected"
                self.event("system", "Đã kết nối MQTT và gửi đăng ký hai thiết bị con.")
                print(f"Đã kết nối CoreIOT. Thiết bị giả lập: {ENV_DEVICE}, {FAN_DEVICE}.", flush=True)
        self.connection_result.set()

    def on_disconnect(self, _client, _userdata, _flags, reason, _properties):
        self.connected.clear()
        self.status = "connecting" if reason.is_failure else "offline"
        if reason.is_failure:
            self.event("error", f"Mất kết nối MQTT: {reason}. Đang thử lại.")
            print(f"Mất kết nối CoreIOT: {reason}. Đang thử kết nối lại.", flush=True)

    def on_connect_fail(self, _client, _userdata):
        self.event("error", "Chưa mở được kết nối MQTT. Kiểm tra mạng, máy chủ và cổng.")

    def on_rpc(self, _client, _userdata, message):
        try:
            request = json.loads(message.payload)
            device = request["device"]
            data = request["data"]
            request_id = data["id"]
            method = data["method"]
        except (ValueError, KeyError, TypeError):
            # Requests and replies use the same topic. Ignore replies and malformed messages.
            return
        if message.retain or device != FAN_DEVICE:
            return
        self.event("rx", RPC_TOPIC, request)
        params = data.get("params")
        if method != "setFan" or not isinstance(params, dict) or type(params.get("on")) is not bool:
            result = {"success": False, "error": "expected_setFan_with_boolean_on"}
        else:
            self.fan_on = params["on"]
            result = {"success": True, "fan_on": self.fan_on, "simulated": True}
        self.publish(RPC_TOPIC, {"device": FAN_DEVICE, "id": request_id, "data": result})
        if result["success"]:
            self.send_telemetry(FAN_DEVICE, {"fan_on": self.fan_on})
            print(f"RPC setFan id={request_id}: quạt giả lập {'BẬT' if self.fan_on else 'TẮT'}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="app.coreiot.io")
    parser.add_argument("--port", type=int)
    parser.add_argument("--tls", action="store_true", help="Use the CoreIOT MQTT TLS endpoint")
    args = parser.parse_args()
    token = (os.getenv("COREIOT_GATEWAY_TOKEN") or getpass("Access token của Gateway: ")).strip()
    if not token:
        parser.error("Cần access token của Gateway.")
    gateway = GatewayDemo(token, args.tls)
    gateway.client.connect_async(args.host, args.port or (8883 if args.tls else 1883), keepalive=30)
    gateway.client.loop_start()
    try:
        if not gateway.connection_result.wait(15) or not gateway.connected.is_set():
            parser.exit(1, "Chưa kết nối được CoreIOT. Kiểm tra endpoint, cổng và token Gateway.\n")
        while True:
            value = input("Nhiệt độ °C, độ ẩm %, PM2.5 µg/m³ (ví dụ 32 65 42; q để thoát): ").strip()
            if value.lower() == "q":
                break
            try:
                measurements = parse_measurements(value)
            except ValueError as error:
                print(error)
                continue
            if gateway.connected.is_set():
                if gateway.send_telemetry(ENV_DEVICE, measurements):
                    print(f"Đã xếp mẫu để gửi: {json.dumps(measurements)}. Chờ RPC từ CoreIOT.")
            else:
                print("Gateway đang mất kết nối. Thử gửi lại khi đã kết nối.")
    except (EOFError, KeyboardInterrupt):
        print()
    finally:
        gateway.client.disconnect()
        gateway.client.loop_stop()


if __name__ == "__main__":
    main()
