#ifndef __TASK_GLOBAL_H__
#define __TASK_GLOBAL_H__

#include <Adafruit_NeoPixel.h>
#include "task_dht20.h"

constexpr const uint32_t DEVICE_ID = 2;

constexpr uint8_t SINGLE_LED_PIN = 48;
constexpr uint8_t NEO_LED_PIN = 45;

extern bool singleLedOn;
extern bool neoLedOn;
extern uint8_t neoRed;
extern uint8_t neoGreen;
extern uint8_t neoBlue;
extern Adafruit_NeoPixel neoLed;

extern uint8_t masterMac[];
extern uint32_t sequence;
constexpr uint32_t TASK_PUBLISH_TELEMETRY_INTERVAL_MS = 2000;

extern DHT20Sensor dht20;
constexpr uint32_t TASK_DHT20_INTERVAL_MS = 2000;

void initLED();
void updateLED(bool _singleLedOn, bool _neoLedOn, uint8_t _neoRed, uint8_t _neoGreen, uint8_t _neoBlue);

#endif //__TASK_GLOBAL_H__