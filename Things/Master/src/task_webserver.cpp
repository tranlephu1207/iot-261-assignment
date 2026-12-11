#include "task_webserver.h"
#include "task_serial.h"
#include "global.h"
#include "web_config.h"
#include "web_page.h"
#include <WiFi.h>
#include <WebServer.h>

// Nodes never join a network, so their radio stays on channel 1. ESP-NOW only
// reaches them while the access point is on that same channel.
constexpr int WEB_AP_CHANNEL = 1;
constexpr int WEB_AP_MAX_CLIENTS = 4;
constexpr size_t WEB_AP_MIN_PASSWORD_LENGTH = 8;
constexpr uint16_t WEB_PORT = 80;
constexpr uint32_t NODE_ONLINE_TIMEOUT_MS = 10000;
constexpr size_t STATE_JSON_SIZE = 512;
constexpr const char *LED_ACTIONS[] = {"LED_ON", "LED_OFF", "NEO_ON", "NEO_OFF"};

static WebServer server(WEB_PORT);

static bool isLedAction(const String &action)
{
    for (const char *known : LED_ACTIONS)
    {
        if (action == known)
        {
            return true;
        }
    }

    return false;
}

static int appendNode(char *buffer, size_t size, uint32_t deviceID, uint32_t now)
{
    const NodeState state = nodeState[deviceID];
    const uint32_t ageMs = now - state.lastSeenMs;
    const bool online = state.hasTelemetry && ageMs <= NODE_ONLINE_TIMEOUT_MS;
    // A node reports exactly 0.0 / 0.0 when its sensor read failed.
    const bool hasReading = online && !(state.temperature == 0.0f && state.humidity == 0.0f);

    return snprintf(buffer, size,
                    "{\"id\":%lu,\"online\":%s,\"hasReading\":%s,\"temperature\":%.1f,\"humidity\":%.1f,"
                    "\"ledOn\":%s,\"neoOn\":%s,\"rgb\":[%u,%u,%u],\"ageMs\":%lu}",
                    static_cast<unsigned long>(deviceID),
                    online ? "true" : "false",
                    hasReading ? "true" : "false",
                    state.temperature, state.humidity,
                    state.singleLedOn ? "true" : "false",
                    state.neoLedOn ? "true" : "false",
                    state.neoRed, state.neoGreen, state.neoBlue,
                    static_cast<unsigned long>(state.hasTelemetry ? ageMs : 0));
}

static void handleState()
{
    char json[STATE_JSON_SIZE];
    const uint32_t now = millis();

    int length = snprintf(json, sizeof(json), "{\"uptimeMs\":%lu,\"nodes\":[", static_cast<unsigned long>(now));
    for (uint32_t deviceID = NODE_1_ID; deviceID <= NODE_2_ID; deviceID++)
    {
        if (deviceID != NODE_1_ID)
        {
            length += snprintf(json + length, sizeof(json) - length, ",");
        }
        length += appendNode(json + length, sizeof(json) - length, deviceID, now);
    }
    snprintf(json + length, sizeof(json) - length, "]}");

    server.sendHeader("Cache-Control", "no-store");
    server.send(200, "application/json", json);
}

static void sendResult(int status, const char *error)
{
    char json[96];
    if (error == nullptr)
    {
        snprintf(json, sizeof(json), "{\"success\":true}");
    }
    else
    {
        snprintf(json, sizeof(json), "{\"success\":false,\"error\":\"%s\"}", error);
    }

    server.send(status, "application/json", json);
}

static void handleLed()
{
    const long node = server.arg("node").toInt();
    const String action = server.arg("action");

    if (node != static_cast<long>(NODE_1_ID) && node != static_cast<long>(NODE_2_ID))
    {
        sendResult(400, "unknown_node");
        return;
    }

    if (!isLedAction(action))
    {
        sendResult(400, "unknown_action");
        return;
    }

    if (!sendLedCommand(static_cast<uint32_t>(node), action))
    {
        sendResult(503, "send_failed");
        return;
    }

    sendResult(200, nullptr);
}

static void handlePage()
{
    server.send_P(200, "text/html; charset=utf-8", WEB_PAGE);
}

static void handleNotFound()
{
    sendResult(404, "not_found");
}

bool initAccessPoint()
{
    if (strlen(WEB_AP_PASSWORD) < WEB_AP_MIN_PASSWORD_LENGTH)
    {
        Serial.println("WEB_AP_PASSWORD needs at least 8 characters");
        return false;
    }

    WiFi.mode(WIFI_AP_STA);
    if (!WiFi.softAP(WEB_AP_SSID, WEB_AP_PASSWORD, WEB_AP_CHANNEL, 0, WEB_AP_MAX_CLIENTS))
    {
        return false;
    }

    Serial.printf("WEB AP = %s, URL = http://%s/\n", WEB_AP_SSID, WiFi.softAPIP().toString().c_str());
    return true;
}

void task_webserver(void *pvParameters)
{
    (void)pvParameters;

    server.on("/", HTTP_GET, handlePage);
    server.on("/api/state", HTTP_GET, handleState);
    server.on("/api/led", HTTP_POST, handleLed);
    server.onNotFound(handleNotFound);
    server.begin();

    while (1)
    {
        server.handleClient();
        vTaskDelay(pdMS_TO_TICKS(5));
    }
}
