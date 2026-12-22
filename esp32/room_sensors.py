"""Read the room: temperature, humidity and light."""

import dht
from machine import ADC, Pin

import board_settings

dht11 = dht.DHT11(Pin(board_settings.DHT11_PIN))

light_sensor = ADC(Pin(board_settings.LIGHT_PIN))
light_sensor.atten(ADC.ATTN_11DB)      # allows the full 0 to 3.3 V range


def read_temperature_and_humidity():
    """Return (temperature, humidity), or (None, None) if this reading failed."""
    try:
        dht11.measure()
        temperature = dht11.temperature()
        humidity = dht11.humidity()
    except Exception as error:         # no answer is an OSError, a damaged answer a plain Exception
        print("DHT11 reading failed:", error)
        return None, None

    if humidity == 0:                  # impossible in a real room, so the sensor sent only zeros
        print("DHT11 reading failed: it sent only zeros")
        return None, None
    return temperature, humidity


def read_light_percent():
    """Return how light the room is, from 0 (dark) to 100."""
    return round(light_sensor.read_u16() / 65535 * 100)
