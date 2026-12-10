# Node_1

Independent PlatformIO firmware project for the first YoloUNO slave node.

## Current behavior

- Receives PING and LED commands from Master.
- Sends PONG responses.
- Controls GPIO 48 single LED.
- Controls one NeoPixel on GPIO 45.
- Reads DHT20 through I2C `SDA=11`, `SCL=12`.
- Uses the DHT20 library from `robtillaart/DHT20@^0.3.1`.
- DHT20 reads run in the `task_read_dht20` FreeRTOS task.
- Latest DHT20 data is shared with `task_publish_telemetry` through `latestReading` and a mutex.
- Publishes telemetry every 2 seconds.
- ESP-NOW is encrypted with the keys in `../shared/espnow_keys.h` (copy `espnow_keys.example.h`; same file on all three boards).

## Sensor implementation

The sensor code is separated into `include/task_dht20.h` and `src/task_dht20.cpp`.

The class exposes `read()` for direct I2C sensor reads and `getLatest()` for retrieving the latest task-protected cache.

## Build status

The project builds successfully with PlatformIO and has been uploaded and tested on Node_1.
