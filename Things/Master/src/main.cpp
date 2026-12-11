#include <Arduino.h>
#include "global.h"
#include "task_esp_now.h"
#include "task_serial.h"
#include "task_webserver.h"

void setup()
{
    // put your setup code here, to run once:
    Serial.begin(115200);

    unsigned long serialWaitStart = millis();
    while (!Serial && millis() - serialWaitStart < 3000)
    {
        delay(10);
    }

    initLED();

    const bool webReady = initAccessPoint();
    if (!webReady)
    {
        Serial.println("Initialize web access point failed");
    }

    if (!initESPNow())
    {
        Serial.println("Initialize ESP Now failed");
        return;
    }
    else
    {
        Serial.println("Initialize ESP Now successfully");
    }

    xTaskCreate(task_serial, "task serial", 4096, nullptr, 20, nullptr);
    if (webReady)
    {
        xTaskCreate(task_webserver, "task webserver", 8192, nullptr, 5, nullptr);
    }

    Serial.printf("%lu is ready !!!\n", static_cast<unsigned long>(DEVICE_ID));
}

void loop()
{
    // put your main code here, to run repeatedly:
    delay(10);
}
