import time

import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel
import paho.mqtt.client as mqtt
import json

from config import BROKER_HOST, BROKER_PORT

class ACSettings(BaseModel):
    speed: float
    temperature: float

class AHSettings(BaseModel):
    power: float

class LEDSettings(BaseModel):
    power: float

class PANELSettings(BaseModel):
    power: float

class PUMPSettings(BaseModel):
    power: float

class PlantSettings(BaseModel):
    temperature: float
    humidity: float
    daily_sun: float
    daily_water: float

response_data = {}
TOPIC_REQUEST = "service/command"
TOPIC_RESPONSE = "controller/response"

def create_client():
    def on_message(client, userdata, msg):
        global response_data
        payload = msg.payload.decode()
        response_data = json.loads(payload)

    client = mqtt.Client("controller")
    client.on_message = on_message
    client.connect(BROKER_HOST, BROKER_PORT)
    client.subscribe(TOPIC_RESPONSE, 2)
    client.loop_start()

    return client

client = None

app = FastAPI()

@app.on_event("startup")
def startup_event():
    global client
    client = create_client()

@app.post("/auto/on")
def auto_on():
    client.publish(TOPIC_REQUEST, json.dumps({"action": "set", "target": "auto", "value": True}), qos=2)

@app.post("/auto/off")
def auto_off():
    client.publish(TOPIC_REQUEST, json.dumps({"action": "set", "target": "auto", "value": False}), qos=2)

@app.get("/auto")
def auto():
    global response_data
    response_data = {}

    client.publish(TOPIC_REQUEST, json.dumps({"action": "get", "target": "auto"}), qos=2)

    start = time.time()
    while time.time() - start < 2:
        if response_data != {}:
            return response_data
        time.sleep(0.1)

    return "controller not responding"

@app.post("/ac")
def ac(settings: ACSettings):
    if settings.temperature < 10:
        return "lowest temperature is 10"
    elif settings.temperature > 50:
        return "highest temperature is 50"

    if settings.speed < 0 or settings.speed > 1:
        return "speed must be between 0 and 1"

    client.publish(TOPIC_REQUEST, json.dumps({"action": "set", "target": "ac", "speed": settings.speed, "temperature": settings.temperature}), qos=2)

@app.get("/ac")
def ac():
    global response_data
    response_data = {}

    client.publish(TOPIC_REQUEST, json.dumps({"action": "get", "target": "ac"}), qos=2)

    start = time.time()
    while time.time() - start < 2:
        if response_data != {}:
            return response_data
        time.sleep(0.1)

    return {"controller not responding"}

@app.post("/ah")
def ac(settings: AHSettings):
    if settings.power < 0 or settings.power > 1:
        return "power must be between 0 and 1"

    client.publish(TOPIC_REQUEST, json.dumps({"action": "set", "target": "ah", "power": settings.power}), qos=2)

@app.get("/ah")
def ac():
    global response_data
    response_data = {}

    client.publish(TOPIC_REQUEST, json.dumps({"action": "get", "target": "ah"}), qos=2)

    start = time.time()
    while time.time() - start < 2:
        if response_data != {}:
            return response_data
        time.sleep(0.1)

    return {"controller not responding"}

@app.post("/led")
def ac(settings: LEDSettings):
    if settings.power < 0 or settings.power > 1:
        return "power must be between 0 and 1"

    client.publish(TOPIC_REQUEST, json.dumps({"action": "set", "target": "led", "power": settings.power}), qos=2)

@app.get("/led")
def ac():
    global response_data
    response_data = {}

    client.publish(TOPIC_REQUEST, json.dumps({"action": "get", "target": "led"}), qos=2)

    start = time.time()
    while time.time() - start < 2:
        if response_data != {}:
            return response_data
        time.sleep(0.1)

    return {"controller not responding"}

@app.post("/led")
def ac(settings: PANELSettings):
    if settings.cover < 0 or settings.cover > 1:
        return "cover must be between 0 and 1"

    client.publish(TOPIC_REQUEST, json.dumps({"action": "set", "target": "panel", "cover": settings.cover}), qos=2)

@app.get("/led")
def ac():
    global response_data
    response_data = {}

    client.publish(TOPIC_REQUEST, json.dumps({"action": "get", "target": "panel"}), qos=2)

    start = time.time()
    while time.time() - start < 2:
        if response_data != {}:
            return response_data
        time.sleep(0.1)

    return {"controller not responding"}

@app.post("/pump")
def ac(settings: PUMPSettings):
    if settings.power < 0 or settings.power > 1:
        return "power must be between 0 and 1"

    client.publish(TOPIC_REQUEST, json.dumps({"action": "set", "target": "pump", "power": settings.power}), qos=2)

@app.get("/pump")
def ac():
    global response_data
    response_data = {}

    client.publish(TOPIC_REQUEST, json.dumps({"action": "get", "target": "pump"}), qos=2)

    start = time.time()
    while time.time() - start < 2:
        if response_data != {}:
            return response_data
        time.sleep(0.1)

    return {"controller not responding"}

@app.post("/all")
def all():
    client.publish(TOPIC_REQUEST, json.dumps({"action": "off", "target": "all"}), qos=2)

@app.post("/plant")
def plant(settings: PlantSettings):
    if settings.temperature < 0 or settings.temperature > 50:
        return "temperature must be between 10.0 and 50.0"
    if settings.humidity < 0 or settings.humidity > 1:
        return "humidity must be between 0 and 1"
    if settings.daily_sun < 0 or settings.daily_sun > 1:
        return "daily sun must be between 0 and 1"
    if settings.daily_water < 0 or settings.daily_water > 1:
        return "daily water must be between 0 and 1"

    client.publish(TOPIC_REQUEST, json.dumps({"action": "set", "target": "plant", "temperature": settings.temperature, "humidity": settings.humidity, "daily_sun": settings.daily_sun, "daily_water": settings.daily_water}), qos=2)

def run():
    uvicorn.run("controller:app", host="0.0.0.0", port=8000, reload=False)