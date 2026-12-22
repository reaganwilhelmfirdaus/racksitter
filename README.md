# RackSitter

It watches the room around a small-medium enterprise's servers and runs the air conditioner (AC), so nobody has to
come in just to switch it on.

**In this version, the AC is simulated with an RGB LED**. My laptop plays the server,
and the waiting times are short for the demo. The board, the sensors and the alerts are real.

## 1. The situation it solves

> As a **small-medium enterprise that keeps servers in an ordinary office**, I want **the air conditioner to run itself when
> nobody is there**, because **today a person has to be in the office just to turn it on**.

1. **The company:** I was working part time at a small-medium enterprise with its own servers. The servers stood beside our
   desks and were cooled by an ordinary office AC.
2. **The move:** The company rented a new office, but the servers stayed in the old one.
3. **My job:** I had to work in the old office every Thursday and Saturday. My boss told me why:

> "I need you to turn on the AC because we have servers there!"

**Why this is a problem**

- **It costs working days.** Someone must sit in the old office, even when the work can be done elsewhere.
- **It depends on one person.** If that person is late, ill or on holiday, nobody switches on the AC.
- **It is not measured.** People switch the AC by feeling, so nobody knows how warm the room really is.

## 2. Bill of materials and wiring

| Component | Component pin | ESP32 pin | Voltage | Note |
|---|---|---|---|---|
| **DHT11** (temperature, humidity) | VCC | 3V3 | 3.3 V | power |
| | DATA | **GPIO4** | 3.3 V | sends whole degrees only |
| | GND | GND | 0 V | |
| **Photoresistor** (light sensor) | leg 1 | 3V3 | 3.3 V | power |
| | leg 2 | **GPIO36 (VP)** | 0–3.3 V | the voltage changes with the light |
| | leg 2 through 220 Ω | GND | 0 V | needed to measure the light |
| **RGB LED: heat light** | red through 220 Ω | **GPIO23** | 3.3 V | the blue leg is not used |
| | green through 220 Ω | **GPIO22** | 3.3 V | |
| | longest leg | GND | 0 V | |
| **RGB LED: AC light (simulates the AC)** | red | **GPIO19** | 3.3 V | the green leg is not used |
| | blue | **GPIO21** | 3.3 V | |
| | longest leg through a resistor | GND | 0 V | red and blue share this resistor |
| **Passive buzzer** | VCC | 3V3 | 3.3 V | power |
| | I/O | **GPIO25** | 3.3 V | plays the sounds |
| | GND | GND | 0 V | |
| **BOOT button** | on the board | **GPIO0** | 3.3 V | must not be held during power-on |

*Table 1 Wiring table.*

| Part | Quantity |
|---|---|
| ESP32 board HW-394 | 1 |
| DHT11 | 1 |
| Photoresistor | 1 |
| RGB LED | 2 |
| Passive buzzer MH-FMD | 1 |
| Resistor | 4 |
| Breadboard | 2 |
| Jumper wires | 1 set |
| USB-C cable (5 V) | 1 |
| Laptop | 1 |

*Table 2 Bill of materials.*

The USB cable brings 5 V to the board only. No sensor uses 5 V, so no pin can receive too much voltage.

**The AC is simulated in this version.** No real AC is connected. An RGB LED, called the **AC light**, shows what the AC
would do: blue means that the AC is on, and dim red means that the AC is off.

## 3. System architecture and hardware exploded view

![System and network architecture](docs/architecture.png)

*Fig. 1 System and network architecture. The two grey boxes make the decisions.*

- **MQTT broker:** a server that receives messages and passes them on to every device that asked for them. I use the class broker.
- **Node-RED:** a program on the laptop that builds the dashboard.
- **ntfy:** a free service that sends notifications to a phone.

The board and the laptop use the same WiFi, my iPhone hotspot. If the WiFi fails, the board still controls the AC by itself.

![Exploded view of all parts](docs/exploded_view.png)

*Fig. 2 Exploded view: every part with its quantity, pins and voltage.*

*Note: The board's 3V3 pin is connected to the breadboard's + line, and its GND pin to the − line. Every part that needs 3V3
or GND is connected to these two lines, not directly to the board.*

### Two modes

| | Automatic mode: nobody is in the office | People mode: people are in the office |
|---|---|---|
| **Who controls the AC** | RackSitter | People, with the normal remote control |
| **AC light** | Blue: AC is on. Dim red: AC is off | Pink |
| **Server too hot** | Alarm sound and phone alert | Alarm sound and phone alert |
| **Room sensor broken** | AC turns on, and a phone alert is sent | Phone alert only |
| **How this mode starts** | After power-on, or after 5 dark seconds* | With the BOOT button or the dashboard |

**The AC rule in automatic mode**

| Room is 27 °C or warmer | Room is between 24 and 27 °C | Room is 24 °C or cooler |
|---|---|---|
| AC turns on | AC stays as it is | AC turns off |

