import RPi.GPIO as GPIO
import time
from collections import deque
from statistics import median

GPIO.setmode(GPIO.BCM)

# 센서 설정
sensors = {
    "front":      {"trig": 4,  "echo": 5},
    "left":       {"trig": 6,  "echo": 27},
    "right":      {"trig": 12, "echo": 13},
    "down_left":  {"trig": 16, "echo": 17},
    "down_right": {"trig": 20, "echo": 21}
}

# GPIO 초기화
for sensor in sensors.values():
    GPIO.setup(sensor["trig"], GPIO.OUT)
    GPIO.setup(sensor["echo"], GPIO.IN)
    GPIO.output(sensor["trig"], False)

# 최근 5개 측정값 저장
buffers = {
    name: deque(maxlen=5)
    for name in sensors.keys()
}

time.sleep(2)

def measure_distance(trig, echo):
    GPIO.output(trig, True)
    time.sleep(0.00001)
    GPIO.output(trig, False)

    timeout = time.time() + 0.03

    while GPIO.input(echo) == 0:
        pulse_start = time.time()
        if time.time() > timeout:
            return None

    while GPIO.input(echo) == 1:
        pulse_end = time.time()
        if time.time() > timeout:
            return None

    pulse_duration = pulse_end - pulse_start

    distance = pulse_duration * 17150
    return round(distance, 2)

def get_filtered_distance(sensor_name):
    trig = sensors[sensor_name]["trig"]
    echo = sensors[sensor_name]["echo"]

    dist = measure_distance(trig, echo)

    if dist is None:
        return None

    buffers[sensor_name].append(dist)

    return median(buffers[sensor_name])

try:
    while True:

        for name in sensors.keys():

            filtered = get_filtered_distance(name)

            if filtered is not None:
                print(f"{name}: {filtered:.1f} cm")

        print("----------------------")

        time.sleep(0.1)

except KeyboardInterrupt:
    GPIO.cleanup()
