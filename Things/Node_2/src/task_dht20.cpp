#include "task_dht20.h"
#include "global.h"

SemaphoreHandle_t readingMutex = nullptr;
DHT20Data latestData = {0.0f, 0.0f, false};

constexpr DHT20Data DUMMY_DHT20_DATA[] = {
    {26.50f, 65.10f, false},
    {26.62f, 64.95f, false},
    {26.75f, 64.80f, false},
    {26.80f, 64.60f, false},
    {48.50f, 22.10f, true},  // Temperature spike
    {26.85f, 64.50f, false},
    {26.90f, 64.35f, false},
    {27.05f, 64.10f, false},
    {27.10f, 63.90f, false},
    {26.95f, 98.80f, true},  // Humidity surge
    {27.15f, 63.80f, false},
    {27.20f, 63.70f, false},
    {27.10f, 63.85f, false},
    {27.00f, 64.00f, false},
    {5.20f,  12.40f, true}   // Sensor drop/fault
};

constexpr size_t DUMMY_DHT20_COUNT = sizeof(DUMMY_DHT20_DATA) / sizeof(DUMMY_DHT20_DATA[0]);

DHT20Sensor::DHT20Sensor() {}

bool DHT20Sensor::init()
{
    if (readingMutex == nullptr)
    {
        readingMutex = xSemaphoreCreateMutex();
    }
    
    return true;
}

bool DHT20Sensor::isConnected()
{
    return true;
}

DHT20Data DHT20Sensor::read()
{
    static size_t idx = 0;

    DHT20Data data = {DUMMY_DHT20_DATA[idx].temperature, DUMMY_DHT20_DATA[idx].humidity, true};
    idx = (idx + 1) % DUMMY_DHT20_COUNT;

    return data;
}

DHT20Data DHT20Sensor::getLatest()
{
    DHT20Data data = {0.0f, 0.0f, false};

    if (readingMutex == nullptr)
    {
        return data;
    }

    if (xSemaphoreTake(readingMutex, pdMS_TO_TICKS(100)) == pdTRUE)
    {
        data = latestData;
        xSemaphoreGive(readingMutex);
    }

    return data;
}

void task_read_dht20(void *pvParameters)
{
    DHT20Sensor *sensor = static_cast<DHT20Sensor *>(pvParameters);
    bool wasConnected = false;

    while (1)
    {
        if (!sensor->isConnected())
        {
            if (wasConnected)
            {
                Serial.println("DHT20 disconnected");
            }
            wasConnected = false;

            if (readingMutex != nullptr && xSemaphoreTake(readingMutex, pdMS_TO_TICKS(100)) == pdTRUE)
            {
                latestData = {0.0f, 0.0f, false};
                xSemaphoreGive(readingMutex);
            }

            vTaskDelay(pdMS_TO_TICKS(3000));
            continue;
        }

        if (!wasConnected)
        {
            Serial.println("DHT20 connected");
            wasConnected = true;
        }

        DHT20Data data = sensor->read();

        if (readingMutex != nullptr && xSemaphoreTake(readingMutex, pdMS_TO_TICKS(100)) == pdTRUE)
        {
            latestData = data;
            xSemaphoreGive(readingMutex);
        }

        vTaskDelay(pdMS_TO_TICKS(TASK_DHT20_INTERVAL_MS));
    }
}