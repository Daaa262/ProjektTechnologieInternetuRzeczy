import signal
import time
from math import sin, pi

from config import OUTDOOR_DATA as outdoor

def run(env: dict):
    def handle_sigint(signum, frame):
        env["running"] = False

    signal.signal(signal.SIGINT, handle_sigint)
    signal.signal(signal.SIGTERM, handle_sigint)

    def update_env(update_time, dt):
        env["sun"] = (1 - sin(update_time % outdoor["day_period"] / outdoor["day_period"] * 2 * pi)) / 2

        env["outdoor_temperature"] = outdoor["min_temperature"] + (outdoor["max_temperature"] - outdoor["min_temperature"]) * env["sun"]
        temperature_difference1 = env["outdoor_temperature"] - env["temperature"]
        temperature_difference2 = (env["ac_temperature"] - env["temperature"]) * env["ac_speed"]
        temperature_difference = (temperature_difference1 + temperature_difference2) * 0.1 * dt
        env["temperature"] += temperature_difference

        env["humidity"] += env["pump_power"] * 0.01 * dt
        power = env["ah_power"] - env["ac_speed"]
        if power > 0:
            factor = 1.0 - env["humidity"]
        else:
            factor = env["humidity"]
        change = power * factor * 0.05 * dt
        env["humidity"] = max(0.0, min(1.0, env["humidity"] + change))
    try:
        update_time = time.time()
        while env["running"]:
            dt = time.time() - update_time
            update_time = time.time()

            update_env(update_time, dt)
    finally:
        print("[Environment] Stopped")