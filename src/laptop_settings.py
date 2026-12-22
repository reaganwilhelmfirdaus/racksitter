"""Every limit, time and topic the laptop program uses, in one place.

Passwords are not here. They are in laptop_config.py, which is never uploaded.
"""

from pathlib import Path

# Without the private file the program still runs, it just has no broker and no phone alerts
try:
    import laptop_config
except ImportError:
    laptop_config = None

# ---------- Server heat ----------
DEFAULT_HOT_LIMIT = 75         # chip temperature in Celsius
LOWEST_HOT_LIMIT = 40
HIGHEST_HOT_LIMIT = 100
HOT_READINGS_NEEDED = 3        # one short peak is normal, three readings in a row are not
COOL_DOWN_DEGREES = 5          # the alarm ends this far below the limit

# ---------- Times ----------
READING_EVERY_SECONDS = 5
REPORT_VALID_SECONDS = 15      # the board reports every 5 seconds, an older report is not current
BOARD_SILENT_SECONDS = 30      # after this long without news, nothing may be controlling the AC

# ---------- Files ----------
LOG_FOLDER = Path(__file__).parent / "data"

# ---------- MQTT topics ----------
# The class broker drops a message unless its topic starts with the sender's own ID
CLIENT_ID = "D1477818-laptop"
SERVER_TOPIC = "D1477818-laptop/aita/esp32/racksitter/server"
LAPTOP_STATUS_TOPIC = "D1477818-laptop/aita/esp32/racksitter/status"
ROOM_TOPIC = "D1477818/aita/esp32/racksitter/room"
BOARD_STATUS_TOPIC = "D1477818/aita/esp32/racksitter/status"
