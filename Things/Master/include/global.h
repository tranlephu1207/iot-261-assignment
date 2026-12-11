#ifndef __TASK_GLOBAL_H__
#define __TASK_GLOBAL_H__

#include <Adafruit_NeoPixel.h>

constexpr uint8_t SINGLE_LED_PIN = 48;
constexpr uint8_t NEO_LED_PIN = 45;

extern bool singleLedOn;
extern bool neoLedOn;
extern uint8_t neoRed;
extern uint8_t neoGreen;
extern uint8_t neoBlue;
extern Adafruit_NeoPixel neoLed;

constexpr const uint32_t DEVICE_ID = 99;
extern uint32_t sequence;

constexpr const uint8_t node1Mac[] = {0x28, 0x84, 0x85, 0x82, 0xF4, 0xF4};
constexpr const uint8_t node2Mac[] = {0x80, 0xB5, 0x4E, 0xDF, 0xFD, 0x8C};

constexpr const uint32_t NODE_1_ID = 1;
constexpr const uint32_t NODE_2_ID = 2;

struct NodeState
{
    bool singleLedOn;
    bool neoLedOn;
    uint8_t neoRed;
    uint8_t neoGreen;
    uint8_t neoBlue;
    bool hasTelemetry;
    float temperature;
    float humidity;
    uint32_t lastSeenMs;
} __attribute__((packed));

extern NodeState nodeState[3];

bool isSupportDevice(uint32_t deviceID);
const uint8_t* getDeviceMAC(uint32_t deviceID);

void initLED();
void updateLED(bool _singleLedOn, bool _neoLedOn, uint8_t _neoRed, uint8_t _neoGreen, uint8_t _neoBlue);

#endif //__TASK_GLOBAL_H__