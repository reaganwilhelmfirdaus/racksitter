"""Automatic tests for the rules of RackSitter. No board and no network needed.

Run with: uv run test_racksitter.py
"""

import sys
import tempfile
from datetime import datetime
from pathlib import Path

# The board's rules are plain Python, so the laptop can test them too
BOARD_FOLDER = Path(__file__).parent.parent / "esp32"
sys.path.append(str(BOARD_FOLDER))

import ac_rules
import board_settings
import daily_statistics
import heat_alarm
import laptop_settings
import laptop_temperature
import messages
import monitor
import mqtt_link
import reading_log

# Seconds since the last switch: the compressor has just rested long enough, or not quite
RESTED = board_settings.AC_REST_SECONDS
NOT_RESTED = RESTED - 1


def test_ac_follows_the_two_limits():
    """On at 27, off at 24, and unchanged in between."""
    # room temperature, AC before, AC expected after
    cases = [
        (23, True, False), (24, True, False), (25, True, True), (26, True, True), (27, True, True),
        (23, False, False), (24, False, False), (25, False, False), (26, False, False), (27, False, True),
    ]
    for temperature, before, expected in cases:
        result = ac_rules.decide_ac(before, temperature, 27, 24, RESTED)
        assert result == expected, f"{temperature} degrees, AC was {before}, got {result}"


def test_ac_rests_between_switches():
    """Nothing may switch the AC during its rest."""
    assert ac_rules.decide_ac(False, 35, 27, 24, NOT_RESTED) is False
    assert ac_rules.decide_ac(True, 10, 27, 24, NOT_RESTED) is True
    assert ac_rules.decide_ac(False, None, 27, 24, NOT_RESTED) is False


def test_broken_sensor_turns_ac_on():
    """Without a room temperature the servers are kept cool."""
    assert ac_rules.decide_ac(False, None, 27, 24, RESTED) is True
    assert ac_rules.decide_ac(True, None, 27, 24, RESTED) is True


def test_limits():
    """Sensible limits are accepted, everything else is refused."""
    for on_limit, off_limit in [(27, 24), (32, 15), (22, 21), (25.5, 24.5)]:
        assert ac_rules.limits_make_sense(on_limit, off_limit), (on_limit, off_limit)

    refused = [
        (24, 27), (25, 25), (33, 24), (27, 14), (None, 24), ("27", 24), (27, True), (float("nan"), 24),
    ]
    for on_limit, off_limit in refused:
        assert not ac_rules.limits_make_sense(on_limit, off_limit), (on_limit, off_limit)


def test_darkness():
    """A room that stays dark long enough means everybody left. Light starts the count again."""
    dark_since = ac_rules.update_dark_since(None, 2, now=1000)
    assert dark_since == 1000
    dark_since = ac_rules.update_dark_since(dark_since, 3, now=1003)
    assert dark_since == 1000
    assert ac_rules.everybody_left(dark_since, now=1000 + board_settings.DARK_SECONDS - 1) is False
    assert ac_rules.everybody_left(dark_since, now=1000 + board_settings.DARK_SECONDS) is True

    assert ac_rules.update_dark_since(dark_since, 14, now=1600) is None
    assert ac_rules.everybody_left(None, now=9999) is False


def test_messages_to_the_board():
    """Good messages are read, broken ones give None."""
    good = messages.read_server_message('{"temperature": 76.1, "too_hot": true}')
    assert good == {"temperature": 76.1, "too_hot": True}
    assert messages.read_limits_message('{"on": 26, "off": 23}') == {"on": 26, "off": 23}
    assert messages.read_mode_message("people") == "people"

    for bad in ["", "hello", "[1, 2]", "5", "null", "{}", '{"temperature": "hot"}', '{"on": 20, "off": 25}']:
        assert messages.read_server_message(bad) is None, bad
        assert messages.read_limits_message(bad) is None, bad
        assert messages.read_mode_message(bad) is None, bad


def test_heat_alarm():
    """Three hot readings in a row start the alarm. It ends 5 degrees below the limit."""
    assert heat_alarm.is_too_hot([], 75, False) is False
    assert heat_alarm.is_too_hot([90, 90], 75, False) is False
    assert heat_alarm.is_too_hot([90, 74, 90], 75, False) is False
    assert heat_alarm.is_too_hot([60, 75, 76, 80], 75, False) is True
    assert heat_alarm.is_too_hot([80, 80, 71], 75, True) is True
    assert heat_alarm.is_too_hot([80, 80, 70], 75, True) is False


def test_temperature_conversion():
    """Windows reports tenths of a kelvin. 335.2 kelvin are about 62 degrees Celsius."""
    assert abs(laptop_temperature.kelvin_tenths_to_celsius(3352) - 62.05) < 0.1


def test_log_and_statistics():
    """Rows can be saved, found in nested folders and summarized, even with damaged cells."""
    with tempfile.TemporaryDirectory() as folder_name:
        folder = Path(folder_name)
        for month, temperature in [(11, 60.0), (12, 70.0), (12, 80.0)]:
            moment = datetime(2026, month, 5, 9, 30)
            row = reading_log.make_row(moment, temperature, {"temperature": 25, "humidity": None})
            assert reading_log.save_row(folder, moment, row)
        (folder / "notes.txt").write_text("not a log file")

        paths = reading_log.find_csv_files(folder)
        assert [path.name for path in paths] == ["2026-11-05.csv", "2026-12-05.csv"]
        assert reading_log.find_csv_files(folder / "missing") == []

        rows = reading_log.load_rows(paths[1])
        assert len(rows) == 2
        rows += [{"server_temperature": "broken"}, {"server_temperature": "nan"}, {}]
        numbers = daily_statistics.collect_numbers(rows, "server_temperature")
        summary = daily_statistics.summarize(numbers)
        assert summary == {"average": 75.0, "highest": 80.0, "lowest": 70.0, "count": 2}
        assert daily_statistics.summarize(daily_statistics.collect_numbers(rows, "humidity")) is None


def test_report_from_the_board():
    """The laptop accepts a complete report and ignores damaged ones."""
    good = '{"temperature": null, "humidity": 50, "light": 14, "ac_on": true, "mode": "auto"}'
    assert mqtt_link.read_room_message(good)["ac_on"] is True
    for bad in ["", "hello", "[]", "{}", good.replace("50", '"wet"'), good.replace("auto", "party")]:
        assert mqtt_link.read_room_message(bad) is None, bad


def test_problems():
    """Each problem is found, and a healthy system has none."""
    healthy_room = {"temperature": 25, "ac_on": False, "mode": "auto"}
    broken_room = {"temperature": None, "ac_on": True, "mode": "auto"}
    assert monitor.find_problems(60.0, False, healthy_room, 3) == {}
    assert monitor.find_problems(None, False, {}, None) == {}
    assert list(monitor.find_problems(80.0, True, healthy_room, 3)) == ["server hot"]
    assert list(monitor.find_problems(60.0, False, broken_room, 3)) == ["sensor broken"]
    too_long = laptop_settings.BOARD_SILENT_SECONDS + 1
    assert list(monitor.find_problems(60.0, False, {}, too_long)) == ["board silent"]


def run_all_tests():
    """Run every function whose name starts with test_ and return how many passed."""
    passed = 0
    for name, function in list(globals().items()):
        if name.startswith("test_"):
            function()
            print(f"passed: {name}")
            passed += 1
    return passed


if __name__ == "__main__":
    number_passed = run_all_tests()
    print(f"\nAll {number_passed} tests passed.")
