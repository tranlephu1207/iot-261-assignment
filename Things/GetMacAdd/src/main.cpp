#include <Arduino.h>
#include <WiFi.h>

void printMacAddress()
{
    WiFi.mode(WIFI_STA);
    delay(100);

    Serial.println("================================");
    Serial.println("       YOLOUNO MAC ADDRESS");
    Serial.println("================================");
    Serial.println("WiFi Mode   : WIFI_STA");
    Serial.print("MAC Address : ");
    Serial.println(WiFi.macAddress());
    Serial.println("================================");
}

void setup()
{
    Serial.begin(115200);
    while (!Serial)
    {
        delay(10);
    }

    printMacAddress();
}

void loop()
{
    delay(5000);
    printMacAddress();
}
