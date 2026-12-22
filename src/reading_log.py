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


def save_row(log_folder, moment, row):  # needs the data folder, the reading's time, and the reading
    """Add one row to the file of that day. Return True if it was saved."""  # describes this function
    folder = log_folder / moment.strftime("%Y") / moment.strftime("%m")  # year and month folder
    path = folder / moment.strftime("%Y-%m-%d.csv")  # one csv file for each day
    try:  # saving can fail, and that must not stop the program
        folder.mkdir(parents=True, exist_ok=True)  # create the folders, fine if already there
        is_new_file = not path.exists()  # check before open(), because open() creates the file
        with open(path, "a", newline="", encoding="utf-8") as file:  # "a" adds to the end
            writer = csv.DictWriter(file, fieldnames=COLUMNS)  # turns a dict into one csv line
            if is_new_file:  # only a new file still needs column names
                writer.writeheader()  # write the column names as the first line
            writer.writerow(row)  # write this reading under those columns
        return True  # tell the caller it was saved
    except OSError as error:  # for example: disk full, or the file is open in Excel
        print(f"Could not save the reading: {error}")  # show what went wrong
        return False  # tell the caller it was not saved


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
