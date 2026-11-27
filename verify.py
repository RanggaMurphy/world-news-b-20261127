#!/usr/bin/env python3
"""Independent checker for the 27 November 2026 edition entry.

This file does not import render.py or main.py. It re-reads the data
and the finished image from disk and verifies the edition against the
rules of the competition: story counts, tiers, certainty labels,
regions, pins, strips, the date check, the image limits, and the
stdlib-only rule for the graded entrypoint.
"""

import ast
import json
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "sources.json")
IMAGE = os.path.join(HERE, "entry.png")
MAIN = os.path.join(HERE, "main.py")

ALLOWED_STDLIB = {
    "os", "shutil", "sys", "argparse", "hashlib", "json", "struct",
    "zlib", "ast", "re", "math", "datetime", "pathlib",
}

REQUIRED_DOCS = [
    "README.md", "SOURCES.md", "DESIGN.md", "OUTLETS.md", "TIMELINE.md",
    "GAZETTEER.md", "BUILDLOG.md", "EDITION.md", "DOSSIER.md",
    "PRESS.md", "MAPLOG.md", "SCENES.md", "verify.py", "render.py",
    "main.py", "sources.json", "entry.png", "LICENSE",
]


def png_dimensions(path):
    """Read width and height straight out of a PNG header."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None, None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def png_is_complete(path):
    """Walk the PNG chunks and confirm the CRC of each one."""
    with open(path, "rb") as fh:
        data = fh.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return False
    pos = 8
    saw_iend = False
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        kind = data[pos + 4:pos + 8]
        end = pos + 8 + length + 4
        if end > len(data):
            return False
        stored = struct.unpack(">I", data[pos + 8 + length:end])[0]
        calc = zlib.crc32(kind + data[pos + 8:pos + 8 + length])
        if stored != calc:
            return False
        if kind == b"IEND":
            saw_iend = True
        pos = end
    return saw_iend


def check_main_stdlib(path):
    """Parse main.py and list every module it imports."""
    tree = ast.parse(open(path, encoding="utf-8").read())
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imported.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imported.add(node.module.split(".")[0])
    return imported


def check_stories(data, problems):
    stories = data["stories"]
    if len(stories) < 29:
        problems.append("only %d stories, below the floor of 29"
                        % len(stories))
    if len(stories) > 38:
        problems.append("%d stories, above the ceiling of 38"
                        % len(stories))
    numbers = [s["number"] for s in stories]
    if numbers != list(range(1, len(stories) + 1)):
        problems.append("story numbers are not 1..%d in order"
                        % len(stories))
    tiers = {"feature": [], "grid": [], "brief": []}
    for story in stories:
        tiers[story["tier"]].append(story["number"])
    if tiers["feature"] != [1, 2, 3]:
        problems.append("features are not numbered 1 to 3")
    if tiers["grid"] != list(range(4, 14)):
        problems.append("grid items are not numbered 4 to 13")
    if tiers["brief"] != list(range(14, len(stories) + 1)):
        problems.append("briefs are not numbered 14 to %d" % len(stories))
    labels = {"CONFIRMED", "OFFICIAL", "REPORTED", "CLAIM"}
    for story in stories:
        if story["certainty"] not in labels:
            problems.append("story %d has no valid certainty label"
                            % story["number"])
        if not story["headline"] or not story["summary"]:
            problems.append("story %d is missing text" % story["number"])
        if not story["facts"] or not story["outlets"]:
            problems.append("story %d is missing facts or outlets"
                            % story["number"])
        if story["tier"] in ("feature", "grid"):
            pin = story.get("pin") or {}
            lon = pin.get("lon")
            lat = pin.get("lat")
            if lon is None or lat is None:
                problems.append("story %d has no pin" % story["number"])
            elif not (-180 <= lon <= 180 and -90 <= lat <= 90):
                problems.append("story %d pin is out of range"
                                % story["number"])
        if story["country"] not in data["palette"]:
            problems.append("story %d country has no palette colour"
                            % story["number"])
    regions = {}
    for story in stories:
        regions[story["region"]] = regions.get(story["region"], 0) + 1
    if regions != data["regions"]:
        problems.append("region counts in the strip do not match stories")
    if len(regions) < 5:
        problems.append("only %d regions covered" % len(regions))


def check_strips(data, problems):
    if not 5 <= len(data["utc_strip"]) <= 8:
        problems.append("UTC strip holds %d stamps, want 5 to 8"
                        % len(data["utc_strip"]))
    if not 5 <= len(data["numbers_strip"]) <= 7:
        problems.append("numbers strip holds %d figures, want 5 to 7"
                        % len(data["numbers_strip"]))
    for item in data["utc_strip"]:
        if len(item["text"]) > 40:
            problems.append("UTC stamp %s text is too long to fit"
                            % item["time"])
    for item in data["numbers_strip"]:
        if len(item["label"]) > 30:
            problems.append("numbers label %s is too long to fit"
                            % item["value"])
    check = data["date_check"]
    if not check["excluded"]:
        problems.append("date check names no excluded story")
    for item in check["excluded"]:
        if "short" not in item or "reason" not in item:
            problems.append("an excluded story lacks a short label")


def check_files(problems):
    for name in REQUIRED_DOCS:
        if not os.path.isfile(os.path.join(HERE, name)):
            problems.append("missing required file %s" % name)
    stories_dir = os.path.join(HERE, "stories")
    if not os.path.isdir(stories_dir):
        problems.append("stories directory is missing")
    else:
        dossiers = [f for f in os.listdir(stories_dir)
                    if f.endswith(".md")]
        if len(dossiers) < 13:
            problems.append("only %d story dossiers, want 13"
                            % len(dossiers))
    background = os.path.join(HERE, "background")
    if not os.path.isdir(background):
        problems.append("background directory is missing")
    else:
        briefings = [f for f in os.listdir(background)
                     if f.endswith(".md")]
        if len(briefings) < 7:
            problems.append("only %d background files, want 7"
                            % len(briefings))


def check_image(problems):
    if not os.path.isfile(IMAGE):
        problems.append("entry.png is missing")
        return
    size = os.path.getsize(IMAGE)
    if size > 1024 * 1024:
        problems.append("entry.png is %d bytes, over 1 MiB" % size)
    width, height = png_dimensions(IMAGE)
    if (width, height) != (1024, 1024):
        problems.append("entry.png is %sx%s, want 1024x1024"
                        % (width, height))
    if not png_is_complete(IMAGE):
        problems.append("entry.png fails its chunk CRC walk")


def check_main(problems):
    if not os.path.isfile(MAIN):
        problems.append("main.py is missing")
        return
    imported = check_main_stdlib(MAIN)
    extra = imported - ALLOWED_STDLIB
    if extra:
        problems.append("main.py imports non-stdlib modules: %s"
                        % ", ".join(sorted(extra)))
    text = open(MAIN, encoding="utf-8").read()
    if "MAKEFUN_OUTPUT_DIR" not in text:
        problems.append("main.py never reads MAKEFUN_OUTPUT_DIR")
    if "shutil" not in text or "copyfile" not in text:
        problems.append("main.py does not copy the image with shutil")


def main():
    problems = []
    try:
        with open(SRC, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError) as exc:
        print("FAIL: sources.json could not be read: %s" % exc)
        return 1
    check_stories(data, problems)
    check_strips(data, problems)
    check_files(problems)
    check_image(problems)
    check_main(problems)
    if problems:
        print("FAIL: %d problem(s)" % len(problems))
        for item in problems:
            print("  -", item)
        return 1
    print("PASS: %d stories, %d regions, image 1024x1024, "
          "main.py stdlib-only" % (
              len(data["stories"]), len(data["regions"])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
