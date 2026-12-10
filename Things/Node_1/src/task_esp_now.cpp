#include "task_esp_now.h"
#include "task_dht20.h"
#include "tinyml_detector.h"
#include "global.h"
#include "espnow_keys.h"
#include <WiFi.h>
#include <esp_now.h>

void onDataSent(const uint8_t *macAddr, esp_now_send_status_t status)
{
    (void)macAddr;
    (void)status;
}

void onDataReceived(const uint8_t *macAddr, const uint8_t *incomingData, int length)
{
    if (memcmp(macAddr, masterMac, 6) != 0)
    {
        return;
    }

    if (length != sizeof(EspNowMessage))
    {
        Serial.printf("onDataReceived: wrong data length %d\n", length);
        return;
    }

    EspNowMessage message;
    memcpy(&message, incomingData, sizeof(message));

    if (message.messageType != MSG_PING)
    {
        if (message.messageType == MSG_SET_LED)
        {
            updateLED(message.singleLedOn, message.neoLedOn, message.neoRed, message.neoGreen, message.neoBlue);
            Serial.printf("Single LED: %u, Neo LED: %u, rgb: %u,%u,%u\n", singleLedOn, neoLedOn, neoRed, neoGreen, neoBlue);
        }

        return;
    }

    Serial.printf("PING RECEIVED SEQUENCE = %lu\n", static_cast<unsigned long>(message.sequence));

    EspNowMessage response = {};
    response.messageType = MSG_PONG;
    response.deviceID = DEVICE_ID;
    response.sequence = message.sequence;

    esp_err_t result = esp_now_send(masterMac, reinterpret_cast<const uint8_t *>(&response), sizeof(response));

    Serial.println(result == ESP_OK ? "PONG QUEUE SUCCESS" : "PONG QUEUE FAILED");
}

bool initESPNow()
{
    WiFi.mode(WIFI_STA);

    esp_now_deinit();
    if (esp_now_init() != ESP_OK)
    {
        return false;
    }

    if (esp_now_set_pmk(ESPNOW_PMK) != ESP_OK)
    {
        return false;
    }

    esp_now_register_send_cb(onDataSent);
    esp_now_register_recv_cb(onDataReceived);

    esp_now_peer_info_t peer = {};
    memcpy(peer.peer_addr, masterMac, 6);
    peer.channel = 0;
    peer.encrypt = true;
    memcpy(peer.lmk, ESPNOW_LMK, ESP_NOW_KEY_LEN);

    return (esp_now_add_peer(&peer) == ESP_OK);
}

void task_publish_telemetry(void *pvParameters)
{
    while (1)
    {
        DHT20Data data = dht20.getLatest();

        EspNowMessage telemetry = {};
        telemetry.messageType = MSG_TELEMETRY;
        telemetry.deviceID = DEVICE_ID;
        telemetry.sequence = ++sequence;

        telemetry.singleLedOn = singleLedOn;
        telemetry.neoLedOn = neoLedOn;
        telemetry.neoRed = neoRed;
        telemetry.neoGreen = neoGreen;
        telemetry.neoBlue = neoBlue;

        telemetry.temperature = data.isValid ? data.temperature : 0.0f;
        telemetry.humidity = data.isValid ? data.humidity : 0.0f;

        InferenceResult verdict = {INFERENCE_NONE, 0.0f};
        if (data.isValid)
        {
            verdict = judgeReading(data.temperature, data.humidity);
        }
        else
        {
            resetAnomalyWindow();
        }
        telemetry.inferenceState = verdict.state;
        telemetry.inferenceScore = verdict.score;

        esp_now_send(masterMac, reinterpret_cast<const uint8_t *>(&telemetry), sizeof(telemetry));

        Serial.printf("deviceID: %lu, sequence: %lu, singleLed: %u, neoLed: %u, temperature: %.1f °C, humidity: %.1f %%, tinyml: %u, score: %.3f\n",
            static_cast<unsigned long>(telemetry.deviceID), static_cast<unsigned long>(telemetry.sequence),
            telemetry.singleLedOn, telemetry.neoLedOn, telemetry.temperature, telemetry.humidity,
            telemetry.inferenceState, telemetry.inferenceScore);

        vTaskDelay(pdMS_TO_TICKS(TASK_PUBLISH_TELEMETRY_INTERVAL_MS));
    }
}