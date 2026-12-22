"""Every pin, limit, time and topic the board uses, in one place.

Passwords are not here. They are in wifi_config.py, which is never uploaded.
"""

# ---------- Pins ----------
DHT11_PIN = 4
LIGHT_PIN = 36             # analog pins 32-39 are the only ones that work while WiFi is on
HEAT_LED_RED_PIN = 23
HEAT_LED_GREEN_PIN = 22
AC_LED_RED_PIN = 19
AC_LED_BLUE_PIN = 21
BUZZER_PIN = 25
BOOT_BUTTON_PIN = 0        # already on the board

# ---------- Air conditioner ----------
DEFAULT_ON_LIMIT = 27      # the warmest air ASHRAE recommends for servers
DEFAULT_OFF_LIMIT = 24     # lower than the on limit, so the AC does not switch back and forth
LOWEST_LIMIT = 15          # ASHRAE's allowed range for normal servers is 15 to 32 degrees
HIGHEST_LIMIT = 32
AC_REST_SECONDS = 5        # demo time, a real compressor must rest about 3 minutes between switches

# ---------- People mode ----------
DARK_BELOW_PERCENT = 8     # measured: the lit room reads about 14, a covered sensor 0 to 4
DARK_SECONDS = 5           # demo time, a real office should wait about 10 minutes

# ---------- Server heat ----------
HEAT_LED_GREEN_AT = 60     # laptop chip temperature where the light is fully green
HEAT_LED_RED_AT = 75       # and where it is fully red
HOT_SOUND_EVERY_SECONDS = 10
SERVER_SILENT_SECONDS = 15  # the laptop reports every 5 seconds, so 15 means it stopped

# ---------- Sensor reading ----------
READING_EVERY_SECONDS = 5
BAD_READINGS_ALLOWED = 5   # the DHT11 sometimes misses a reading, five in a row means it is broken

# ---------- Network ----------
NETWORK_TIMEOUT_SECONDS = 5
RETRY_EVERY_SECONDS = 15
KEEPALIVE_SECONDS = 20     # the broker announces "offline" after about 1.5 times this
FROZEN_AFTER_SECONDS = 60  # restart the board if the program stands still for this long

# ---------- MQTT topics ----------
# The class broker drops a message unless its topic starts with the sender's own ID.
# That is why the board, the laptop and the dashboard each have their own first part.
CLIENT_ID = "D1477818"
ROOM_TOPIC = "D1477818/aita/esp32/racksitter/room"
BOARD_STATUS_TOPIC = "D1477818/aita/esp32/racksitter/status"
SERVER_TOPIC = "D1477818-laptop/aita/esp32/racksitter/server"
LIMITS_TOPIC = "D1477818-dashboard/aita/esp32/racksitter/limits"
MODE_TOPIC = "D1477818-dashboard/aita/esp32/racksitter/mode"
