# Gateway

Runs on the Mac mini. Connects the ESP-NOW nodes (through the Master YoloUNO on USB) to the local MQTT bus that `CoreIOT-Integrate/cloud_connector.py` forwards to CoreIOT.

```
Node_1/Node_2 ─ESP-NOW─> Master ─USB─> serial_bridge ─┐
                                                      ├─ Mosquitto ─> cloud_connector ─> CoreIOT
                              fan_adapter ────────────┘
```

Each module is its own process and only talks to the others through the broker.

| Module | Does |
| --- | --- |
| `serial_bridge` | Parses the Master's `TELEMETRY` lines into bus messages; turns bus commands into Master lines. Reopens the port if the USB cable drops. |
| `fan_adapter` | Serves `setFan` RPCs. The "fan" is the single LED of one node. Replies success only after that node reports the new LED state. |
| `xiaomi_fan` | Serves the same `setFan` RPCs with a real Xiaomi Wi-Fi fan on the LAN. Run it instead of `fan_adapter`, never both. |
| `tools/fake_master.py` | Stands in for the Master on a pseudo serial port, for work without the board. |

## Setup

Python 3.10 or newer.

```sh
cd gateway
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
cp .env.example .env
```

Edit `.env`: set a broker password and `SERIAL_PORT` (find it with `ls /dev/cu.*` after plugging in the Master).

### Broker

```sh
docker compose run --rm mosquitto mosquitto_passwd -c -b /mosquitto/config/passwd gateway YOUR_PASSWORD
docker compose up -d
```

Use the same username and password as `LOCAL_MQTT_USERNAME` / `LOCAL_MQTT_PASSWORD` in `.env`. The broker listens on port 1883 on every interface of the Mac mini, so keep it on the home or lab LAN.

## Run

One terminal each:

```sh
.venv/bin/python -m serial_bridge
.venv/bin/python -m fan_adapter
```

Without the board, start the fake Master first and point `SERIAL_PORT` at the link it creates:

```sh
.venv/bin/python tools/fake_master.py --link fake-master.tty --temperature 32
SERIAL_PORT=$PWD/fake-master.tty .venv/bin/python -m serial_bridge
```

Type a number in the fake Master's terminal to change node 1's temperature.

### With a Xiaomi fan

Written for the Mi Smart Standing Fan 2 Lite (`dmaker.fan.1c`). The gateway talks to the fan directly over the LAN (miIO, UDP 54321), so the Mac mini and the fan must be on the same network and the fan needs a fixed IP in the router.

1. Pair the fan in Mi Home.
2. Get its IP and 32-character token, for example with [Xiaomi-cloud-tokens-extractor](https://github.com/PiotrMachowski/Xiaomi-cloud-tokens-extractor). The token changes when the fan is reset and paired again.
3. Put them in `.env` as `XIAOMI_FAN_IP` and `XIAOMI_FAN_TOKEN`. The token controls the fan, so keep it out of git.
4. Check the link, then run the module in place of `fan_adapter`:

```sh
.venv/bin/miiocli device --ip FAN_IP --token FAN_TOKEN info
.venv/bin/python -m xiaomi_fan
```

The module polls the fan every `XIAOMI_FAN_POLL_S` seconds, so switching it with the remote or Mi Home also updates `iot/fan-01/telemetry`. While the fan is unreachable it publishes no telemetry and answers RPCs with `fan_unreachable`.

Another MIoT fan works if its on/off property is service 2, property 1; otherwise change `POWER_PROPERTY` in `xiaomi_fan/device.py`.

### With the cloud connector

In `CoreIOT-Integrate/config.json`, point `local` at this broker and add the second node:

```json
"devices": {
  "env-01": "Room-Environment",
  "env-02": "Room-Environment-2",
  "fan-01": "Room-Fan"
}
```

Export the same `LOCAL_MQTT_USERNAME` and `LOCAL_MQTT_PASSWORD` before starting `cloud_connector.py`.

## Bus contract

Topics are `<TOPIC_PREFIX>/<device>/<kind>`, QoS 1, not retained. The first four rows are the contract from `CoreIOT-Integrate/README.md`; the last two are internal to the gateway and are not forwarded to CoreIOT.

| Topic | Publisher | Payload |
| --- | --- | --- |
| `iot/env-01/telemetry`, `iot/env-02/telemetry` | serial_bridge | `{"temperature":26.5,"humidity":65.1}` |
| `iot/fan-01/telemetry` | fan_adapter | `{"fan_on":true}` on change and every `FAN_REPORT_INTERVAL_S` |
| `iot/fan-01/rpc/request` | cloud_connector | `{"request_id":"abc","method":"setFan","params":{"on":true},"expires_at":1900000000000}` |
| `iot/fan-01/rpc/response` | fan_adapter | `{"request_id":"abc","data":{"success":true,"fan_on":true}}` |
| `iot/env-01/state` | serial_bridge | `{"led_on":true,"neo_on":false,"rgb":[0,0,255]}` |
| `iot/env-01/cmd` | fan_adapter, anyone | `{"command":"LED_ON"}`; also `LED_OFF`, `NEO_ON`, `NEO_OFF`, `PING`, `{"command":"RGB","rgb":[255,0,0]}` |

Each module also publishes a retained `sys/<module>/status` (`online` / `offline`, with a Last Will).

RPC error values: `fan_unreachable` (no confirmation within `FAN_CONFIRM_TIMEOUT_S`), `superseded` (a newer opposite request arrived), `unsupported_method`, `params_require_boolean_on`, `busy`.

A node reading of exactly 0.0 °C and 0.0 % is the firmware's marker for a failed sensor read, so the bridge publishes the state but no telemetry for it.

## Tests

```sh
.venv/bin/python -m pytest
```

## Extending

- **Another node:** add it to `NODE_MAP` (`3:env-03`) and to the connector's `devices`. The Master firmware must route that node first; the bridge refuses to send commands to nodes other than 1 and 2 because the current Master broadcasts unknown targets.
- **Another real fan:** follow `xiaomi_fan`: serve `iot/fan-01/rpc/request`, publish `iot/fan-01/telemetry`, and stop running the other fan modules. Nothing else changes.
- **A new module (logger, AI, web UI):** create `gateway/<name>/__main__.py`, call `bus.connect("<name>", settings, [topics], on_message)` from `common/bus.py`, and subscribe to the topics above. It needs no changes to existing modules.
- **A new sensor value:** once the Master prints it, add it to `TELEMETRY_PATTERN` and `Reading.telemetry()` in `serial_bridge/protocol.py`. The connector forwards any flat scalar field.
