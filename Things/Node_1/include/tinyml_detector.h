#ifndef __TINYML_DETECTOR_H__
#define __TINYML_DETECTOR_H__

#include <Arduino.h>

enum InferenceState : uint8_t
{
    INFERENCE_NONE = 0,
    INFERENCE_NORMAL = 1,
    INFERENCE_ANOMALY = 2
};

struct InferenceResult
{
    uint8_t state;
    float score;
};

bool initAnomalyDetector();
void resetAnomalyWindow();
InferenceResult judgeReading(float temperature, float humidity);

#endif //__TINYML_DETECTOR_H__
