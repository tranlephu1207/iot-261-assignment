#include "global.h"

bool singleLedOn = false;
bool neoLedOn = false;
uint8_t neoRed = 0;
uint8_t neoGreen = 0;
uint8_t neoBlue = 255;
Adafruit_NeoPixel neoLed(1, NEO_LED_PIN, NEO_GRB + NEO_KHZ800);

uint8_t masterMac[] = {0xF0, 0xF5, 0xBD, 0x46, 0x37, 0xEC};
uint32_t sequence = 0;

DHT20Sensor dht20;

void initLED()
{
    pinMode(SINGLE_LED_PIN, OUTPUT);
    digitalWrite(SINGLE_LED_PIN, LOW);

    neoLed.begin();
    neoLed.setBrightness(64);
    neoLed.clear();
    neoLed.show();
}

void updateLED(bool _singleLedOn, bool _neoLedOn, uint8_t _neoRed, uint8_t _neoGreen, uint8_t _neoBlue)
{
    singleLedOn = _singleLedOn;
    neoLedOn = _neoLedOn;
    neoRed = _neoRed;
    neoGreen = _neoGreen;
    neoBlue = _neoBlue;

    digitalWrite(SINGLE_LED_PIN, singleLedOn ? HIGH : LOW);

    if (neoLedOn) neoLed.setPixelColor(0, neoLed.Color(neoRed, neoGreen, neoBlue));
    else neoLed.setPixelColor(0, 0);
    neoLed.show();
}