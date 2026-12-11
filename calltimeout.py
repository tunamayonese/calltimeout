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

def countdown(endTime):
    sendNotif("CallTimeOut", "timer started")

    warnings = [warning for warning in (15*60, 5*60, 1*60) if endTime - time.time() > warning]
    sentWarnings = set()

    while True:
        if cancelFile.exists():
            print("\nTimer cancelled")
            sendNotif("CallTimeOut", "Timer cancelled")
            return False

        remaining = int(endTime - time.time())

        if remaining <= 0:
            break

        for warning in warnings:
            if remaining <= warning and warning not in sentWarnings:
                if warning == 15 * 60:
                    sendNotif("CallTimeOut", "15 minutes remaining")
                elif warning == 5 * 60:
                    sendNotif("CallTimeOut", "5 minutes remaining")
                elif warning == 1 * 60:
                    sendNotif("CallTimeOut", "1 minute remaining")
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
    return True

def runWorker():
    state = readState()

    if state is None:
        print("No state found")
        return
    endtime = state["endtime"]
    shouldSleep = state["sleep"]

    try:
        timerFinished = countdown(endtime)

        if not timerFinished:
            return

        if cancelFile.exists():
            print("Timer was cancelled")
            return
        quitDiscord()
        
        if shouldSleep:
            putMacToSleep()
    
    finally:
        clearState()

def startTimer(duration, shouldSleep):
    seconds = parseDuration(duration)

    existingState = readState()
    if existingState is not None:
        pid = existingState.get("pid")
        if pid is not None and isWorkerRunning(pid):
            print("Timer is already running")
            return

        print("Stale state found, clearing")
        clearState()

    if cancelFile.exists():
            cancelFile.unlink()


    stateDir.mkdir(parents=True, exist_ok=True)

    state = {
        "duration": duration,
        "endtime": time.time() + seconds,
        "sleep": shouldSleep
    }

    saveState(state)

    workerCommand = [
        sys.executable,
        str(Path(__file__).resolve()),
        "--worker"
    ]

    try:
        with open(os.devnull, "w") as nullFile:
            worker = subprocess.Popen(
                workerCommand,
                stdin = subprocess.DEVNULL,
                stdout = nullFile,
                stderr = nullFile,
                start_new_session=True
            )

        state["pid"] = worker.pid
        saveState(state)

    except OSError as e:
        clearState()
        print(f"Failed to start worker: {e}")
        return

    print(f"Timer started for {duration}")

    if shouldSleep:
        print("Mac will be put to sleep after the timer ends")

def showStatus():
    state = readState()

    if state is None:
        print("no timer is running")
        return

    pid = state.get("pid")

    if pid is not None and not isWorkerRunning(pid):
        print("worker is no longer running")
        print("Stale state detected, clearing")
        clearState()
        return


    remaining = int(state["endtime"] - time.time())

    if remaining <= 0:
        print("Timer has ended")
        return

    mins, secLeft = divmod(remaining, 60)
    hrs, mins = divmod(mins, 60)

    if hrs > 0:
        display = f"{hrs:02d}:{mins:02d}:{secLeft:02d}"
    else:
        display = f"{mins:02d}:{secLeft:02d}"

    print(f"Time remaining: {display}")
    print(f"Sleep Mac: {'Yes' if state['sleep'] else 'No'}")

def cancelTimer():
    state = readState()
    if state is None:
        print("No timer is running")
        return
    stateDir.mkdir(parents=True, exist_ok=True)
    cancelFile.touch()
    print("cancellation req")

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

def isWorkerRunning(pid):
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True

def clearState():
    if stateFile.exists():
        stateFile.unlink()



def main():
    parser = argparse.ArgumentParser(
        description="Automatically quit discord after a timer"
        )
    parser.add_argument(
        "--worker",
        action="store_true",
        help=argparse.SUPPRESS
    )
    subparsers = parser.add_subparsers(dest="command")

    startparser = subparsers.add_parser(
        "start",
        help="Start the timer"
    )


    startparser.add_argument(
        "duration",
        help="Timer duration such as 10s, 5m, or 2h"
    )
    startparser.add_argument(
        "--sleep",
        action="store_true",
        help="Put Mac to sleep after timer ends"
    )

    subparsers.add_parser(
        "status",
        help="Check the timer status"
    )
    subparsers.add_parser(
        "cancel",
        help="Cancel the timer"
    )

    args = parser.parse_args()

    if args.worker:
        runWorker()
        return
    if args.command == "start":
        try:
            startTimer(args.duration, args.sleep)
        except ValueError as e:
            print(f"Error: {e}")
            sys.exit(1)
    elif args.command == "status":
        showStatus()
    elif args.command == "cancel":
        cancelTimer()
    else:
        parser.print_help()

if __name__ == "__main__":
    main()