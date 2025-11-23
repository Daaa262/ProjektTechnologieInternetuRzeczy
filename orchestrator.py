import signal
from multiprocessing import Process, Manager

from artificial_environment import run as artificial_environment_run
from graph import run as graph_run
from service import run as service_run

from actuators.air_conditioner import run as air_conditioner_run
from actuators.air_humidifier import run as air_humidifier_run
from actuators.light import run as light_run
from actuators.panel import run as panel_run
from actuators.pump import run as pump_run

from sensors.light import run as light_sensor_run
from sensors.humidity import run as humidity_sensor_run
from sensors.temperature import run as temperature_sensor_run

from controller import run as controller_run

from config import INITIAL_STATE

procs = []
running = True

def handle_sigint(signum, frame):
    global running
    running = False

signal.signal(signal.SIGINT, handle_sigint)
signal.signal(signal.SIGTERM, handle_sigint)

def run():
    global running
    manager = Manager()
    env = manager.dict()
    env.update(INITIAL_STATE)

    env["graph_temperature"] = manager.dict()
    env["graph_temperature"]["time"] = manager.list()
    env["graph_temperature"]["temperature_inside"] = manager.list()
    env["graph_temperature"]["temperature_outside"] = manager.list()

    env["graph_humidity"] = manager.dict()
    env["graph_humidity"]["time"] = manager.list()
    env["graph_humidity"]["humidity"] = manager.list()

    env["graph_sun"] = manager.dict()
    env["graph_sun"]["time"] = manager.list()
    env["graph_sun"]["sun"] = manager.list()

    env["graph_water"] = manager.dict()
    env["graph_water"]["time"] = manager.list()
    env["graph_water"]["water"] = manager.list()

    artificial_environment = Process(target=artificial_environment_run, args=(env,))
    service = Process(target=service_run, args=(env,))
    graph = Process(target=graph_run, args=(env,))

    air_conditioner = Process(target=air_conditioner_run, args=(env,))
    air_humidifier = Process(target=air_humidifier_run, args=(env,))
    light = Process(target=light_run, args=(env,))
    panel = Process(target=panel_run, args=(env,))
    pump = Process(target=pump_run, args=(env,))

    light_sensor = Process(target=light_sensor_run, args=(env,))
    humidity_sensor = Process(target=humidity_sensor_run, args=(env,))
    temperature_sensor = Process(target=temperature_sensor_run, args=(env,))

    artificial_environment.start()
    service.start()
    graph.start()

    air_conditioner.start()
    air_humidifier.start()
    light.start()
    panel.start()
    pump.start()

    light_sensor.start()
    humidity_sensor.start()
    temperature_sensor.start()

    controller = Process(target=controller_run)
    controller.start()

    artificial_environment.join()
    service.join()
    graph.join()

    air_conditioner.join()
    air_humidifier.join()
    light.join()
    panel.join()
    pump.join()

    light_sensor.join()
    humidity_sensor.join()
    temperature_sensor.join()

    controller.join()

if __name__ == "__main__":
    run()
