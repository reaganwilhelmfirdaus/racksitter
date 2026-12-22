"""Check every message that arrives, before the board acts on it.

Each function returns None when the message is not usable, so the board keeps its old value.
"""

import json

from ac_rules import is_number, limits_make_sense


def read_dictionary(text):
    """Turn JSON text into a dict, or return None if that is not possible."""
    try:
        content = json.loads(text)
    except ValueError:
        return None
    if not isinstance(content, dict):
        return None
    return content


def read_server_message(text):
    """Return {"temperature", "too_hot"} from the laptop's message, or None."""
    content = read_dictionary(text)
    if content is None or not is_number(content.get("temperature")):
        return None
    return {
        "temperature": content["temperature"],
        "too_hot": content.get("too_hot") is True,
    }


def read_limits_message(text):
    """Return {"on", "off"} from the dashboard's message, or None if they make no sense."""
    content = read_dictionary(text)
    if content is None or not limits_make_sense(content.get("on"), content.get("off")):
        return None
    return {"on": content["on"], "off": content["off"]}


def read_mode_message(text):
    """Return "auto" or "people", or None for anything else."""
    if text in ("auto", "people"):
        return text
    return None
