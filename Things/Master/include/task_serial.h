#ifndef __TASK_SERIAL_H__
#define __TASK_SERIAL_H__

#include <Arduino.h>

bool sendLedCommand(uint32_t deviceID, const String &action);
void task_serial(void *pvParameters);

#endif //__TASK_SERIAL_H__