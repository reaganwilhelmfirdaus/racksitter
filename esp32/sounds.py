"""The buzzer. Every event has its own sound, so people know what happened without looking."""

import time

from machine import PWM, Pin

import board_settings

# Each sound is a list of notes: (frequency in Hz, seconds). 0 Hz is a short silence.
AC_ON_SOUND = [(1000, 0.15), (1500, 0.15), (2000, 0.25)]                       # goes up
AC_OFF_SOUND = [(2000, 0.15), (1500, 0.15), (1000, 0.25)]                      # goes down
HOT_SOUND = [(3000, 0.12), (0, 0.08), (3000, 0.12), (0, 0.08), (3000, 0.3)]    # sharp and urgent
WARNING_SOUND = [(600, 0.4), (0, 0.15), (600, 0.4)]                            # low and slow


def play(notes):
    """Play a list of notes, then leave the buzzer silent."""
    for frequency, seconds in notes:
        if frequency > 0:
            # 512 of 1023 means on for half of the time, which gives the loudest clean tone
            buzzer = PWM(Pin(board_settings.BUZZER_PIN), freq=frequency, duty=512)
            time.sleep(seconds)
            buzzer.deinit()
            # As an input, the pin sends nothing. Otherwise some buzzers keep drawing current
            Pin(board_settings.BUZZER_PIN, Pin.IN)
        else:
            time.sleep(seconds)
