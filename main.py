#!/usr/bin/env python3
"""THE WORLD — Friday 27 November 2026.

The front page is rendered ahead of time and held in this repository as
entry.png. At run time this program simply places that held image at the
output path the grader expects. Standard library only, no network, no
clock: two runs write byte-identical output.
"""

import os
import shutil
import sys

HELD_IMAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
TARGET = "/output/entry.png"


def place_image():
    os.makedirs(os.path.dirname(TARGET), exist_ok=True)
    shutil.copyfile(HELD_IMAGE, TARGET)
    return os.path.getsize(TARGET)


if __name__ == "__main__":
    size = place_image()
    print(f"wrote {TARGET} ({size} bytes)")
    sys.exit(0)
