BROKER_HOST = "127.0.0.1"
BROKER_PORT = 1883

INITIAL_STATE = {
    "running": True,

    "sun": 0.0,
    "outdoor_temperature": 25.0,

    "temperature": 30.0,
    "humidity": 0.5,

    "ac_speed": 0.0,
    "ac_temperature": 30.0,
    "ah_power": 0.0,
    "light_power": 0.0,
    "panel_cover": 0.0,
    "pump_power": 0.0
}

PLANT_REQUIREMENTS = {
    "temperature": 28.0,
    "humidity": 0.7,
    "daily_sun": 0.4,
    "daily_water": 0.3
}

OUTDOOR_DATA = {
    "day_period": 10.0,
    "max_temperature": 32.0,
    "min_temperature": 18.0
}