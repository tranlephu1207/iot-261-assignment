#ifndef __TASK_DHT20_H__
#define __TASK_DHT20_H__

#include <Arduino.h>

struct DHT20Data
{
    float temperature;
    float humidity;
    bool isValid;
};

class DHT20Sensor
{   
public:
    DHT20Sensor();

    bool init();
    bool isConnected();

    DHT20Data read();
    DHT20Data getLatest();
};

void task_read_dht20(void *pvParameters);

#endif //__TASK_DHT20_H__