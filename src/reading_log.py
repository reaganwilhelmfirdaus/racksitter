"""Save every reading to a csv file and find the files again.

There is one file per day, in a folder per year and month: data/2026/12/2026-12-22.csv
"""

import csv

COLUMNS = ["time", "server_temperature", "room_temperature", "humidity", "light", "ac_on", "mode"]


def make_row(moment, server_temperature, room):
    """Return one reading as a dict. room is the board's last report, or {} if there is none."""
    return {
        "time": moment.strftime("%Y-%m-%d %H:%M:%S"),
        "server_temperature": server_temperature,
        "room_temperature": room.get("temperature"),
        "humidity": room.get("humidity"),
        "light": room.get("light"),
        "ac_on": room.get("ac_on"),
        "mode": room.get("mode"),
    }


def save_row(log_folder, moment, row):
    """Add one row to the file of that day. Return True if it was saved."""
    folder = log_folder / moment.strftime("%Y") / moment.strftime("%m")
    path = folder / moment.strftime("%Y-%m-%d.csv")
    try:
        folder.mkdir(parents=True, exist_ok=True)
        is_new_file = not path.exists()
        with open(path, "a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=COLUMNS)
            if is_new_file:
                writer.writeheader()
            writer.writerow(row)
        return True
    except OSError as error:           # for example: disk full, or the file is open in Excel
        print(f"Could not save the reading: {error}")
        return False


def find_csv_files(path):
    """Return a list of all csv files at this path, including every folder inside it.

    Recursion fits here because a folder can contain folders, which is the same problem again,
    only smaller.
    """
    if path.is_file():                 # base case: a file contains nothing more to search
        if path.suffix == ".csv":
            return [path]
        return []

    found = []
    if path.is_dir():
        for item in sorted(path.iterdir()):
            found += find_csv_files(item)
    return found


def load_rows(path):
    """Return the rows of one csv file as a list of dicts, or [] if it cannot be read."""
    try:
        with open(path, newline="", encoding="utf-8") as file:
            return list(csv.DictReader(file))
    except (OSError, UnicodeDecodeError, csv.Error) as error:
        print(f"Skipped {path.name}: {error}")
        return []
