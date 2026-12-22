# MQTT topic plan

ESP32 → (WiFi) → hotspot → (TCP 1883) → MQTT broker → (TCP 1883) → Node-RED → (HTTP 1880) → browser

*Network path.*

A **topic** is the address of a message. Every full topic is written like this: `<sender's ID>/aita/esp32/racksitter/<topic>`

The class broker deletes a message if its topic does not start with the ID of the device that sent it. Each device has
its own ID: `D1477818` (board), `D1477818-laptop` and `D1477818-dashboard`.

| Topic | Direction | Example message | QoS | Retain | Reason |
|---|---|---|---|---|---|
| `D1477818/aita/esp32/racksitter/room` | board → laptop, dashboard | `{"temperature": 26, "ac_on": false, …}` | 0 | No | A new one comes every 5 seconds, so losing one does not matter |
| `D1477818/aita/esp32/racksitter/status` | board → laptop, dashboard | online / offline | 1 | Yes | It is sent rarely, so it must arrive |
| `D1477818-laptop/aita/esp32/racksitter/server` | laptop → board, dashboard | `{"temperature": 62.1, "too_hot": false}` | 0 | No | A new one comes every 5 seconds, so losing one does not matter |
| `D1477818-laptop/aita/esp32/racksitter/status` | laptop → dashboard | online / offline | 1 | Yes | It is sent rarely, so it must arrive |
| `D1477818-dashboard/aita/esp32/racksitter/limits` | dashboard → board | `{"on": 27, "off": 24}` | 1 | Yes | A restarted board must get the chosen limits back |
| `D1477818-dashboard/aita/esp32/racksitter/mode` | dashboard → board | people / auto | 1 | No | A stored old command could undo a newer button press |

- **QoS 0** means that a message is sent once and not checked.
- **QoS 1** means that a message is sent again until the receiver confirms it.
- **Retain** means that the broker stores the last message and gives it to devices that connect later.
- **Last will** means that the broker announces "offline" when a device disappears, after about 30 seconds.

A full **room** message. `temperature` and `humidity` are `null` when the sensor is broken:

```json
{"temperature": 26, "humidity": 58, "light": 14, "ac_on": false, "mode": "auto", "on_limit": 27, "off_limit": 24}
```
