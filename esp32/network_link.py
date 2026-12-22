"""WiFi and MQTT for the board.

The air conditioner must keep working without a network. So nothing here waits for long, and no
network error ever leaves this file: the board notes the problem and tries again later.
"""

import json

import network
from umqtt.simple import MQTTClient

import board_settings
import wifi_config

wifi = network.WLAN(network.STA_IF)
client = None                  # the broker connection, or None while there is none
next_try_time = 0
received_messages = []         # (topic, text) pairs that the main loop has not handled yet


def remember_message(topic, message):
    """Called by the MQTT library for each message. It only stores it for the main loop."""
    try:
        received_messages.append((topic.decode(), message.decode()))
    except UnicodeError:
        print("Ignored a message that is not text")


def start_wifi():
    """Ask the WiFi chip to connect. It works in the background, so this returns at once."""
    print("Connecting to WiFi", wifi_config.WIFI_NAME)
    try:
        wifi.active(True)
        wifi.disconnect()      # stop an older attempt, otherwise connect() gives an error
        wifi.connect(wifi_config.WIFI_NAME, wifi_config.WIFI_PASSWORD)
    except OSError as error:
        print("WiFi could not start:", error)


def close_connection(old_client):
    """Close a connection that is broken or not needed any more."""
    try:
        old_client.sock.close()
    except Exception:
        pass                   # it was never open, or it is closed already


def connect_to_broker():
    """Return a connected client that has subscribed to everything, or None if that failed."""
    new_client = MQTTClient(
        board_settings.CLIENT_ID,
        wifi_config.MQTT_BROKER,
        port=wifi_config.MQTT_PORT,
        user=wifi_config.MQTT_USER,
        password=wifi_config.MQTT_PASSWORD,
        keepalive=board_settings.KEEPALIVE_SECONDS,
    )
    new_client.set_callback(remember_message)
    # The broker sends this for us if the board disappears without saying goodbye
    new_client.set_last_will(board_settings.BOARD_STATUS_TOPIC, "offline", retain=True, qos=1)

    subscriptions = [
        (board_settings.SERVER_TOPIC, 0),
        (board_settings.LIMITS_TOPIC, 1),
        (board_settings.MODE_TOPIC, 1),
    ]
    try:
        new_client.connect(timeout=board_settings.NETWORK_TIMEOUT_SECONDS)
        for topic, qos in subscriptions:
            limit_waiting_time(new_client)
            new_client.subscribe(topic, qos)
        limit_waiting_time(new_client)
        new_client.publish(board_settings.BOARD_STATUS_TOPIC, "online", retain=True, qos=1)
    except Exception as error:  # this library reports problems with many different error types
        print("Broker not reachable:", error)
        close_connection(new_client)
        return None

    print("Connected to the broker")
    return new_client


def limit_waiting_time(some_client):
    """Give up on slow network calls. The library removes this limit after every message."""
    some_client.sock.settimeout(board_settings.NETWORK_TIMEOUT_SECONDS)


def lose_connection(reason):
    """Forget the current connection, so that keep_connected() makes a new one."""
    global client
    print("Connection lost:", reason)
    close_connection(client)
    client = None


def keep_connected(now):
    """Connect again if needed, but not more often than every RETRY_EVERY_SECONDS."""
    global client, next_try_time
    if client is not None and not wifi.isconnected():
        lose_connection("no WiFi")
    if client is not None or now < next_try_time:
        return

    if wifi.isconnected():
        client = connect_to_broker()
    else:
        start_wifi()
    next_try_time = now + board_settings.RETRY_EVERY_SECONDS


def publish(topic, content):
    """Send a dict as JSON. Return True if it was sent."""
    if client is None:
        return False
    try:
        limit_waiting_time(client)
        client.publish(topic, json.dumps(content))
        return True
    except Exception as error:
        lose_connection(error)
        return False


def take_messages():
    """Return the list of messages that arrived since the last call."""
    if client is not None:
        try:
            client.check_msg()
        except Exception as error:
            lose_connection(error)

    messages = received_messages[:]
    received_messages.clear()
    return messages
