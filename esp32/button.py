"""The BOOT button.

The button is noticed by an interrupt: the chip itself calls remember_press, even while the
main loop is busy with the network. The main loop asks later whether there was a press.
"""

import time

from machine import Pin

import board_settings

BOUNCE_MILLISECONDS = 300      # one press makes several quick contacts, count them as one

boot_button = Pin(board_settings.BOOT_BUTTON_PIN, Pin.IN, Pin.PULL_UP)
press_waiting = False
last_press_time = time.ticks_ms()


def remember_press(pin):
    """Called by the chip when the button goes down."""
    global press_waiting, last_press_time
    now = time.ticks_ms()
    if time.ticks_diff(now, last_press_time) > BOUNCE_MILLISECONDS:
        press_waiting = True
    last_press_time = now


def was_pressed():
    """Return True once for each press."""
    global press_waiting
    if press_waiting:
        press_waiting = False
        return True
    return False


boot_button.irq(trigger=Pin.IRQ_FALLING, handler=remember_press)
