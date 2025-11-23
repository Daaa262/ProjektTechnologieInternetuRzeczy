import signal
import paho.mqtt.client as mqtt

from time import sleep

from config import *

def run(env: dict):
    def handle_sigint(signum, frame):
        env["running"] = False

    signal.signal(signal.SIGINT, handle_sigint)
    signal.signal(signal.SIGTERM, handle_sigint)

    client = mqtt.Client("light_sensor")

    TOPIC_CMD = "sensor/light/command"
    TOPIC_DATA = "sensor/light/data"

    def calculate_light():
        return env["sun"] * (1 - env["panel_cover"]) + env["light_power"]

    def on_message(client, userdata, msg):
        topic = msg.topic
        if topic == TOPIC_CMD:
            client.publish(TOPIC_DATA, calculate_light(), qos=2)

    client.on_message = on_message
    client.connect(BROKER_HOST, BROKER_PORT)
    client.subscribe([(TOPIC_CMD, 2)])
    client.loop_start()
    try:
        while env["running"]:
            client.publish(TOPIC_DATA, calculate_light(), qos=0)
            sleep(0.2)
    finally:
        client.loop_stop()
        client.disconnect()
        print("[LIGHT_SENSOR] Stopped")