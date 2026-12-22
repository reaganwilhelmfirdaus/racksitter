"""Test each part alone. Run this once after wiring, before main.py.

If something is wrong here, the problem is the wiring and not the program.
"""

import time

import button
import lights
import room_sensors
import sounds


def test_lights():
    """Show every colour that the program uses."""
    print("\n1. Heat LED: green, then yellow, then red")
    for temperature in range(45, 81):
        lights.show_server_heat(temperature)
        time.sleep(0.1)
    lights.show_server_heat(None)

    print("2. AC LED: blue for 2 seconds, pink for 2 seconds, then dim red")
    lights.show_ac("auto", True)
    time.sleep(2)
    lights.show_ac("people", False)
    time.sleep(2)
    lights.show_ac("auto", False)


def test_sounds():
    """Play the four sounds with a pause between them."""
    sound_list = [
        ("AC on, going up", sounds.AC_ON_SOUND),
        ("AC off, going down", sounds.AC_OFF_SOUND),
        ("Server hot, fast and high", sounds.HOT_SOUND),
        ("Warning, slow and low", sounds.WARNING_SOUND),
    ]
    for name, notes in sound_list:
        print("3. Sound:", name)
        sounds.play(notes)
        time.sleep(1)


def test_sensors_and_button():
    """Print the sensors for 20 seconds. Cover the light sensor and press BOOT meanwhile."""
    print("4. Sensors for 20 seconds. Cover the light sensor, and press BOOT")
    for _ in range(10):
        temperature, humidity = room_sensors.read_temperature_and_humidity()
        light = room_sensors.read_light_percent()
        print("room:", temperature, "C  humidity:", humidity, "%  light:", light, "%")
        if button.was_pressed():
            print("BOOT was pressed")
        time.sleep(2)


if __name__ == "__main__":
    test_lights()
    test_sounds()
    test_sensors_and_button()
    print("\nTest finished")
