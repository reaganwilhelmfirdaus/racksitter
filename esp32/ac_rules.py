"""The decisions about the air conditioner.

Nothing here touches a pin or the network, so every rule can be tested on a laptop.
"""

import board_settings


def decide_ac(ac_is_on, temperature, on_limit, off_limit, seconds_since_switch):
    """Return True if the AC should be on, False if it should be off.

    temperature is None when the room sensor is broken.
    Only call this in automatic mode. In people mode the AC belongs to the people.
    """
    if seconds_since_switch < board_settings.AC_REST_SECONDS:
        return ac_is_on

    if temperature is None:
        return True        # wasted electricity is cheaper than overheated servers
    if temperature >= on_limit:
        return True
    if temperature <= off_limit:
        return False
    return ac_is_on        # between the limits: leave it as it is


def is_number(value):
    """Return True for a whole or decimal number."""
    # Python counts True and False as numbers, so they are refused first
    if isinstance(value, bool):
        return False
    return isinstance(value, (int, float))


def limits_make_sense(on_limit, off_limit):
    """Return True if these two temperatures are safe to use as the AC limits."""
    if not is_number(on_limit) or not is_number(off_limit):
        return False
    if off_limit < board_settings.LOWEST_LIMIT or on_limit > board_settings.HIGHEST_LIMIT:
        return False
    return on_limit - off_limit >= 1


def update_dark_since(dark_since, light_percent, now):
    """Return the time when the room became dark, or None if it is light now."""
    if light_percent >= board_settings.DARK_BELOW_PERCENT:
        return None
    if dark_since is None:
        return now         # it has just become dark
    return dark_since


def everybody_left(dark_since, now):
    """Return True if the room has been dark for long enough."""
    if dark_since is None:
        return False
    return now - dark_since >= board_settings.DARK_SECONDS
