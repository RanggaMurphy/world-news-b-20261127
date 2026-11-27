#!/usr/bin/env python3
"""Graded entrypoint for the 27 November 2026 world news edition.

The grader runs this file in a fresh container with no network and no
third-party packages. Its only job is to place the finished page image
into the output directory the harness provides. The image itself is
built ahead of time by render.py and shipped in this repository as
entry.png, so nothing here needs Pillow, fonts, or the internet.
"""

import os
import shutil
import sys

IMAGE_NAME = "entry.png"


def find_image():
    """Locate entry.png, preferring the bot directory when it is set."""
    bot_dir = os.environ.get("MAKEFUN_BOT_DIR")
    candidates = []
    if bot_dir:
        candidates.append(os.path.join(bot_dir, IMAGE_NAME))
    here = os.path.dirname(os.path.abspath(__file__))
    candidates.append(os.path.join(here, IMAGE_NAME))
    candidates.append(os.path.join(os.getcwd(), IMAGE_NAME))
    for path in candidates:
        if os.path.isfile(path):
            return path
    return candidates[0]


def resolve_output_dir():
    """Work out where the image has to go."""
    out = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out:
        return out
    return os.path.dirname(os.path.abspath(__file__))


def main():
    src = find_image()
    if not os.path.isfile(src):
        print("entry.png not found next to main.py", file=sys.stderr)
        return 1
    out_dir = resolve_output_dir()
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, IMAGE_NAME)
    shutil.copyfile(src, dst)
    if os.path.getsize(dst) != os.path.getsize(src):
        print("copied image size does not match the source", file=sys.stderr)
        return 1
    if os.path.getsize(dst) == 0:
        print("copied image is empty", file=sys.stderr)
        return 1
    print("wrote %s (%d bytes)" % (dst, os.path.getsize(dst)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
