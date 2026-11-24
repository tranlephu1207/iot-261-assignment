# GetMacAdd

Independent PlatformIO utility project for reading a YoloUNO board's Wi-Fi Station MAC address.

## Workflow

1. Build and upload this project to one YoloUNO board.
2. Open the PlatformIO Serial Monitor at 115200 baud.
3. Copy the printed MAC address into `../docs/mac_addresses.md`.
4. Repeat with the Master, Node_1, and Node_2 boards.

Do not write illustrative placeholder addresses into ESP-NOW firmware.

## Status

MAC collection is complete:

| Role | MAC |
|---|---|
| Master | `F0:F5:BD:46:37:EC` |
| Node_1 | `28:84:85:82:F4:F4` |
| Node_2 | `80:B5:4E:DF:FD:8C` |

The utility prints `WiFi.macAddress()` repeatedly every 5 seconds at 115200 baud.
