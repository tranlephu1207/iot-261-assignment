# Gateway

Python command-line application that communicates with the Master YoloUNO over USB Serial.

## Setup

```bash
cd Gateway
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

## Run

List the serial port on macOS, for example:

```bash
ls /dev/cu.*
```

Then start the gateway:

```bash
source .venv/bin/activate
python main.py --port /dev/cu.usbmodem2101 --baud 115200
```

## Current implementation

- `serial_manager.py`: opens, closes and exchanges text lines through PySerial.
- `command_handler.py`: validates targets and LED/PING/RGB commands.
- `main.py`: interactive CLI with a background Serial receive loop.
- `prompt_toolkit` keeps command entry stable while telemetry arrives asynchronously.
- Supported commands:
  - `PING`
  - `NODE1 PING`
  - `NODE2 PING`
  - `NODE1 LED_ON`
  - `NODE2 LED_OFF`
  - `NODE1 NEO_ON`
  - `NODE2 NEO_OFF`
  - `NODE1 RGB 255 0 0`
  - `NODE2 RGB 0 0 255`
  - `LED_ON`, `LED_OFF`, `NEO_ON`, `NEO_OFF`
  - `ALL RGB 255 0 0`
  - `quit` or `exit`

## Optional next work

- Display a structured node status summary.
- Implement heartbeat and online/offline detection.
- Add packet-loss and latency display.
