#include "task_esp_now.h"
#include "global.h"
#include "espnow_keys.h"
#include <WiFi.h>
#include <esp_now.h>

bool sendMessage(const uint8_t *nodeMac, const EspNowMessage &message)
{
    return (esp_now_send(nodeMac, reinterpret_cast<const uint8_t *>(&message), sizeof(message)) == ESP_OK);
}

void onDataSent(const uint8_t *macAddr, esp_now_send_status_t status)
{
    Serial.print(status == ESP_NOW_SEND_SUCCESS ? "SEND_STATUS SUCCESS, MAC = " : "SEND_STATUS FAILED, MAC = ");
    Serial.printf("%02X:%02X:%02X:%02X:%02X:%02X\n", macAddr[0], macAddr[1], macAddr[2], macAddr[3], macAddr[4], macAddr[5]);
}

void onDataReceived(const uint8_t *macAddr, const uint8_t *incomingData, int length)
{
    if (length != sizeof(EspNowMessage))
    {
        Serial.printf("onDataReceived: wrong data length %d\n", length);
        return;
    }

    EspNowMessage msg;
    memcpy(&msg, incomingData, sizeof(msg));

    if (!isSupportDevice(msg.deviceID))
    {
        return;
    }

    if (memcmp(macAddr, getDeviceMAC(msg.deviceID), 6) != 0)
    {
        return;
    }

    if (msg.messageType == MSG_TELEMETRY)
    {
        NodeState &state = nodeState[msg.deviceID];
        state.singleLedOn = msg.singleLedOn;
        state.neoLedOn = msg.neoLedOn;
        state.neoRed = msg.neoRed;
        state.neoGreen = msg.neoGreen;
        state.neoBlue = msg.neoBlue;
        state.temperature = msg.temperature;
        state.humidity = msg.humidity;
        state.lastSeenMs = millis();
        state.hasTelemetry = true;

        Serial.printf("TELEMETRY node: %u, Single LED: %u, Neo LED: %u, rgb: (%u,%u,%u), temperature: %.1f °C, humidity: %.1f %%, tinyml: %u, score: %.3f\n",
            msg.deviceID, msg.singleLedOn, msg.neoLedOn, msg.neoRed, msg.neoGreen, msg.neoBlue, msg.temperature, msg.humidity,
            msg.inferenceState, msg.inferenceScore);
    }
    else if (msg.messageType == MSG_PONG)
    {
        Serial.printf("PONG NODE = %u, SEQUENCE = %lu\n", msg.deviceID, static_cast<unsigned long>(msg.sequence));
    }
    else
    {
        Serial.printf("Unknown message type: \n", msg.messageType);
    }
}

bool addPeer(const uint8_t *macAddress)
{
    esp_now_peer_info_t peer = {};
    memcpy(peer.peer_addr, macAddress, 6);
    peer.channel = 0;
    peer.encrypt = true;
    memcpy(peer.lmk, ESPNOW_LMK, ESP_NOW_KEY_LEN);
    
    return (esp_now_add_peer(&peer) == ESP_OK);
}

bool initESPNow()
{
    // The web access point lives on the AP interface; WIFI_STA here would shut it down.
    WiFi.mode(WIFI_AP_STA);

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

    if (!addPeer(node1Mac))
    {
        Serial.println("addPeer(node1Mac) failed");
        return false;
    }

    if (!addPeer(node2Mac))
    {
        Serial.println("addPeer(node2Mac) failed");
        return false;
    }

    return true;
}

void task_esp_now(void *pvParameters)
{
    while (1)
    {
        vTaskDelay(pdMS_TO_TICKS(10));
    }
}