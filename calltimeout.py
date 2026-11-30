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