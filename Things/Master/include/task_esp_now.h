#ifndef __TASK_ESP_NOW_H__
#define __TASK_ESP_NOW_H__

#include <Arduino.h>

enum MessageType : uint8_t
{
    MSG_PING = 1,
    MSG_PONG = 2,
    MSG_SET_LED = 3,
    MSG_TELEMETRY = 4
};

struct EspNowMessage
{
    uint8_t messageType;
    uint32_t deviceID;
    uint32_t sequence;

    bool singleLedOn;
    bool neoLedOn;
    uint8_t neoRed;
    uint8_t neoGreen;
    uint8_t neoBlue;

    float temperature;
    float humidity;

    uint8_t inferenceState;
    float inferenceScore;
} __attribute__((packed));

bool initESPNow();
bool sendMessage(const uint8_t *nodeMac, const EspNowMessage &message);

void task_esp_now(void *pvParameters);

#endif //__TASK_ESP_NOW_H__