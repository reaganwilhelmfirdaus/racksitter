"""The decision whether the server is too hot. No network and no hardware, so it is easy to test."""

import laptop_settings


def is_too_hot(recent_temperatures, hot_limit, was_too_hot):
    """Return True if the alarm should be on.

    recent_temperatures is the list of the newest readings, oldest first.
    was_too_hot is the previous answer. The alarm starts and ends at different temperatures,
    otherwise it would start and stop again and again around one value.
    """
    if not recent_temperatures:
        return was_too_hot

    if was_too_hot:
        return recent_temperatures[-1] > hot_limit - laptop_settings.COOL_DOWN_DEGREES

    if len(recent_temperatures) < laptop_settings.HOT_READINGS_NEEDED:
        return False
    for temperature in recent_temperatures[-laptop_settings.HOT_READINGS_NEEDED:]:
        if temperature < hot_limit:
            return False
    return True
