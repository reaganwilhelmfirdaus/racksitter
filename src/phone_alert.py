"""Send a notification to the phone with the free service ntfy (https://ntfy.sh)."""

import urllib.request

import laptop_settings


def send_alert(text):
    """Send one notification. Return False if it should be tried again."""
    print(f"ALERT: {text}")
    config = laptop_settings.laptop_config
    if config is None:
        return True                    # not set up, so trying again would not help

    request = urllib.request.Request(
        f"https://ntfy.sh/{config.NTFY_TOPIC}",
        data=text.encode("utf-8"),
        headers={"Title": "RackSitter", "Priority": "high"},
    )
    try:
        with urllib.request.urlopen(request, timeout=10):
            print("Phone alert sent")
            return True
    except (OSError, ValueError) as error:   # no internet, or a wrong address
        print(f"Phone alert not sent: {error}")
        return False
