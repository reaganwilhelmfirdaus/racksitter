"""The watching loop: read the laptop, share it, save it, and send alerts."""

import time
from datetime import datetime

import heat_alarm
import laptop_settings
import laptop_temperature
import mqtt_link
import phone_alert
import reading_log


def find_problems(server_temperature, too_hot, room, board_silent_seconds):
    """Return a dict with the text of every problem that exists right now.

    board_silent_seconds is None if the board has not reported since the program started.
    """
    problems = {}
    if too_hot:
        problems["server hot"] = f"The server is too hot: {server_temperature:.1f} C"
    if room and room["temperature"] is None:
        problems["sensor broken"] = "The room temperature sensor is broken. Please check the AC"
    if board_silent_seconds is not None:
        if board_silent_seconds > laptop_settings.BOARD_SILENT_SECONDS:
            problems["board silent"] = "The board stopped reporting. Nothing may be controlling the AC"
    return problems


def alert_new_problems(problems, already_alerted):
    """Send one alert per new problem. Return the list of problems people know about now."""
    known = []
    for name, text in problems.items():
        if name in already_alerted or phone_alert.send_alert(text):
            known.append(name)
    return known                       # a solved problem is not in the list, so it can alert again


def describe(value, unit):
    """Return a number with its unit, or "--" if there is no value."""
    if value is None:
        return "--"
    return f"{value:.1f} {unit}"


def make_status_line(moment, server_temperature, too_hot, room):
    """Return one line of text for the terminal."""
    server_text = describe(server_temperature, "C")
    if too_hot:
        server_text += " TOO HOT"
    if not room:
        room_text = "no report from the board"
    elif room["mode"] == "people":
        room_text = f"{describe(room['temperature'], 'C')} | AC controlled by people"
    else:
        ac_text = "on" if room["ac_on"] else "off"
        room_text = f"{describe(room['temperature'], 'C')} | AC {ac_text}"
    return f"{moment:%H:%M:%S} | server {server_text} | room {room_text}"


def watch(hot_limit):
    """Watch until Ctrl+C is pressed. hot_limit is the chip temperature that starts the alarm."""
    print(f"Watching. The alarm starts at {hot_limit:.1f} C. Press Ctrl+C to stop.\n")
    recent_temperatures = []
    server_temperature = None
    too_hot = False
    already_alerted = []
    client = mqtt_link.start()

    try:
        while True:
            new_temperature = laptop_temperature.read_laptop_temperature()
            if new_temperature is not None:
                server_temperature = new_temperature
                recent_temperatures.append(new_temperature)
                recent_temperatures = recent_temperatures[-laptop_settings.HOT_READINGS_NEEDED:]
                too_hot = heat_alarm.is_too_hot(recent_temperatures, hot_limit, too_hot)
                mqtt_link.publish_server(client, new_temperature, too_hot)

            room = mqtt_link.current_room()
            moment = datetime.now()
            print(make_status_line(moment, new_temperature, too_hot, room))
            row = reading_log.make_row(moment, new_temperature, room)
            reading_log.save_row(laptop_settings.LOG_FOLDER, moment, row)

            silent_seconds = mqtt_link.seconds_since_report()
            problems = find_problems(server_temperature, too_hot, room, silent_seconds)
            already_alerted = alert_new_problems(problems, already_alerted)

            time.sleep(laptop_settings.READING_EVERY_SECONDS)
    except KeyboardInterrupt:
        print("\nStopped watching.")
    finally:
        mqtt_link.stop(client)
