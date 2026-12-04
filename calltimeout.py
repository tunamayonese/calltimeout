import json
import os
from pathlib import Path
import argparse
import re
import subprocess
import sys
import time

stateDir = Path.home() / ".calltimeout"
stateFile = stateDir / "state.json"
cancelFile = stateDir / "cancel"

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

    warnings = [warning for warning in (15 * 60, 5 * 60) if sec > warning]
    sentWarnings = set()

    sendNotif("CallTimeOut", "timer started")

    while True:
        remaining = int(endTime - time.monotonic())

        if remaining <= 0:
            break

        for warning in warnings:
            if remaining <= warning and warning not in sentWarnings:
                if warning == 15 * 60:
                    sendNotif("CallTimeOut", "15 minutes remaining")
                elif warning == 5 * 60:
                    sendNotif("CallTimeOut", "5 minutes remaining")
                sentWarnings.add(warning)

        mins,secLeft = divmod(remaining, 60)
        hrs, mins = divmod(mins, 60)

        if hrs > 0:
            display = f"{hrs:02d}:{mins:02d}:{secLeft:02d}"
        else:
            display = f"{mins:02d}:{secLeft:02d}"

        print(f"\rTime remaining: {display}", end=" ", flush=True)
        time.sleep(1)

    print("\nTime out")
    sendNotif("CallTimeOut", "Time out")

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

def sendNotif(title, message):
    script = f'display notification "{message}" with title "{title}"'

    subprocess.run(
        ["osascript", "-e", script],
        check=False
    )

def putMacToSleep():
    print("Putting Mac to sleep...")

    subprocess.run(
        ["pmset", "sleepnow"],
        check=False
    )


def saveState(state):
    stateDir.mkdir(parents=True, exist_ok=True)
    with stateFile.open("w") as f:
        json.dump(state, f)

def readState():
    if not stateFile.exists():
        return None
    try:
        with stateFile.open("r") as f:
            return json.load(f)
    except(json.JSONDecodeError, OSError):
        return None

def clearState():
    if stateFile.exists():
        stateFile.unlink()
    if cancelFile.exists():
        cancelFile.unlink()
        


def main():
    parser = argparse.ArgumentParser(
        description="Automatically quit discord after a timer"
        )
    parser.add_argument(
        "duration",
        help="Timer duration such as 10s, 5m, or 2h"
    )
    parser.add_argument(
        "--sleep",
        action="store_true",
        help="Put Mac to sleep after timer ends"
    )
    args = parser.parse_args()
    try:
        totalSec = parseDuration(args.duration)

    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)

    if discordisRunning():
        print("discord is running")
    else:
        print("discord is not running")

    print(f"Timer set for {args.duration}")

    try:
        countdown(totalSec)
    except KeyboardInterrupt:
        print("\nTimer interrupted")
        sys.exit(0)

    quitDiscord()
    if args.sleep:
        putMacToSleep()

if __name__ == "__main__":
    main()