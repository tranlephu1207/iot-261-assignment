"""Simulate the environmental node and fan adapter on the local MQTT bus."""

import argparse
import logging
import math
import os
from pathlib import Path
import signal
import threading
import time

from cloud_connector import decode, encode, load_config, make_client


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path(__file__).with_name("config.json"))
    parser.add_argument("--temperature", type=float, default=28)
    parser.add_argument("--humidity", type=float, default=65)
    parser.add_argument("--pm25", type=float, default=42, help="PM2.5 in µg/m³")
    parser.add_argument("--interval", type=float, default=5)
    args = parser.parse_args()
    if not math.isfinite(args.temperature) or not 0 <= args.humidity <= 100:
        parser.error("Temperature must be finite; humidity must be between 0 and 100")
    if not math.isfinite(args.interval) or args.interval <= 0:
        parser.error("Interval must be positive")
    if not math.isfinite(args.pm25) or args.pm25 < 0:
        parser.error("PM2.5 must be finite and nonnegative")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    config = load_config(args.config)
    if not {"env-01", "fan-01"}.issubset(config["devices"]):
        parser.error("Demo requires env-01 and fan-01 in config.devices")
    prefix = config["topic_prefix"]
    stop = threading.Event()
    connected = threading.Event()
    state = {"fan_on": False, "simulated": True}
    client = make_client("coreiot-local-demo", config["local"])
    username = os.getenv(config["local"]["username_env"])
    if username:
        client.username_pw_set(username, os.getenv(config["local"]["password_env"]))

    def publish_state():
        client.publish(f"{prefix}/fan-01/telemetry", encode(state), qos=1, retain=False)

    def on_connect(client, userdata, flags, reason, properties):
        if reason.is_failure:
            logging.error("Local connection rejected (%s)", reason)
            return
        client.subscribe(f"{prefix}/fan-01/rpc/request", qos=1)
        connected.set()
        logging.info("SIMULATION connected; no physical fan is controlled")

    def on_disconnect(client, userdata, flags, reason, properties):
        connected.clear()

    def on_message(client, userdata, message):
        try:
            request = decode(message.payload)
            if message.retain or request["expires_at"] <= time.time() * 1000:
                return
            if request["method"] != "setFan" or type(request["params"]["on"]) is not bool:
                return
            state["fan_on"] = request["params"]["on"]
            result = {"success": True, "fan_on": state["fan_on"], "simulated": True}
            client.publish(f"{prefix}/fan-01/rpc/response", encode({
                "request_id": request["request_id"], "data": result,
            }), qos=1, retain=False)
            publish_state()
            logging.info("SIMULATION fan_on=%s", state["fan_on"])
        except (ValueError, KeyError, TypeError, UnicodeError):
            logging.warning("Rejected malformed demo command")

    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_message = on_message
    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, lambda *_: stop.set())
    client.connect_async(config["local"]["host"], config["local"]["port"], keepalive=30)
    client.loop_start()
    try:
        while not stop.is_set():
            if connected.wait(0.2):
                values = {
                    "temperature": args.temperature, "humidity": args.humidity,
                    "pm25": args.pm25, "simulated": True,
                }
                client.publish(f"{prefix}/env-01/telemetry", encode(values), qos=1, retain=False)
                publish_state()
                logging.info("SIMULATION temperature=%s humidity=%s pm25=%s",
                             args.temperature, args.humidity, args.pm25)
                stop.wait(args.interval)
    finally:
        client.disconnect()
        client.loop_stop()


if __name__ == "__main__":
    main()
