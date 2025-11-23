import time
import json
import signal
import paho.mqtt.client as mqtt

from time import sleep

from config import *

def run(env: dict):
    def handle_sigint(signum, frame):
        env["running"] = False

    signal.signal(signal.SIGINT, handle_sigint)
    signal.signal(signal.SIGTERM, handle_sigint)

    client = mqtt.Client("air_humidifier_actuator")

    TOPIC_CMD = "actuator/air_humidifier/command"
    TOPIC_GET = "actuator/air_humidifier/get"
    TOPIC_RESPONSE = "controller/response"

    def on_message(client, userdata, msg):
        topic = msg.topic
        payload = msg.payload.decode()
        if topic == TOPIC_CMD:
            data = json.loads(payload)
            env["ah_power"] = data["power"]
        elif topic == TOPIC_GET:
            payload = {
                "power": env["ah_power"]
            }
            client.publish(TOPIC_RESPONSE, json.dumps(payload), qos=1)

    client.on_message = on_message
    client.connect(BROKER_HOST, BROKER_PORT)
    client.subscribe([(TOPIC_CMD, 2), (TOPIC_GET, 2)])
    client.loop_start()
    try:
        while env["running"]:
            sleep(1)
    finally:
        client.loop_stop()
        client.disconnect()
        print("[AH] Stopped")