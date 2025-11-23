from math import ceil, floor

import matplotlib.pyplot as plt

from config import OUTDOOR_DATA

x_data = []
temp_data = []
sun_data = []
humidity_data = []

def run(env: dict):
    plt.ion()
    fig, (ax1, ax2, ax3, ax4) = plt.subplots(4, 1, figsize=(10, 8))

    line_temperature_inside, = ax1.plot([], [], label="Temperature (inside)", color="green")
    line_temperature_outside, = ax1.plot([], [], label="Temperature (outside)", color="red")
    ax1.set_ylabel("°C")
    ax1.legend()

    line_humidity, = ax2.plot([], [], label="Humidity", color="turquoise")
    ax2.set_ylabel("Humidity")
    ax2.set_xlabel("Time (s)")
    ax2.legend()
    ax2.set_ylim(0, 1)

    line_sun, = ax3.plot([], [], label="Sunlight", color="orange")
    ax3.set_ylabel("Sunlight")
    ax3.set_xlabel("Time (s)")
    ax3.legend()
    ax3.set_ylim(0, 1)

    line_water, = ax4.plot([], [], label="Water", color="blue")
    ax4.set_ylabel("Water")
    ax4.set_xlabel("Time (s)")
    ax4.legend()
    ax4.set_ylim(0, 1)

    while env["running"]:
        length = min(len(env["graph_temperature"]["time"]), len(env["graph_temperature"]["temperature_inside"]), len(env["graph_temperature"]["temperature_outside"]))

        line_temperature_inside.set_xdata(env["graph_temperature"]["time"][:length])
        line_temperature_inside.set_ydata(env["graph_temperature"]["temperature_inside"][:length])
        line_temperature_outside.set_xdata(env["graph_temperature"]["time"][:length])
        line_temperature_outside.set_ydata(env["graph_temperature"]["temperature_outside"][:length])
        ax1.relim()
        ax1.autoscale_view()

        length = min(len(env["graph_humidity"]["time"]), len(env["graph_humidity"]["humidity"]))

        line_humidity.set_xdata(env["graph_humidity"]["time"][:length])
        line_humidity.set_ydata(env["graph_humidity"]["humidity"][:length])
        ax2.relim()
        ax2.autoscale_view()

        length = min(len(env["graph_sun"]["time"]), len(env["graph_sun"]["sun"]))

        line_sun.set_xdata(env["graph_sun"]["time"][:length])
        line_sun.set_ydata(env["graph_sun"]["sun"][:length])

        if len(env["graph_sun"]["time"]) != 0:
            ax3.set_xlim(env["graph_sun"]["time"][0], floor(OUTDOOR_DATA["day_period"]) + env["graph_sun"]["time"][0])
        ax3.autoscale_view(scalex=False, scaley=False)

        length = min(len(env["graph_water"]["time"]), len(env["graph_water"]["water"]))

        line_water.set_xdata(env["graph_water"]["time"][:length])
        line_water.set_ydata(env["graph_water"]["water"][:length])

        if len(env["graph_water"]["time"]) != 0:
            ax4.set_xlim(env["graph_water"]["time"][0], floor(OUTDOOR_DATA["day_period"]) + env["graph_water"]["time"][0])
        ax4.autoscale_view(scalex=False, scaley=False)

        fig.canvas.draw()
        fig.canvas.flush_events()