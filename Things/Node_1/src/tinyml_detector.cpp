#include "tinyml_detector.h"
#include "anomaly_model.h"

#include <algorithm>
#include <Chirale_TensorFlowLite.h>
#include "tensorflow/lite/micro/micro_interpreter.h"
#include "tensorflow/lite/micro/micro_mutable_op_resolver.h"
#include "tensorflow/lite/schema/schema_generated.h"

namespace
{
constexpr int TENSOR_ARENA_SIZE = 8 * 1024;
constexpr float SELF_TEST_TOLERANCE = 1e-3f;
// The gateway trains on readings printed with one decimal, so the node rounds the same way.
constexpr float READING_STEPS_PER_UNIT = 10.0f;

alignas(16) uint8_t tensorArena[TENSOR_ARENA_SIZE];
tflite::MicroInterpreter *interpreter = nullptr;

float temperatures[ANOMALY_WINDOW_SIZE];
float humidities[ANOMALY_WINDOW_SIZE];
int readingsHeld = 0;

float roundToStep(float value)
{
    return roundf(value * READING_STEPS_PER_UNIT) / READING_STEPS_PER_UNIT;
}

float medianOf(const float *values)
{
    float sorted[ANOMALY_WINDOW_SIZE];
    std::copy(values, values + ANOMALY_WINDOW_SIZE, sorted);
    std::sort(sorted, sorted + ANOMALY_WINDOW_SIZE);

    const int middle = ANOMALY_WINDOW_SIZE / 2;
    if (ANOMALY_WINDOW_SIZE % 2 == 1)
    {
        return sorted[middle];
    }
    return (sorted[middle - 1] + sorted[middle]) * 0.5f;
}

bool reconstructionError(const float *features, float &error)
{
    TfLiteTensor *input = interpreter->input(0);
    std::copy(features, features + ANOMALY_FEATURE_COUNT, input->data.f);

    if (interpreter->Invoke() != kTfLiteOk)
    {
        return false;
    }

    const float *rebuilt = interpreter->output(0)->data.f;
    float sum = 0.0f;
    for (int i = 0; i < ANOMALY_FEATURE_COUNT; i++)
    {
        const float difference = features[i] - rebuilt[i];
        sum += difference * difference;
    }
    error = sum / ANOMALY_FEATURE_COUNT;
    return true;
}

bool runSelfTest()
{
    float error = 0.0f;
    const uint32_t startedUs = micros();
    const bool invoked = reconstructionError(ANOMALY_SELF_TEST_INPUT, error);
    const uint32_t elapsedUs = micros() - startedUs;

    const bool passed = invoked && fabsf(error - ANOMALY_SELF_TEST_ERROR) <= SELF_TEST_TOLERANCE;
    Serial.printf("TINYML SELF-TEST expected: %.6f, got: %.6f, inference: %lu us, %s\n",
        ANOMALY_SELF_TEST_ERROR, error, static_cast<unsigned long>(elapsedUs), passed ? "PASS" : "FAIL");
    return passed;
}
}

bool initAnomalyDetector()
{
    const tflite::Model *model = tflite::GetModel(ANOMALY_MODEL);
    if (model->version() != TFLITE_SCHEMA_VERSION)
    {
        Serial.printf("TINYML model schema %lu, runtime expects %d\n",
            static_cast<unsigned long>(model->version()), TFLITE_SCHEMA_VERSION);
        return false;
    }

    static tflite::MicroMutableOpResolver<2> resolver;
    resolver.AddFullyConnected();
    resolver.AddTanh();

    static tflite::MicroInterpreter staticInterpreter(model, resolver, tensorArena, TENSOR_ARENA_SIZE);
    if (staticInterpreter.AllocateTensors() != kTfLiteOk)
    {
        Serial.println("TINYML AllocateTensors failed");
        return false;
    }
    interpreter = &staticInterpreter;

    Serial.printf("TINYML model: %u bytes, arena used: %u of %d bytes\n",
        ANOMALY_MODEL_SIZE, static_cast<unsigned>(staticInterpreter.arena_used_bytes()), TENSOR_ARENA_SIZE);
    if (!runSelfTest())
    {
        interpreter = nullptr;
        return false;
    }
    return true;
}

void resetAnomalyWindow()
{
    readingsHeld = 0;
}

InferenceResult judgeReading(float temperature, float humidity)
{
    InferenceResult result = {INFERENCE_NONE, 0.0f};
    if (interpreter == nullptr)
    {
        return result;
    }

    if (readingsHeld == ANOMALY_WINDOW_SIZE)
    {
        std::copy(temperatures + 1, temperatures + ANOMALY_WINDOW_SIZE, temperatures);
        std::copy(humidities + 1, humidities + ANOMALY_WINDOW_SIZE, humidities);
        readingsHeld--;
    }
    temperatures[readingsHeld] = roundToStep(temperature);
    humidities[readingsHeld] = roundToStep(humidity);
    readingsHeld++;

    if (readingsHeld < ANOMALY_WINDOW_SIZE)
    {
        return result;
    }

    const float temperatureMedian = medianOf(temperatures);
    const float humidityMedian = medianOf(humidities);
    float features[ANOMALY_FEATURE_COUNT];
    for (int i = 0; i < ANOMALY_WINDOW_SIZE; i++)
    {
        features[2 * i] = (temperatures[i] - temperatureMedian) / ANOMALY_TEMPERATURE_SCALE;
        features[2 * i + 1] = (humidities[i] - humidityMedian) / ANOMALY_HUMIDITY_SCALE;
    }

    float error = 0.0f;
    if (!reconstructionError(features, error))
    {
        return result;
    }

    result.score = error / ANOMALY_ERROR_THRESHOLD;
    result.state = result.score > 1.0f ? INFERENCE_ANOMALY : INFERENCE_NORMAL;
    return result;
}
