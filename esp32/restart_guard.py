"""Restart the board if the main loop stands still.

A network call can, in rare cases, wait forever. The air conditioner would then stay as it is
forever too. A timer checks every few seconds that the main loop is still moving.
"""

import time

import machine

import board_settings

guard_timer = machine.Timer(0)
last_sign_of_life = time.time()


def still_running():
    """The main loop calls this in every round."""
    global last_sign_of_life
    last_sign_of_life = time.time()


def restart_if_frozen(timer):
    """Called by the timer. Restart when the main loop has been silent for too long."""
    if time.time() - last_sign_of_life > board_settings.FROZEN_AFTER_SECONDS:
        print("The program stood still, restarting")
        machine.reset()


def start():
    """Begin checking every 5 seconds."""
    still_running()
    guard_timer.init(period=5000, mode=machine.Timer.PERIODIC, callback=restart_if_frozen)


def stop():
    """Stop checking, for example when the program is stopped from Thonny."""
    guard_timer.deinit()
