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
| `web_ui` | Serves a local page that shows the readings, fan state and module status from the bus, and switches the fan with the same `setFan` RPC. |
| `logger` | Records every bus message to a SQLite file, for training the AI and for measurements. |
| `ai_engine` | Checks each node reading with a trained anomaly detector and publishes the verdict, which the cloud connector forwards to CoreIOT. |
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

Written for the Mi Smart Standing Fan 2 Lite (`dmaker.fan.1c`). The gateway talks to the fan directly over the LAN (miIO, UDP 54321), so the Mac mini and the fan must be on the same network.

1. Pair the fan in Mi Home.
2. Get its IP and 32-character token, for example with [Xiaomi-cloud-tokens-extractor](https://github.com/PiotrMachowski/Xiaomi-cloud-tokens-extractor). The token changes when the fan is reset and paired again.
3. Put them in `.env` as `XIAOMI_FAN_IP` and `XIAOMI_FAN_TOKEN`. The token controls the fan, so keep it out of git.
4. Check the link, then run the module in place of `fan_adapter`:

```sh
.venv/bin/miiocli device --ip FAN_IP --token FAN_TOKEN info
.venv/bin/python -m xiaomi_fan
```

The module polls the fan every `XIAOMI_FAN_POLL_S` seconds, so switching it with the remote or Mi Home also updates `iot/fan-01/telemetry`. While the fan is unreachable it publishes no telemetry and answers RPCs with `fan_unreachable`.

If the fan stops answering at its address, the module broadcasts a miIO hello on the LAN (at most every 30 seconds), tries the token on each device that answers, and carries on with the address where it works. The new address is logged and kept in memory only, so a fixed IP in the router is still the reliable setup. `XIAOMI_FAN_IP` may be left empty to find the fan by scanning at startup. Scanning does not cross guest networks, VLANs or client isolation, and a fan that was reset and paired again needs its new token in `.env`.

Another MIoT fan works if its on/off property is service 2, property 1; otherwise change `POWER_PROPERTY` in `xiaomi_fan/device.py`.

### Local web page

```sh
.venv/bin/python -m web_ui
```

Open http://127.0.0.1:8770/. The page reads only the local bus, so it works without CoreIOT and alongside the cloud connector. It shows:

- each node in `NODE_MAP`: temperature, humidity, LED state, and how old the last reading is (offline after 10 seconds without one);
- the fan: on or off, and when it last reported (offline after 75 seconds);
- which gateway modules are online, from `sys/<module>/status`;
- a log of fan commands, their source (this page or CoreIOT), the adapter's answer, and module status changes.

**Turn fan on** / **Turn fan off** publish a `setFan` request on `iot/fan-01/rpc/request` and wait for the fan module's answer, so the page reports success only when the fan confirmed it. With no fan module running the answer is `adapter_timeout`.

A manual command does not pause the automation: while the temperature is above 30 °C or below 29 °C, the CoreIOT rule chain sets the fan again on the next reading.

`WEB_UI_HOST` and `WEB_UI_PORT` choose where it listens. On the default `127.0.0.1` only this machine can open it. Setting `WEB_UI_HOST=0.0.0.0` lets anyone on the LAN open the page and switch the fan; there is no login.

| Route | Does |
| --- | --- |
| `GET /api/state` | `{"success":true,"data":{"nodes":[...],"fan":{...},"modules":[...],"events":[...]},"error":null}` |
| `POST /api/fan` | JSON body `{"on":true}`. Answers `{"success":true,"data":{"fan_on":true},"error":null}`, or an error: `adapter_timeout` (504), an adapter error such as `fan_unreachable` (502), `body_requires_boolean_on` (400). |

### Anomaly detection

The AI learns what each node's normal readings look like and flags readings that do not fit. It works in three steps.

**1. Record.** Run the logger next to `serial_bridge` while the nodes behave normally:

```sh
.venv/bin/python -m logger
```

It writes every bus message to `data/bus.sqlite3` (`LOG_DB_PATH`), table `messages(id, ts_ms, topic, payload)`. Training needs at least 40 normal readings per node after the hold-out, so record a few minutes; more is better. The file is not committed and grows without limit, so delete it when a recording is no longer needed.

**2. Train.**

```sh
.venv/bin/python -m ai_engine.train --known-anomalies "48.5:22.1,27.0:98.8,5.2:12.4"
```

Each node gets its own detector, saved to `data/anomaly_model.joblib` (`AI_MODEL_PATH`). The command prints a test report per node:

```
env-02: 394 readings, trained on 219 normal | test: TP 77, FP 0, FN 0, TN 93 | precision 100.0%, recall 100.0%
```

The detector must be trained on normal readings only; anomalies left in the training data are learned as normal and then missed. `--known-anomalies` lists readings to keep out of training, as `TEMPERATURE:HUMIDITY` exactly as they appear on the bus. The three pairs above are the faults Node_2's firmware replays; check the log for the exact values the Master prints. Those readings become the test anomalies, together with the last 30 % of the normal readings (`--holdout`), so the report covers only readings the detector did not train on. A node without known anomalies reports `precision n/a, recall n/a` and only its false-alarm count (FP).

**3. Run.**

```sh
.venv/bin/python -m ai_engine
```

For every reading of a trained node it publishes on `iot/ai-01/telemetry`:

```json
{"env_02_anomaly":1,"env_02_score":-1.0}
```

`<node>_anomaly` is 1 or 0. `<node>_score` runs from 0, the edge of what the detector learned as normal, down to -1, a reading unlike anything in training; below -0.5 is an anomaly. The first five readings after a start only fill the history and get no verdict. The web page shows the verdict on each node's card and logs each anomaly.

How it decides: the features are how far the temperature and the humidity sit from the median of the node's previous ten readings, so it reacts to sudden jumps and sensor faults, not to the room slowly warming up. The model is a one-class SVM (scikit-learn). Retrain when the node's normal behaviour changes, for example a different sensor or reporting interval.

To reach CoreIOT, the connector's `devices` needs `"ai-01": "Room-AI"` (see below); restart the connector after adding it.

Without the board, `tools/fake_master.py` replays Node_2's loop, so all three steps can be tried with it.

### On-device model (TinyML)

`tinyml` trains a second, much smaller detector that runs on Node_1 itself with TensorFlow Lite Micro, so the node flags an anomaly without the gateway. It reuses the logger's recording.

TensorFlow is large, so it lives in its own environment:

```sh
python3 -m venv .venv-tinyml
.venv-tinyml/bin/python -m pip install -r requirements-tinyml.txt
```

**1. Record** with the logger as above. Training needs at least 200 calm windows; an hour of readings is a sensible minimum.

**2. Train and export.**

```sh
.venv-tinyml/bin/python -m tinyml.train --disturbed "2026-12-03T22:01/2026-12-03T22:23"
```

`--disturbed` lists periods (local time, comma-separated `START/END`) when someone heated or breathed on the sensor. They stay out of training and are reported on their own. Within each calm stretch the earliest 60 % of the readings train the model, the next 20 % set the alarm threshold and the last 20 % test it. The command prints:

```
3157 readings | windows: 1470 training, 471 validation, 475 test
Model: 4392 bytes | error threshold 0.04002
False alarms on held-out calm windows: 0 of 475 (0.0%)
Flagged in the disturbed periods: 127 of 651 (19.5%)
Caught, injected temperature +1.0 C: 475 of 475 (100.0%)
```

The "injected" rows shift the newest reading of each test window by the stated amount; they are synthetic faults, not measured ones.

It writes three files:

| File | For |
| --- | --- |
| `data/anomaly_autoencoder.tflite` | The model, to inspect or load elsewhere |
| `../Things/Node_1/include/anomaly_model.h` | The same model as a C array, with the window size, scales, threshold and a self-test vector; committed, compiled into the firmware |
| `data/tinyml_report.json` | The numbers above |

**3. Flash** Node_1 (`pio run -t upload` in `Things/Node_1`). At boot the node runs the self-test vector and prints the error it got next to the one this tool computed:

```
TINYML SELF-TEST expected: 0.400176, got: 0.400176, inference: 248 us, PASS
```

`FAIL` means the firmware and the header disagree; the node then keeps sending readings, without a verdict.

How it decides: the input is the last ten readings, each as its distance from the window's median (temperature in units of 0.5 °C, humidity in units of 2 %RH). The model is an autoencoder (20 → 8 → 4 → 8 → 20, tanh) trained to reproduce calm windows. The mean squared error of its reproduction, divided by the threshold, is `tinyml_score`; above 1 is an anomaly. A jump stays in the window for ten readings, so one spike is reported for about 20 seconds. The node sends the verdict in its ESP-NOW packet, the Master prints it on the `TELEMETRY` line and `serial_bridge` adds `tinyml_anomaly` and `tinyml_score` to the node's telemetry, which the connector forwards unchanged.

The ESP-NOW packet grew by five bytes for this, so all three boards must run firmware built from the same commit; a board with the old packet size is ignored by the others.

### With the cloud connector

In `CoreIOT-Integrate/config.json`, point `local` at this broker and add the second node:

```json
"devices": {
  "env-01": "Room-Environment",
  "env-02": "Room-Environment-2",
  "fan-01": "Room-Fan",
  "ai-01": "Room-AI"
}
```

The connector reads the broker login from `LOCAL_MQTT_USERNAME` / `LOCAL_MQTT_PASSWORD` and the Gateway access token from `COREIOT_GATEWAY_TOKEN`. Keep the token in `CoreIOT-Integrate/.env` as `export COREIOT_GATEWAY_TOKEN=...` (ignored by git), or leave it unset to be asked for it. The connector only needs `paho-mqtt`, so this venv can run it:

```sh
cd CoreIOT-Integrate
set -a; . ../gateway/.env; . ./.env; set +a
../gateway/.venv/bin/python cloud_connector.py --check-config
../gateway/.venv/bin/python cloud_connector.py
```

Wait for `Local broker connected` and `CoreIOT connected`. Run one Gateway client per token: close Gateway Monitor, `gateway_ui.py` and `demo_gateway.py` first, or they take the RPCs.

## Run everything

Start in this order, one terminal each. Every process reconnects on its own, so a later restart of any of them is fine.

| # | Where | Command | Ready when |
| --- | --- | --- | --- |
| 1 | `gateway/` | `docker compose up -d` (Docker Desktop must be running) | `docker compose ps` shows `running` |
| 2 | `gateway/` | `.venv/bin/python -m serial_bridge` (needs the Master on USB; skip to test the fan alone) | telemetry lines appear |
| 3 | `gateway/` | `.venv/bin/python -m xiaomi_fan`, or `-m fan_adapter` for the LED stand-in | `xiaomi-fan connected to broker` |
| 4 | `CoreIOT-Integrate/` | the connector commands above | `CoreIOT connected` |
| 5 | `gateway/` | `.venv/bin/python -m web_ui` (optional) | `Gateway page at http://127.0.0.1:8770/` |
| 6 | `gateway/` | `.venv/bin/python -m ai_engine` (optional, needs a trained model) | `Checking env-01, env-02; results go to iot/ai-01/telemetry` |

Then check it end to end:

1. On [CoreIOT](https://app.coreiot.io), `Room-Fan → Latest telemetry` shows a fresh `fan_on`.
2. Send the two-way RPC `setFan` with params `{"on": false}` to `Room-Fan`, or use the dashboard switch. The fan turns off and `fan_on` becomes `false`.
3. Switch the fan with its remote or Mi Home. `fan_on` follows within `XIAOMI_FAN_POLL_S` seconds.
4. With `serial_bridge` running, `Room-Environment` shows temperature and humidity, and the rule chain in `CoreIOT-Integrate/RULECHAIN.md` switches the fan from them.

To watch the bus while testing (the broker login is in `.env`):

```sh
set -a; . ./.env; set +a
docker compose exec mosquitto mosquitto_sub -u "$LOCAL_MQTT_USERNAME" -P "$LOCAL_MQTT_PASSWORD" -t 'iot/#' -t 'sys/#' -v
```

### When it does not work

| Symptom | Likely cause |
| --- | --- |
| `Broker rejected ... check LOCAL_MQTT_USERNAME/PASSWORD` | `.env` and `mosquitto/config/passwd` disagree. Run the `mosquitto_passwd` command from Setup again with the password in `.env`, then `docker compose restart`. |
| `Fan is unreachable` and `Scan found 0 miIO device(s)` | The fan is off the LAN, on a guest network, or the router isolates clients. |
| `Fan is unreachable` and the scan finds devices, none the fan | Wrong `XIAOMI_FAN_TOKEN`; it changes when the fan is reset and paired again. |
| RPC answers `adapter_timeout` on CoreIOT | No fan module is running, or two are (`fan_adapter` and `xiaomi_fan`). |
| Connector logs `Local broker connected` only | Wrong Gateway token, or the device lacks the **Is gateway** flag. |

## Bus contract

Topics are `<TOPIC_PREFIX>/<device>/<kind>`, QoS 1, not retained. The first four rows are the contract from `CoreIOT-Integrate/README.md`; the last two are internal to the gateway and are not forwarded to CoreIOT.

| Topic | Publisher | Payload |
| --- | --- | --- |
| `iot/env-01/telemetry`, `iot/env-02/telemetry` | serial_bridge | `{"temperature":26.5,"humidity":65.1}`; a node that runs its own model adds `"tinyml_anomaly":0,"tinyml_score":0.123` |
| `iot/fan-01/telemetry` | fan_adapter | `{"fan_on":true}` on change and every `FAN_REPORT_INTERVAL_S` |
| `iot/fan-01/rpc/request` | cloud_connector, web_ui | `{"request_id":"abc","method":"setFan","params":{"on":true},"expires_at":1900000000000}` |
| `iot/fan-01/rpc/response` | fan_adapter | `{"request_id":"abc","data":{"success":true,"fan_on":true}}` |
| `iot/ai-01/telemetry` | ai_engine | `{"env_02_anomaly":1,"env_02_score":-1.0}` |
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
- **A new module:** create `gateway/<name>/__main__.py`, call `bus.connect("<name>", settings, [topics], on_message)` from `common/bus.py`, and subscribe to the topics above. It needs no changes to existing modules.
- **A new sensor value:** once the Master prints it, add it to `TELEMETRY_PATTERN` and `Reading.telemetry()` in `serial_bridge/protocol.py`. The connector forwards any flat scalar field.
