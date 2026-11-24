# Master

Independent PlatformIO firmware project for the YoloUNO ESP-NOW coordinator.

## Responsibilities

- Receive commands from the Python Gateway over USB Serial.
- Route PING and LED/NeoPixel commands to Node_1 or Node_2 with ESP-NOW.
- Receive PONG and telemetry packets.
- Forward ESP-NOW send status, PONG, and telemetry lines to the Gateway.

## Current implementation

- ESP-NOW peers: Node_1 and Node_2.
- PING command: bare `PING`, `NODE1 PING`, or `NODE2 PING`.
- LED commands: bare broadcast `LED_ON`, `LED_OFF`, `NEO_ON`, or `NEO_OFF`; or `NODE1` / `NODE2` followed by the action.
- RGB command: `ALL RGB R G B`, `NODE1 RGB R G B`, or `NODE2 RGB R G B`.
- Receives PONG and telemetry packets.
- Tracks a local copy of LED state for each node.
- Prints line-delimited responses over Serial.
- Supports individual and broadcast PING/LED/NeoPixel commands.
- Gateway receive loop processes messages asynchronously.

## Next implementation

- Add heartbeat and online/offline detection.
- Add retry and timeout handling.

## Build and upload

Open this `Master/` directory in VS Code and use PlatformIO:

- Build: `PlatformIO: Build`
- Upload: `PlatformIO: Upload`
- Serial monitor speed: `115200`
