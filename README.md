# RackSitter

RackSitter watches the room around a small company's servers and runs the air conditioner, so nobody has to
come to the office just to switch it on.

> In development. Sections marked "to be written" are filled in as each part is built and tested.

## 1. The situation it solves

As a small company that keeps servers in an ordinary office, I want the air conditioner to run itself when
nobody is there, because today a person has to be in the office just to turn it on.

## 2. Bill of materials and wiring

| Part | Its job | Connections |
|---|---|---|
| ESP32 board (3.3 V, 4 MB flash) | Decides about the air conditioner | USB for power |
| DHT11 | Room temperature and humidity | VCC → 3V3, DATA → GPIO4, GND → GND |
| Photoresistor and 220 Ω resistor | Are the office lights on? | 3V3 → photoresistor → GPIO36 (VP) → 220 Ω → GND |
| RGB LED "heat", common cathode | Server temperature, green to red | Red → 220 Ω → GPIO23, green → 220 Ω → GPIO22, longest leg → GND, blue unused |
| RGB LED "AC", common cathode | Blue: cooling. Dim red: AC off. Pink: people control the AC | Red → GPIO19, blue → GPIO21, longest leg → 220 Ω → GND, green unused |
| Passive buzzer module | On, off, hot and warning sounds | VCC → 3V3, I/O → GPIO25, GND → GND |
| BOOT button | Changes the mode, or mutes the hot sound | GPIO0, already on the board |
| Laptop | Plays the server | Its own temperature sensor |

The air conditioner is simulated by an LED, and the server is a laptop.

## 3. System architecture and hardware exploded view

To be written.

## 4. MQTT topic plan

See [docs/topics.md](docs/topics.md) for every topic, its QoS and retain setting, and the reasons.

## 5. Installation and run steps

### Laptop program

Needs [uv](https://docs.astral.sh/uv/). The laptop's temperature can only be read on Windows; on other computers the
program still runs and says that the reading failed.

1. Copy `src/laptop_config.example.py` to `src/laptop_config.py` and fill in your own values.
   Without this file the program still runs, but without the broker and without phone alerts.
2. Install the packages and start:

   ```
   cd src
   uv sync
   uv run main.py
   ```
3. Phone alerts: install the free app ntfy and subscribe to the topic name from your `laptop_config.py`.

Run the automatic tests, which need no board and no network, with `uv run test_racksitter.py`.

### ESP32 board

1. Install MicroPython 1.26 on the board and connect the parts as in section 2.
2. Copy `esp32/wifi_config.example.py` to `esp32/wifi_config.py` and fill in your own values.
3. Save every `.py` file of `esp32/` on the board, except `wifi_config.example.py`.
4. Run `hardware_test.py` once to check the wiring.
5. Restart the board. `main.py` starts by itself. Waiting times are shortened for the demo: the air
   conditioner rests 5 seconds between switches, and 5 dark seconds bring back automatic mode. With a real air
   conditioner they should be about 3 and 10 minutes.

### Dashboard

1. In Node-RED, install `node-red-dashboard`.
2. Menu → Import → select `node-red/flow.json` → import into a new flow.
3. Open the node "Room report", edit "RackSitter broker", and type the user name and password under Security.
4. Press Deploy and open http://127.0.0.1:1880/ui

Run each program only once at a time. Two programs with the same client ID disconnect each other.

### Which file does what

| Board (`esp32/`) | Job |
|---|---|
| `main.py` | The loop: read, decide, act, report |
| `ac_rules.py` | The decisions about the air conditioner |
| `messages.py` | Checks every received message |
| `room_sensors.py`, `lights.py`, `sounds.py`, `button.py` | One file per kind of hardware |
| `network_link.py` | WiFi and MQTT, with reconnecting |
| `restart_guard.py` | Restarts the board if the program stands still |
| `board_settings.py` | All pins, limits, times and topics |

| Laptop (`src/`) | Job |
|---|---|
| `main.py` | The menu |
| `monitor.py` | The watching loop |
| `laptop_temperature.py` | Reads the laptop's temperature |
| `heat_alarm.py` | Decides whether the server is too hot |
| `mqtt_link.py`, `phone_alert.py` | Broker connection and phone alerts |
| `reading_log.py`, `daily_statistics.py` | Saves readings as csv and calculates daily values |
| `laptop_settings.py` | All limits, times and topics |

## 6. Known issues and future work

To be written.

## 7. References and AI usage statement

To be written.
