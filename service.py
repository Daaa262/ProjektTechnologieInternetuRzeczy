import json
import signal
import time

import paho.mqtt.client as mqtt

from time import sleep

from config import *

def run(env: dict):
    auto = True

    def handle_sigint(signum, frame):
        env["running"] = False

    signal.signal(signal.SIGINT, handle_sigint)
    signal.signal(signal.SIGTERM, handle_sigint)

    client = mqtt.Client("service")

    TOPIC_HUMIDITY_SENSOR_CMD = "sensor/humidity/command"
    TOPIC_HUMIDITY_SENSOR_DATA = "sensor/humidity/data"
    TOPIC_LIGHT_SENSOR_CMD = "sensor/light/command"
    TOPIC_LIGHT_SENSOR_DATA = "sensor/light/data"
    TOPIC_TEMPERATURE_SENSOR_CMD = "sensor/temperature/command"
    TOPIC_TEMPERATURE_SENSOR_DATA = "sensor/temperature/data"

    TOPIC_HUMIDITY_ACTUATOR_CMD = "actuator/air_humidifier/command"
    TOPIC_TEMPERATURE_ACTUATOR_CMD = "actuator/air_conditioner/command"
    TOPIC_PANEL_ACTUATOR_CMD = "actuator/panel/command"
    TOPIC_LIGHT_ACTUATOR_CMD = "actuator/light/command"
    TOPIC_PUMP_ACTUATOR_CMD = "actuator/pump/command"

    TOPIC_HUMIDITY_ACTUATOR_GET = "actuator/air_humidifier/get"
    TOPIC_TEMPERATURE_ACTUATOR_GET = "actuator/air_conditioner/get"
    TOPIC_PANEL_ACTUATOR_GET = "actuator/panel/get"
    TOPIC_LIGHT_ACTUATOR_GET = "actuator/light/get"
    TOPIC_PUMP_ACTUATOR_GET = "actuator/pump/get"

    TOPIC_CMD = "service/command"
    TOPIC_CONTROLLER = "controller/response"

    last_humidity_data = time.time()
    last_light_data = time.time()
    last_temperature_data = time.time()
    humidity = 0.0
    current_sun = 0.0
    total_sun = 0.0
    temperature = 0.0
    current_water = 0.0
    total_water = 0.0

    day_begin = time.time()

    def update_air_humidifier():
        if humidity < PLANT_REQUIREMENTS["humidity"]:
            payload = {
                "power": 1.0
            }
            client.publish(TOPIC_HUMIDITY_ACTUATOR_CMD, json.dumps(payload), qos=2)
        elif humidity > PLANT_REQUIREMENTS["humidity"]:
            payload = {
                "power": 0.0
            }
            client.publish(TOPIC_HUMIDITY_ACTUATOR_CMD, json.dumps(payload), qos=2)

    def update_air_conditioner():
        if temperature < PLANT_REQUIREMENTS["temperature"]:
            payload = {
                "speed": min(1.0, abs(temperature - PLANT_REQUIREMENTS["temperature"]) / 5),
                "temperature": max(50, PLANT_REQUIREMENTS["temperature"] + 15.0)
            }
            client.publish(TOPIC_TEMPERATURE_ACTUATOR_CMD, json.dumps(payload), qos=2)
        elif temperature > PLANT_REQUIREMENTS["temperature"]:
            payload = {
                "speed": min(1.0, abs(temperature - PLANT_REQUIREMENTS["temperature"]) / 5),
                "temperature": min(10, PLANT_REQUIREMENTS["temperature"] - 15.0)
            }
            client.publish(TOPIC_TEMPERATURE_ACTUATOR_CMD, json.dumps(payload), qos=2)

    def update_light():
        if total_sun > PLANT_REQUIREMENTS["daily_sun"]:
            payload = {
                "cover": 1.0
            }
            client.publish(TOPIC_PANEL_ACTUATOR_CMD, json.dumps(payload), qos=2)
            payload = {
                "power": 0.0
            }
            client.publish(TOPIC_LIGHT_ACTUATOR_CMD, json.dumps(payload), qos=2)
        if total_sun < PLANT_REQUIREMENTS["daily_sun"]:
            payload = {
                "cover": 0.0
            }
            client.publish(TOPIC_PANEL_ACTUATOR_CMD, json.dumps(payload), qos=2)

            if current_sun < 0.5:
                payload = {
                    "power": 1.0
                }
                client.publish(TOPIC_LIGHT_ACTUATOR_CMD, json.dumps(payload), qos=2)
            else:
                payload = {
                    "power": 0.0
                }
                client.publish(TOPIC_LIGHT_ACTUATOR_CMD, json.dumps(payload), qos=2)

    def update_pump():
        nonlocal current_water, total_water
        if total_water < PLANT_REQUIREMENTS["daily_water"]:
            current_water = 1.0
            payload = {
                "power": 1.0
            }
            client.publish(TOPIC_PUMP_ACTUATOR_CMD, json.dumps(payload), qos=2)
        else:
            current_water = 0.0
            payload = {
                "power": 0.0
            }
            client.publish(TOPIC_PUMP_ACTUATOR_CMD, json.dumps(payload), qos=2)

    def update_actuators():
        update_air_humidifier()
        update_air_conditioner()
        update_light()
        update_pump()

    last_water_time = time.time()
    def calculate_water():
        nonlocal last_water_time, total_water, current_water
        now = time.time()
        total_water += current_water * (now - last_water_time) / OUTDOOR_DATA["day_period"]
        env["graph_water"]["time"].append(now)
        env["graph_water"]["water"].append(total_water)
        last_water_time = now

    def on_message(client, userdata, msg):
        nonlocal last_humidity_data, last_light_data, last_temperature_data, humidity, current_sun, total_sun, temperature, day_begin, current_water, total_water, auto

        topic = msg.topic
        payload = msg.payload.decode()
        now = time.time()

        if now - day_begin > OUTDOOR_DATA["day_period"]:
            day_begin = now

            env["graph_sun"]["time"][:] = []
            env["graph_sun"]["sun"][:] = []
            env["graph_water"]["time"][:] = []
            env["graph_water"]["water"][:] = []

            total_sun = 0.0
            total_water = 0

        if topic == TOPIC_HUMIDITY_SENSOR_DATA:
            humidity = float(payload)

            env["graph_humidity"]["time"].append(now)
            env["graph_humidity"]["humidity"].append(humidity)

            last_humidity_data = now
        if topic == TOPIC_LIGHT_SENSOR_DATA:
            current_sun = float(payload)
            total_sun += float(payload) * (now - last_light_data) / OUTDOOR_DATA["day_period"]

            env["graph_sun"]["time"].append(now)
            env["graph_sun"]["sun"].append(total_sun)

            last_light_data = now
        if topic == TOPIC_TEMPERATURE_SENSOR_DATA:
            temperature = float(payload)

            env["graph_temperature"]["time"].append(now)
            env["graph_temperature"]["temperature_inside"].append(temperature)
            env["graph_temperature"]["temperature_outside"].append(env["outdoor_temperature"])

            last_temperature_data = now
        if topic == TOPIC_CMD:
            data = json.loads(payload)

            if data["action"] == "get":
                if data["target"] == "auto":
                    client.publish(TOPIC_CONTROLLER, json.dumps({"auto": auto}), qos=2)
                if data["target"] == "ac":
                    client.publish(TOPIC_TEMPERATURE_ACTUATOR_GET, json.dumps(payload), qos=2)
                if data["target"] == "ah":
                    client.publish(TOPIC_HUMIDITY_ACTUATOR_GET, json.dumps(payload), qos=2)
                if data["target"] == "led":
                    client.publish(TOPIC_LIGHT_ACTUATOR_GET, json.dumps(payload), qos=2)
                if data["target"] == "panel":
                    client.publish(TOPIC_PANEL_ACTUATOR_GET, json.dumps(payload), qos=2)
                if data["target"] == "pump":
                    client.publish(TOPIC_PUMP_ACTUATOR_GET, json.dumps(payload), qos=2)
            elif data["action"] == "set":
                if data["target"] == "auto":
                    auto = data["value"]
                if data["target"] == "ac":
                    payload = {
                        "speed": data["speed"],
                        "temperature": data["temperature"]
                    }
                    client.publish(TOPIC_TEMPERATURE_ACTUATOR_CMD, json.dumps(payload), qos=2)
                if data["target"] == "ah":
                    payload = {
                        "power": data["power"]
                    }
                    client.publish(TOPIC_HUMIDITY_ACTUATOR_CMD, json.dumps(payload), qos=2)
                if data["target"] == "led":
                    payload = {
                        "power": data["power"]
                    }
                    client.publish(TOPIC_LIGHT_ACTUATOR_CMD, json.dumps(payload), qos=2)
                if data["target"] == "panel":
                    payload = {
                        "cover": data["cover"]
                    }
                    client.publish(TOPIC_PANEL_ACTUATOR_CMD, json.dumps(payload), qos=2)
                if data["target"] == "pump":
                    current_water = data["power"]
                    payload = {
                        "power": data["power"]
                    }
                    client.publish(TOPIC_PUMP_ACTUATOR_CMD, json.dumps(payload), qos=2)
                if data["target"] == "plant":
                    PLANT_REQUIREMENTS["temperature"] = data["temperature"]
                    PLANT_REQUIREMENTS["humidity"] = data["humidity"]
                    PLANT_REQUIREMENTS["daily_sun"] = data["daily_sun"]
                    PLANT_REQUIREMENTS["daily_water"] = data["daily_water"]
            elif data["action"] == "off" and data["target"] == "all":
                auto = False
                current_water = 0
                payload = {
                    "speed": 0,
                    "temperature": 25
                }
                client.publish(TOPIC_TEMPERATURE_ACTUATOR_CMD, json.dumps(payload), qos=2)
                payload = {
                    "power": 0
                }
                client.publish(TOPIC_HUMIDITY_ACTUATOR_CMD, json.dumps(payload), qos=2)
                payload = {
                    "power": 0
                }
                client.publish(TOPIC_LIGHT_ACTUATOR_CMD, json.dumps(payload), qos=2)
                payload = {
                    "cover": 0
                }
                client.publish(TOPIC_PANEL_ACTUATOR_CMD, json.dumps(payload), qos=2)
                payload = {
                    "power": 0
                }
                client.publish(TOPIC_PUMP_ACTUATOR_CMD, json.dumps(payload), qos=2)

    client.on_message = on_message
    client.connect(BROKER_HOST, BROKER_PORT)
    client.subscribe([(TOPIC_HUMIDITY_SENSOR_DATA, 2), (TOPIC_LIGHT_SENSOR_DATA, 2), (TOPIC_TEMPERATURE_SENSOR_DATA, 2), (TOPIC_CMD, 2)])
    client.loop_start()
    try:
        while env["running"]:
            if time.time() - last_humidity_data > 3:
                client.publish(TOPIC_HUMIDITY_SENSOR_CMD, qos=2)
            if time.time() - last_light_data > 3:
                client.publish(TOPIC_LIGHT_SENSOR_CMD, qos=2)
            if time.time() - last_temperature_data > 3:
                client.publish(TOPIC_TEMPERATURE_SENSOR_CMD, qos=2)

            if auto:
                update_actuators()
            calculate_water()

            sleep(0.5)
    finally:
        client.loop_stop()
        client.disconnect()
        print("[SERVICE] Stopped")