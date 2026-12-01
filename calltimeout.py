import argparse
import re
import subprocess
import sys
import time

def parseDuration(dur):
    match = re.fullmatch(r"(\d+)([smh])", dur.lower())
    if not match:
        raise ValueError("Invalid time format")

    amt = int(match.group(1))
    unit = match.group(2)

    mul = {
        "s": 1,
        "m": 60,
        "h": 3600
    }
    sec = amt * mul[unit]

    if sec <= 0:
        raise ValueError("Positive duration required")

    return sec

def countdown(sec):
    endTime = time.monotonic() + sec

    print("Timer started")
    while True:
        remaining = int(endTime - time.monotonic())

        if remaining <= 0:
            break

        mins,secLeft = divmod(remaining, 60)
        hrs, mins = divmod(mins, 60)

        if hrs > 0:
            display = f"{hrs:02d}:{mins:02d}:{secLeft:02d}"
        else:
            display = f"{mins:02d}:{secLeft:02d}"

        print(f"\rTime remaining: {display}", end=" ", flush=True)
        time.sleep(1)

    print("\nTime's up!")

def discordisRunning():
    result = subprocess.run(
        [
            "osascript",
            "-e",
            'application "Discord" is running'
        ],
        capture_output = True,
        text = True
    )

    return result.stdout.strip() == "true"

def quitDiscord():

    print("Closing Discord...")

    result = subprocess.run(
        [
            "osascript",
            "-e",
            'tell application "Discord" to quit'
        ],
        capture_output = True,
        text = True
    )

    if result.returncode == 0:
        print("Discord Closed")
    else:
        print("Failed to close Discord")
        print(result.stderr)