There are two limits because with only one, the AC would switch on and off again and again around that temperature.

*\* Short time for the demo. A real office should wait about 10 minutes.*

## 4. MQTT topic plan

A **topic** is the address of a message. Every full topic is written like this: `<sender's ID>/aita/esp32/racksitter/<topic>`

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
5. Restart the board. `main.py` starts by itself. The waiting times are short for the demo: the AC rests
   5 seconds between two switches, and 5 dark seconds bring back automatic mode. A real AC needs a rest of about
   3 minutes, and a real office should wait about 10 minutes.

### Dashboard

1. In Node-RED, install `node-red-dashboard`.
2. Menu → Import → select `node-red/flow.json` → import into a new flow.
3. Open the node "Room report", edit "RackSitter broker", and type the user name and password under Security.
4. Press Deploy and open http://127.0.0.1:1880/ui

Run each program only once at a time. Two programs with the same client ID disconnect each other.

### Which file does what

| Board: `esp32/` | Job | Main functions |
|---|---|---|
| `main.py` | runs the main loop | `run()`, `control_ac()` |
| `ac_rules.py` * | decides about the AC | `decide_ac()`, `everybody_left()` |
| `messages.py` * | checks incoming messages | `read_limits_message()` |
| `room_sensors.py` | reads temperature, humidity and light | `read_light_percent()` |
| `lights.py` | controls the two LEDs | `heat_colour()`, `show_ac()` |
| `sounds.py` | plays the buzzer sounds | `play()` |
| `button.py` | notices the BOOT button | `was_pressed()` |
| `network_link.py` | connects to WiFi and the broker | `keep_connected()`, `publish()` |
| `restart_guard.py` | restarts a frozen board | `still_running()` |

| Laptop: `src/` | Job | Main functions |
|---|---|---|
| `main.py` | shows the menu and checks the input | `ask_number()` |
| `monitor.py` | runs the watching loop | `watch()`, `find_problems()` |
| `heat_alarm.py` * | decides if the server is too hot | `is_too_hot()` |
| `laptop_temperature.py` | reads the chip temperature | `read_laptop_temperature()` |
| `mqtt_link.py` | connects to the broker | `publish_server()` |
| `phone_alert.py` | sends phone alerts | `send_alert()` |
| `reading_log.py` | saves and finds the csv files | `save_row()`, `find_csv_files()` |
| `daily_statistics.py` | calculates average, highest and lowest | `summarize()` |
| `test_racksitter.py` | runs 11 automatic tests | `run_all_tests()` |

\* These files only make decisions and use no hardware or network. That is why I can test them on the laptop without the board.

`board_settings.py` and `laptop_settings.py` hold all pins, limits, times and topics. `hardware_test.py` tests each part alone.

## 6. Known issues and future work

**Known issues**

- No real AC is connected. An RGB LED simulates it, and my laptop plays the server.
- The waiting times are short for the demo.
- The laptop also sends the phone alerts. If the laptop itself dies, only the buzzer gives a warning.
- The lost WiFi and broker connection was tested with a simulated board, not the real one.
- The DHT11 sends whole degrees only.
- Under heavy work a laptop chip can pass 75 °C and start the alarm. The menu asks for the limit, so it can be set higher.

**Future work**

- **AI prediction:** AI learns from the saved readings, the server workload and the weather, and starts cooling before the
  room gets hot.
- **Real AC:** An infrared transmitter copies the remote control, with a real rest time of 3 minutes. The board checks that
  the room really gets cooler.
- **Real servers:** RackSitter watches real servers in several rooms.
- **Better alerts:** An own phone app and a separate alert sender still work when the server is dead.
- **More sensors:** New sensors notice people, airflow, water leaks, smoke and power failures.

## 7. References and AI usage statement

**References**

- Course slides 09 (ESP32) and 10 (MQTT, Node-RED), Prof. 周永振
- [TechTarget: ASHRAE temperature range for servers](https://www.techtarget.com/searchdatacenter/tip/Data-center-temperature-and-humidity-guidelines)
- [Trane: compressor rest time](https://support.trane.com/hc/en-us/articles/12151502231437-Symbio-Compressor-Minimum-Runtime)
- Documentation of [MicroPython](https://docs.micropython.org/en/latest/esp32/quickref.html), [Paho MQTT](https://pypi.org/project/paho-mqtt/) and [ntfy](https://docs.ntfy.sh/publish)

**AI usage statement**

- **Tool:** Claude Code
- **What AI did:** help me with the coding, the Node-RED flow, draft slides, diagrams, and help with research.
- **What I did:** Coding. I decided the story and the rules, wired the board and tested it. I did the verification, checked the code one by one, found
  some bugs and redundant code, and changed them. I also fixed small edge cases that the AI missed.
