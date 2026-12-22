"""RackSitter on the laptop: the menu. Run it with: uv run main.py"""

import daily_statistics
import laptop_settings
import monitor
import phone_alert

MENU = """
RackSitter
  1  Watch the server and the room
  2  Show daily statistics
  3  Send a test alert to the phone
  4  Quit"""


def ask_choice(question, choices):
    """Ask until the answer is one of the choices, then return it."""
    while True:
        answer = input(question).strip()
        if answer in choices:
            return answer
        print(f"Please type one of these: {', '.join(choices)}")


def ask_number(question, lowest, highest, default):
    """Ask until the answer is a number in the range. Just Enter returns the default."""
    while True:
        answer = input(f"{question} ({lowest}-{highest}, Enter = {default}): ").strip()
        if answer == "":
            return default
        try:
            number = float(answer)
        except ValueError:
            print("That is not a number.")
            continue
        if lowest <= number <= highest:
            return number
        print(f"Please type a number from {lowest} to {highest}.")


def main():
    """Show the menu until the user quits."""
    while True:
        print(MENU)
        choice = ask_choice("Your choice: ", ["1", "2", "3", "4"])
        if choice == "1":
            hot_limit = ask_number(
                "Alarm when the server chip reaches how many degrees?",
                laptop_settings.LOWEST_HOT_LIMIT,
                laptop_settings.HIGHEST_HOT_LIMIT,
                laptop_settings.DEFAULT_HOT_LIMIT,
            )
            monitor.watch(hot_limit)
        elif choice == "2":
            daily_statistics.print_statistics(laptop_settings.LOG_FOLDER)
        elif choice == "3":
            phone_alert.send_alert("Test: RackSitter can reach your phone")
        else:
            print("Goodbye.")
            return


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):    # Ctrl+C or a closed window at a question
        print("\nGoodbye.")
