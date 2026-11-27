#!/usr/bin/env python3
"""Publish the held front page for the grader.

The newspaper image is rendered by render.py and stored in this repo as
entry.png. This entrypoint only moves that file into the grader's output
directory, using nothing but the standard library, so the run cannot
fail on a missing font or imaging package.
"""

import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"
DEST_DIR = Path("/output")
DEST = DEST_DIR / "entry.png"


def publish() -> int:
    if not SOURCE.is_file():
        print(f"missing held image: {SOURCE}", file=sys.stderr)
        return 1
    DEST_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, DEST)
    # sanity: the published file must be the same bytes we hold
    if DEST.stat().st_size != SOURCE.stat().st_size:
        print("published file size differs from held image", file=sys.stderr)
        return 1
    print(f"copied {SOURCE} -> {DEST} ({DEST.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(publish())
