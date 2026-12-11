#include "task_serial.h"
#include "task_esp_now.h"
#include "global.h"

void sendPing(uint32_t deviceID)
{
    EspNowMessage msg = {};
    msg.messageType = MSG_PING;
    msg.deviceID = DEVICE_ID;
    msg.sequence = ++sequence;

    bool queued = sendMessage(getDeviceMAC(deviceID), msg);
    Serial.printf("%s CMD = PING, NODE = %u, SEQUENCE = %lu\n", queued ? "ACK QUEUE_OK" : "ACK QUEUE_FAILED", deviceID, static_cast<unsigned long>(msg.sequence));
}

bool sendLedCommand(uint32_t deviceID, const String &action)
{
    NodeState &state = nodeState[deviceID];

    if (action == "LED_ON")
    {
        state.singleLedOn = true;
    }
    else if (action == "LED_OFF")
    {
        state.singleLedOn = false;
    }
    else if (action == "NEO_ON")
    {
        state.neoLedOn = true;
    }
    else if (action == "NEO_OFF")
    {
        state.neoLedOn = false;
    }

    EspNowMessage msg = {};
    msg.messageType = MSG_SET_LED;
    msg.deviceID = DEVICE_ID;
    msg.sequence = ++sequence;
    msg.singleLedOn = state.singleLedOn;
    msg.neoLedOn = state.neoLedOn;
    msg.neoRed = state.neoRed;
    msg.neoGreen = state.neoGreen;
    msg.neoBlue = state.neoBlue;

    const bool queued = sendMessage(getDeviceMAC(deviceID), msg);
    Serial.printf("%s CMD = LED, NODE = %u, ACTION = %s, SEQUENCE = %lu\n",
                  queued ? "ACK QUEUE_OK" : "ACK QUEUE_FAILED",
                  deviceID, action.c_str(), static_cast<unsigned long>(msg.sequence));
    return queued;
}

void sendNeoRgb(uint32_t deviceID, uint8_t red, uint8_t green, uint8_t blue)
{
    NodeState &state = nodeState[deviceID];
    state.neoLedOn = true;
    state.neoRed = red;
    state.neoGreen = green;
    state.neoBlue = blue;

    EspNowMessage msg = {};
    msg.messageType = MSG_SET_LED;
    msg.deviceID = DEVICE_ID;
    msg.sequence = ++sequence;
    msg.singleLedOn = state.singleLedOn;
    msg.neoLedOn = state.neoLedOn;
    msg.neoRed = state.neoRed;
    msg.neoGreen = state.neoGreen;
    msg.neoBlue = state.neoBlue;

    Serial.printf("%s CMD = RGB, NODE = %u, RGB = (%u,%u,%u), SEQUENCE = %lu\n",
                  sendMessage(getDeviceMAC(deviceID), msg) ? "ACK QUEUE_OK" : "ACK QUEUE_FAILED",
                  deviceID, red, green, blue, static_cast<unsigned long>(msg.sequence));
}

void task_serial(void *pvParameters)
{
    while (1)
    {
        if (!Serial.available())
        {
            delay(10);
            continue;
        }

        String command = Serial.readStringUntil('\n');
        command.trim();
        command.toUpperCase();

        if (command == "PING")
        {
            sendPing(NODE_1_ID);
            sendPing(NODE_2_ID);
        }
        else if (command == "NODE1 PING")
        {
            sendPing(NODE_1_ID);
        }
        else if (command == "NODE2 PING")
        {
            sendPing(NODE_2_ID);
        }
        else if (command == "LED_ON" || command == "LED_OFF" || command == "NEO_ON" || command == "NEO_OFF")
        {
            sendLedCommand(NODE_1_ID, command);
            sendLedCommand(NODE_2_ID, command);
        }
        else
        {
            int firstSpace = command.indexOf(' ');
            if (firstSpace > 0)
            {
                String target = command.substring(0, firstSpace);
                String rest = command.substring(firstSpace + 1);
                rest.trim();

                uint32_t deviceID = 0;
                if (target == "NODE1")
                {
                    deviceID = NODE_1_ID;
                }
                else if (target == "NODE2")
                {
                    deviceID = NODE_2_ID;
                }

                if (rest.startsWith("RGB "))
                {
                    int first = rest.indexOf(' ');
                    rest = rest.substring(first + 1);
                    int second = rest.indexOf(' ');
                    int third = rest.indexOf(' ', second + 1);

                    if (second > 0)
                    {
                        int red = rest.substring(0, second).toInt();
                        int green = rest.substring(second + 1, third < 0 ? rest.length() : third).toInt();
                        int blue = third < 0 ? 0 : rest.substring(third + 1).toInt();

                        if (red >= 0 && red <= 255 && green >= 0 && green <= 255 && blue >= 0 && blue <= 255)
                        {
                            if (target == "ALL")
                            {
                                sendNeoRgb(NODE_1_ID, static_cast<uint8_t>(red), static_cast<uint8_t>(green), static_cast<uint8_t>(blue));
                                sendNeoRgb(NODE_2_ID, static_cast<uint8_t>(red), static_cast<uint8_t>(green), static_cast<uint8_t>(blue));
                            }
                            else
                            {
                                sendNeoRgb(deviceID, static_cast<uint8_t>(red), static_cast<uint8_t>(green), static_cast<uint8_t>(blue));
                            }
                        }
                        else
                        {
                            Serial.println("ERR RGB_VALUES_OUT_OF_RANGE");
                        }
                    }
                    else
                    {
                        Serial.println("ERR USAGE_NEO_RGB_R_G_B");
                    }
                }
                else
                {
                    sendLedCommand(deviceID, rest);
                }
            }
            else
            {
                Serial.printf("Unknown command: %s\n", command);
            }
        }

        vTaskDelay(pdMS_TO_TICKS(10));
    }
}