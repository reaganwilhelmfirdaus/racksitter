"""The two RGB LEDs: one shows the server's heat, the other shows the air conditioner."""

from machine import PWM, Pin

import board_settings

FULL = 65535           # duty_u16 goes from 0 (off) to 65535 (fully on)
OFF = 0
# Red and blue of the AC LED share one resistor. While red is on, it takes the current and blue
# stays dark. So red is on for only part of the time, and blue shines in the gaps: that is pink.
PINK_RED = 32768       # on for half of the time
# AC off is a weak red, like the standby light of a TV. A dark LED would look like a dead board.
STANDBY_RED = 6554     # on for a tenth of the time


def make_led(pin_number):
    """Return one LED colour that can be dimmed, switched off."""
    return PWM(Pin(pin_number), freq=500, duty_u16=OFF)


heat_red = make_led(board_settings.HEAT_LED_RED_PIN)
heat_green = make_led(board_settings.HEAT_LED_GREEN_PIN)
ac_red = make_led(board_settings.AC_LED_RED_PIN)
ac_blue = make_led(board_settings.AC_LED_BLUE_PIN)


def heat_colour(temperature):
    """Return (red, green) from 0.0 to 1.0: green when cool, yellow halfway, red when hot."""
    coolest = board_settings.HEAT_LED_GREEN_AT
    hottest = board_settings.HEAT_LED_RED_AT
    heat = (temperature - coolest) / (hottest - coolest)
    heat = max(0, min(1, heat))        # stay between 0 and 1 outside the range

    if heat < 0.5:
        return heat * 2, 1.0           # add red to the green until it is yellow
    return 1.0, (1 - heat) * 2         # then take the green away until it is red


def show_server_heat(temperature):
    """Colour the heat LED. None switches it off, so an old value never looks current."""
    if temperature is None:
        red, green = 0, 0
    else:
        red, green = heat_colour(temperature)
    heat_red.duty_u16(int(red * FULL))
    heat_green.duty_u16(int(green * FULL))


def show_ac(mode, ac_is_on):
    """Pink = people control the AC. Blue = RackSitter is cooling. Dim red = AC off."""
    if mode == "people":
        ac_red.duty_u16(PINK_RED)
        ac_blue.duty_u16(FULL)
    elif ac_is_on:
        ac_red.duty_u16(OFF)
        ac_blue.duty_u16(FULL)
    else:
        ac_red.duty_u16(STANDBY_RED)
        ac_blue.duty_u16(OFF)
