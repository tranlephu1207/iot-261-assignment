#ifndef __TASK_DHT20_H__
#define __TASK_DHT20_H__

#include <Arduino.h>
#include <DHT20.h>

struct DHT20Data
{
    float temperature;
    float humidity;
    bool isValid;
};

class DHT20Sensor
{
private:
    DHT20 _sensor;
    
public:
    DHT20Sensor();

    bool init();
    bool isConnected();

    DHT20Data read();
    DHT20Data getLatest();
};

void task_read_dht20(void *pvParameters);

#endif //__TASK_DHT20_H__