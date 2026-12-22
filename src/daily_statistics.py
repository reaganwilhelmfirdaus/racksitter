"""Calculate the average, highest and lowest value of each day."""

import math

import reading_log

MEASUREMENTS = {
    "server_temperature": "Server (C)",
    "room_temperature": "Room (C)",
    "humidity": "Humidity (%)",
}


def collect_numbers(rows, column):
    """Return all usable numbers of one column. Empty and damaged cells are skipped."""
    numbers = []
    for row in rows:
        try:
            number = float(row[column])
        except (KeyError, TypeError, ValueError):
            continue
        if math.isfinite(number):      # "nan" would spoil the average of the whole day
            numbers.append(number)
    return numbers


def summarize(numbers):
    """Return {"average", "highest", "lowest", "count"}, or None if the list is empty."""
    if not numbers:
        return None
    return {
        "average": sum(numbers) / len(numbers),
        "highest": max(numbers),
        "lowest": min(numbers),
        "count": len(numbers),
    }


def print_statistics(log_folder):
    """Print a small table for every day that has a log file. Return the number of days."""
    paths = reading_log.find_csv_files(log_folder)
    if not paths:
        print("No readings saved yet. Start watching first.")
        return 0

    for path in paths:
        rows = reading_log.load_rows(path)
        print(f"\n{path.stem}   ({len(rows)} readings)")
        print(f"  {'':<14}{'average':>9}{'highest':>9}{'lowest':>9}")
        for column, title in MEASUREMENTS.items():
            summary = summarize(collect_numbers(rows, column))
            if summary is None:
                print(f"  {title:<14}  no data")
            else:
                print(
                    f"  {title:<14}{summary['average']:>9.1f}"
                    f"{summary['highest']:>9.1f}{summary['lowest']:>9.1f}"
                )
    return len(paths)
