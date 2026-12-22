"""The laptop's connection to the MQTT broker.

The paho library works in the background and connects again by itself after a network problem.
"""

import json
import time

import paho.mqtt.client as mqtt

import laptop_settings

# What the board told us last. room_time is None until the first report arrives.
latest = {"room": {}, "room_time": None, "board_status": "unknown"}


# ---------- Checking the board's report ----------

def is_number_or_none(value):
    """Return True for a number, or for None (the board sends None when a sensor is broken)."""
    if value is None:
        return True
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def read_room_message(text):
    """Return the board's report as a dict, or None if the message is damaged."""
    try:
        room = json.loads(text)
    except ValueError:
        return None
    if not isinstance(room, dict):
        return None

    for name in ["temperature", "humidity", "light"]:
        if name not in room or not is_number_or_none(room[name]):
            return None
    if room.get("ac_on") not in (True, False) or room.get("mode") not in ("auto", "people"):
        return None
    return room


# ---------- Called by paho ----------

def when_connected(client, userdata, flags, reason_code, properties):
    """Subscribe here, so that it also happens again after every reconnect."""
    if reason_code.is_failure:
        print(f"The broker refused the connection: {reason_code}")
        return
    print("Connected to the broker")
    client.subscribe([(laptop_settings.ROOM_TOPIC, 0), (laptop_settings.BOARD_STATUS_TOPIC, 1)])
    client.publish(laptop_settings.LAPTOP_STATUS_TOPIC, "online", qos=1, retain=True)


def when_connection_failed(client, userdata):
    """The broker could not be reached at all."""
    print("The broker is not reachable, trying again later")


def when_disconnected(client, userdata, flags, reason_code, properties):
    """Report a lost connection. paho reconnects by itself."""
    if reason_code.is_failure:
        print(f"Connection to the broker lost: {reason_code}")


def when_message_arrives(client, userdata, message):
    """Store the newest information from the board."""
    text = message.payload.decode("utf-8", errors="replace")

    if message.topic == laptop_settings.BOARD_STATUS_TOPIC:
        if text != latest["board_status"]:
            print(f"The board is {text}")
        latest["board_status"] = text
        return

    room = read_room_message(text)
    if room is None:
        print("Ignored a damaged report from the board")
        return
    latest["room"] = room
    latest["room_time"] = time.monotonic()


# ---------- Used by the monitor ----------

def start():
    """Start connecting in the background. Return the client, or None without private settings."""
    config = laptop_settings.laptop_config
    if config is None:
        print("laptop_config.py is missing: working without the broker and without phone alerts")
        return None

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=laptop_settings.CLIENT_ID)
    client.username_pw_set(config.MQTT_USER, config.MQTT_PASSWORD)
    # The broker sends this for us if the laptop disappears without saying goodbye
    client.will_set(laptop_settings.LAPTOP_STATUS_TOPIC, "offline", qos=1, retain=True)
    client.reconnect_delay_set(min_delay=5, max_delay=60)
    client.on_connect = when_connected
    client.on_connect_fail = when_connection_failed
    client.on_disconnect = when_disconnected
    client.on_message = when_message_arrives
    client.connect_async(config.MQTT_BROKER, config.MQTT_PORT, keepalive=20)
    client.loop_start()
    return client


def stop(client):
    """Say goodbye properly, so the dashboard shows "offline" at once."""
    if client is None:
        return
    if client.is_connected():
        goodbye = client.publish(laptop_settings.LAPTOP_STATUS_TOPIC, "offline", qos=1, retain=True)
        try:
            goodbye.wait_for_publish(timeout=3)
        except RuntimeError:
            pass                       # the connection broke just now, the broker says it for us
    client.disconnect()
    client.loop_stop()


def publish_server(client, temperature, too_hot):
    """Send the laptop's temperature to the board and the dashboard. Return True if sent."""
    if client is None or not client.is_connected():
        return False
    content = json.dumps({"temperature": temperature, "too_hot": too_hot})
    return client.publish(laptop_settings.SERVER_TOPIC, content).rc == mqtt.MQTT_ERR_SUCCESS


def seconds_since_report():
    """Return how old the board's last report is, or None if there was none yet."""
    if latest["room_time"] is None:
        return None
    return time.monotonic() - latest["room_time"]


def current_room():
    """Return the board's report, or {} if it is missing or too old to be true."""
    age = seconds_since_report()
    if age is None or age > laptop_settings.REPORT_VALID_SECONDS:
        return {}
    return latest["room"]
