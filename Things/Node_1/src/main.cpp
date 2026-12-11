#include <Arduino.h>
#include "global.h"
#include "task_dht20.h"
#include "task_esp_now.h"
#include "tinyml_detector.h"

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

    if (!dht20.init())
    {
        Serial.println("Initialize DHT20 failed");
        return;
    }
    else
    {
        Serial.println("Initialize DHT20 successfully");
    }
    
    if (!initAnomalyDetector())
    {
        Serial.println("Initialize TinyML failed, sending readings without a verdict");
    }
    else
    {
        Serial.println("Initialize TinyML successfully");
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

    xTaskCreate(task_read_dht20, "task read DHT20", 4096, &dht20, 20, nullptr);
    xTaskCreate(task_publish_telemetry, "task publish telemetry", 8192, nullptr, 10, nullptr);

    Serial.printf("%lu is ready !!!\n", static_cast<unsigned long>(DEVICE_ID));
}

void loop()
{
    // put your main code here, to run repeatedly:
    delay(10);
}
