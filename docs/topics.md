# MQTT topic plan

Broker: the class broker, port 1883, with a login. All messages with several values are JSON.

The class broker silently drops a message unless its topic starts with the sender's own client ID. That is why
the board (`D1477818`), the laptop (`D1477818-laptop`) and the dashboard (`D1477818-dashboard`) each have their own ID.

| Topic | From → to | Example | QoS | Retain | Why |
|---|---|---|---|---|---|
| `D1477818/aita/esp32/racksitter/room` | Board → laptop, dashboard | see below | 0 | No | A new report comes every 5 seconds, so one lost report does not matter |
| `D1477818/aita/esp32/racksitter/status` | Board → laptop, dashboard | `online` / `offline` | 1 | Yes | It is sent rarely, so it must arrive. A dashboard opened later must still see it |
| `D1477818-laptop/aita/esp32/racksitter/server` | Laptop → board, dashboard | `{"temperature": 62.1, "too_hot": false}` | 0 | No | Same as the room report |
| `D1477818-laptop/aita/esp32/racksitter/status` | Laptop → dashboard | `online` / `offline` | 1 | Yes | Shows whether the server still reports |
| `D1477818-dashboard/aita/esp32/racksitter/limits` | Dashboard → board | `{"on": 27, "off": 24}` | 1 | Yes | A restarted board must get the chosen limits back |
| `D1477818-dashboard/aita/esp32/racksitter/mode` | Dashboard → board | `people` / `auto` | 1 | **No** | A stored old command would undo a newer button press after a restart |

A room report. `temperature` and `humidity` are `null` when the sensor is broken:

```json
{"temperature": 26, "humidity": 58, "light": 14, "ac_on": false, "mode": "auto", "on_limit": 27, "off_limit": 24}
```

**QoS 0** sends a message once without checking. **QoS 1** repeats it until the receiver confirms it.

**Last will:** the board and the laptop each leave the message `offline` with the broker when they connect. If a device
disappears without saying goodbye, the broker publishes it for them after about 30 seconds.
