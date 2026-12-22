"""RackSitter on the ESP32: read the room, decide about the air conditioner, act, report.

The board makes the decision itself. If the WiFi, the broker or the laptop fails, the servers
are still cooled.
"""

import sys
import time

import machine

import ac_rules
import board_settings
import button
import lights
import messages
import network_link
import restart_guard
import room_sensors
import sounds


def make_start_state(now):
    """Return the dict that holds everything the board knows. It starts in automatic mode."""
    return {
        "mode": "auto",                # "auto" or "people"
        "ac_on": False,
        "last_switch_time": now,       # after a power cut the compressor must rest as well
        "on_limit": board_settings.DEFAULT_ON_LIMIT,
        "off_limit": board_settings.DEFAULT_OFF_LIMIT,
        "temperature": None,
        "humidity": None,
        "light": None,
        "bad_readings": 0,             # how many DHT11 readings failed in a row
        "dark_since": None,
        "server": None,                # the laptop's last message, or None if it is silent
        "server_time": now,
        "muted": False,
        "next_hot_sound_time": now,
    }


# ---------- Reading ----------

def sensor_is_broken(state):
    """Return True after several failed DHT11 readings in a row."""
    return state["bad_readings"] >= board_settings.BAD_READINGS_ALLOWED


def read_room(state, now):
    """Read all room sensors into the state."""
    state["light"] = room_sensors.read_light_percent()
    state["dark_since"] = ac_rules.update_dark_since(state["dark_since"], state["light"], now)

    temperature, humidity = room_sensors.read_temperature_and_humidity()
    if temperature is not None:
        state["temperature"] = temperature
        state["humidity"] = humidity
        state["bad_readings"] = 0
        return

    was_broken = sensor_is_broken(state)
    state["bad_readings"] += 1
    if sensor_is_broken(state) and not was_broken:
        print("The room sensor is broken")
        state["temperature"] = None    # an old temperature must not look like a current one
        state["humidity"] = None
        sounds.play(sounds.WARNING_SOUND)


def room_is_known(state):
    """Return False only while the board still waits for its very first reading."""
    return state["temperature"] is not None or sensor_is_broken(state)


# ---------- Commands from people ----------

def set_mode(state, mode):
    """Change between "auto" and "people"."""
    if mode != state["mode"]:
        print("Mode:", mode)
    state["mode"] = mode
    state["dark_since"] = None         # count the dark time from now on


def server_is_hot(state):
    """Return True if the laptop reported that it is too hot."""
    return state["server"] is not None and state["server"]["too_hot"]


def handle_button(state):
    """BOOT stops the hot sound. If there is no hot sound, it changes the mode."""
    if server_is_hot(state) and not state["muted"]:
        state["muted"] = True
        print("Hot sound muted")
    elif state["mode"] == "auto":
        set_mode(state, "people")
    else:
        set_mode(state, "auto")


def handle_message(state, topic, text, now):
    """Use one MQTT message, or ignore it if its content makes no sense."""
    if topic == board_settings.SERVER_TOPIC:
        server = messages.read_server_message(text)
        if server is not None:
            state["server"] = server
            state["server_time"] = now
            return

    elif topic == board_settings.LIMITS_TOPIC:
        limits = messages.read_limits_message(text)
        if limits is not None:
            state["on_limit"] = limits["on"]
            state["off_limit"] = limits["off"]
            print("New limits:", limits)
            return

    elif topic == board_settings.MODE_TOPIC:
        mode = messages.read_mode_message(text)
        if mode is not None:
            set_mode(state, mode)
            return

    print("Refused a message:", topic, text)


# ---------- Deciding and acting ----------

def control_ac(state, now):
    """Switch the AC if the rules say so. In people mode it is never touched."""
    if state["mode"] == "people":
        if ac_rules.everybody_left(state["dark_since"], now):
            print("Dark for a long time, everybody left")
            set_mode(state, "auto")
        else:
            return

    ac_should_be_on = ac_rules.decide_ac(
        state["ac_on"],
        state["temperature"],
        state["on_limit"],
        state["off_limit"],
        now - state["last_switch_time"],
    )
    if ac_should_be_on == state["ac_on"]:
        return

    state["ac_on"] = ac_should_be_on
    state["last_switch_time"] = now
    lights.show_ac(state["mode"], state["ac_on"])      # light first, the sound takes a moment
    if ac_should_be_on:
        print("AC on")
        sounds.play(sounds.AC_ON_SOUND)
    else:
        print("AC off")
        sounds.play(sounds.AC_OFF_SOUND)


def watch_server(state, now):
    """Warn when the server is too hot or has stopped reporting."""
    silent_seconds = now - state["server_time"]
    if state["server"] is not None and silent_seconds > board_settings.SERVER_SILENT_SECONDS:
        print("The server stopped reporting")
        state["server"] = None
        sounds.play(sounds.WARNING_SOUND)

    if not server_is_hot(state):
        state["muted"] = False         # the next time it gets hot, the sound must work again
        state["next_hot_sound_time"] = now
    elif not state["muted"] and now >= state["next_hot_sound_time"]:
        sounds.play(sounds.HOT_SOUND)
        state["next_hot_sound_time"] = now + board_settings.HOT_SOUND_EVERY_SECONDS


def show_lights(state):
    """Make both LEDs match the state."""
    lights.show_ac(state["mode"], state["ac_on"])
    if state["server"] is None:
        lights.show_server_heat(None)
    else:
        lights.show_server_heat(state["server"]["temperature"])


# ---------- Reporting ----------

def make_report(state):
    """Return the dict that is sent to the laptop and the dashboard."""
    return {
        "temperature": state["temperature"],
        "humidity": state["humidity"],
        "light": state["light"],
        "ac_on": state["ac_on"],
        "mode": state["mode"],
        "on_limit": state["on_limit"],
        "off_limit": state["off_limit"],
    }


# ---------- The main loop ----------

def run():
    """Repeat forever: connect, listen, read, decide, act, report."""
    state = make_start_state(time.time())
    next_reading_time = 0
    last_report = None

    while True:
        restart_guard.still_running()
        now = time.time()

        network_link.keep_connected(now)
        for topic, text in network_link.take_messages():
            handle_message(state, topic, text, now)
        if button.was_pressed():
            handle_button(state)

        time_to_read = now >= next_reading_time
        if time_to_read:
            read_room(state, now)
            next_reading_time = now + board_settings.READING_EVERY_SECONDS

        if room_is_known(state):
            control_ac(state, now)
        watch_server(state, now)
        show_lights(state)

        # Report after every reading, and at once when something changed, so the dashboard reacts
        report = make_report(state)
        if room_is_known(state) and (time_to_read or report != last_report):
            print(report)
            network_link.publish(board_settings.ROOM_TOPIC, report)
            last_report = report

        time.sleep(0.1)


if __name__ == "__main__":
    restart_guard.start()
    try:
        run()
    except KeyboardInterrupt:
        print("Stopped by hand")
        restart_guard.stop()
    except Exception as error:         # an unknown bug must not leave the servers without cooling
        sys.print_exception(error)
        print("Restarting in 10 seconds")
        time.sleep(10)
        machine.reset()
