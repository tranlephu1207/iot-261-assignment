#include "task_dht20.h"
#include "global.h"

constexpr uint8_t DHT20_SDA_PIN = 11;
constexpr uint8_t DHT20_SCL_PIN = 12;

SemaphoreHandle_t readingMutex = nullptr;
DHT20Data latestData = {0.0f, 0.0f, false};

DHT20Sensor::DHT20Sensor() : _sensor(&Wire) {}

bool DHT20Sensor::init()
{
    Wire.begin(DHT20_SDA_PIN, DHT20_SCL_PIN);
    Wire.setClock(100000);
    delay(200);

    if (readingMutex == nullptr)
    {
        readingMutex = xSemaphoreCreateMutex();
    }

    Serial.println("Scanning I2C...");
    bool dht20Found = false;

    for (uint8_t address = 1; address < 127; address++)
    {
        Wire.beginTransmission(address);
        uint8_t error = Wire.endTransmission();

        if (error == 0)
        {
            Serial.printf("Found 0x%02X\n", address);
            if (address == 0x38)
            {
                dht20Found = true;
            }
        }
    }

    if (!dht20Found)
    {
        Serial.println("DHT20 address 0x38 not found");
        return false;
    }

    bool initialized = _sensor.begin();
    return initialized && _sensor.isConnected();
}

bool DHT20Sensor::isConnected()
{
    return _sensor.isConnected();
}

DHT20Data DHT20Sensor::read()
{
    DHT20Data data = {0.0f, 0.0f, false};

    int status = _sensor.read();
    if (status == DHT20_OK)
    {
        data.temperature = _sensor.getTemperature();
        data.humidity = _sensor.getHumidity();
        data.isValid = !isnan(data.temperature) && !isnan(data.humidity);
    }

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