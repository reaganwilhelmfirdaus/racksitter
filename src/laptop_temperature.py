"""Read the laptop's own temperature. In this project the laptop plays the server."""

import subprocess

# Windows measures several places. The one ending in TZ0 follows the processor's workload.
# HighPrecisionTemperature is in tenths of a kelvin.
POWERSHELL_COMMAND = (
    "Get-CimInstance Win32_PerfFormattedData_Counters_ThermalZoneInformation"
    " | Where-Object Name -like '*TZ0'"
    " | Select-Object -First 1 -ExpandProperty HighPrecisionTemperature"
)


def kelvin_tenths_to_celsius(kelvin_tenths):
    """Turn tenths of a kelvin into degrees Celsius with one decimal."""
    return round(kelvin_tenths / 10 - 273.15, 1)


def read_laptop_temperature():
    """Return the temperature in Celsius, or None if this computer cannot tell."""
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", POWERSHELL_COMMAND],
            capture_output=True, text=True, timeout=15,
        )
        temperature = kelvin_tenths_to_celsius(int(result.stdout.strip()))
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        print(f"Laptop temperature: read failed ({type(error).__name__})")
        return None

    if not 0 < temperature < 120:      # no working laptop chip is outside this range
        print(f"Laptop temperature: {temperature} is impossible, ignored")
        return None
    return temperature
