# Master

Independent PlatformIO firmware project for the YoloUNO ESP-NOW coordinator.

## Responsibilities

- Receive commands from the Python Gateway over USB Serial.
- Route PING and LED/NeoPixel commands to Node_1 or Node_2 with ESP-NOW.
- Receive PONG and telemetry packets.
- Forward ESP-NOW send status, PONG, and telemetry lines to the Gateway.

## Current implementation

- ESP-NOW peers: Node_1 and Node_2, encrypted. Copy `../shared/espnow_keys.example.h` to `../shared/espnow_keys.h` and replace both 16-byte keys before building; all three boards must be flashed with the same file, which is ignored by git. Packets from any other MAC address are dropped.
- PING command: bare `PING`, `NODE1 PING`, or `NODE2 PING`.
- LED commands: bare broadcast `LED_ON`, `LED_OFF`, `NEO_ON`, or `NEO_OFF`; or `NODE1` / `NODE2` followed by the action.
- RGB command: `ALL RGB R G B`, `NODE1 RGB R G B`, or `NODE2 RGB R G B`.
- Receives PONG and telemetry packets.
- Tracks a local copy of LED state for each node.
- Prints line-delimited responses over Serial.
- Supports individual and broadcast PING/LED/NeoPixel commands.
- Gateway receive loop processes messages asynchronously.

## Local web page (T07)

The Master runs its own Wi-Fi access point and a small web server, so the room can be watched and the node LEDs switched without the gateway or the internet.

1. Copy `include/web_config.example.h` to `include/web_config.h` and set the network name and a password of at least 8 characters. `web_config.h` is ignored by git.
2. Build and upload.
3. Join that Wi-Fi network from a phone or laptop and open `http://192.168.4.1/`. The Master prints the URL on Serial at boot (`WEB AP = ..., URL = ...`).

The page shows each node's temperature, humidity, LED state and the age of its last packet, and has LED and NeoPixel buttons per node. It polls every 2 seconds.

| Route | Does |
| --- | --- |
| `GET /` | The page (`include/web_page.h`, everything inline because the access point has no internet). |
| `GET /api/state` | `{"uptimeMs":1234,"nodes":[{"id":1,"online":true,"hasReading":true,"temperature":26.5,"humidity":65.1,"ledOn":false,"neoOn":false,"rgb":[0,0,255],"ageMs":800}, ...]}` |
| `POST /api/led` | Form fields `node` (`1` or `2`) and `action` (`LED_ON`, `LED_OFF`, `NEO_ON`, `NEO_OFF`). Answers `{"success":true}` once the command is queued for ESP-NOW, or `{"success":false,"error":"..."}`. |

A node counts as online while its last telemetry is under 10 seconds old. `hasReading` is false when the node sent 0.0 °C and 0.0 %, its marker for a failed sensor read.

The access point is fixed to Wi-Fi channel 1. The nodes never join a network, so their radios stay on channel 1 and ESP-NOW keeps working; changing `WEB_AP_CHANNEL` would cut the Master off from them. If the access point cannot start (for example a password that is too short), the Master logs it and carries on without the web page.

A command sent from the page takes the same path as one from the gateway, so it also prints an `ACK ...` line on Serial. Anyone who knows the Wi-Fi password can switch the LEDs; there is no further login.

## Next implementation

- Add heartbeat and online/offline detection.
- Add retry and timeout handling.

## Build and upload

Open this `Master/` directory in VS Code and use PlatformIO:

- Build: `PlatformIO: Build`
- Upload: `PlatformIO: Upload`
- Serial monitor speed: `115200`
