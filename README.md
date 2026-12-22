# RackSitter

RackSitter watches the room around a small company's servers and runs the air conditioner, so nobody has to
come to the office just to switch it on.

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

![System and network architecture](docs/architecture.png)

*Fig. 1 System and network architecture.*

- The board measures the room and decides about the air conditioner. It keeps cooling when the WiFi, the broker or
  the laptop fails.
- The laptop measures its own chip, decides whether it is too hot, saves every reading and sends phone alerts.
- Node-RED shows everything and sends the mode and the temperature limits back to the board.

![Hardware exploded view](docs/exploded_view.png)

*Fig. 2 Exploded view of the sensing node.*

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

Known issues:

- The air conditioner is an LED and the server is a laptop.
- The laptop is both the server and the sender of phone alerts. If it dies completely, only the buzzer warns.
- Losing the WiFi was tested with a simulated board, not on the real one.
- The waiting times are shortened for the demo.
- The DHT11 only measures whole degrees.
- Under heavy work a laptop chip can pass 75 °C for a short time and start the alarm. The menu asks for the limit,
  so it can be set higher.

Future work:

- An infrared transmitter that copies the air conditioner's remote control
- Real waiting times: about 3 minutes of rest and about 10 dark minutes
- Checking that the room really gets cooler after switching on
- Real servers, several rooms, and a second air conditioner as backup
- A separate alert sender that survives a dead server

## 7. References and AI usage statement

- Course decks 09 (ESP32) and 10 (MQTT, Node-RED), Prof. 周永振
- [TechTarget: data center temperature and humidity guidelines](https://www.techtarget.com/searchdatacenter/tip/Data-center-temperature-and-humidity-guidelines)
- [Trane: compressor minimum runtime](https://support.trane.com/hc/en-us/articles/12151502231437-Symbio-Compressor-Minimum-Runtime)
- [Sensibo: air conditioner compatibility](https://support.sensibo.com/getting-started/ac-compatibility)
- [Monnit: server room monitoring](https://www.monnit.com/solutions/data-center-temperature-monitoring)
- [ntfy: publishing alerts](https://docs.ntfy.sh/publish)
- [MicroPython documentation](https://docs.micropython.org/en/latest/esp32/quickref.html)
- [Eclipse Paho MQTT for Python](https://pypi.org/project/paho-mqtt/)

**AI usage:** I used Claude Code (Anthropic). It wrote most of the code, the Node-RED flow and the tests, drew the
diagrams, drafted the slides and helped with research. I chose the situation, the scope, the two modes and what happens
when something fails. I wrote and changed parts of the code, for example the demo times and the heat light's limits.
I wired the board and checked the lights, sounds, button, darkness rule and dashboard limits on the real hardware.
