#!/usr/bin/env python3
"""Draw the one-page newspaper for the 27 November 2026 world news edition.

This module is the build-time renderer. It reads sources.json, lays out a
single 1024 by 1024 page on cream paper, and writes entry.png. It is not
the graded entrypoint: main.py is the only file the grader runs, and it
only copies the finished image. Pillow is used here at build time only.
"""

import argparse
import hashlib
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_PATH = os.path.join(HERE, "sources.json")
OUT_PATH = os.path.join(HERE, "entry.png")

PAGE = 1024
CREAM = (247, 241, 227)
PAPER_EDGE = (232, 222, 200)
INK = (24, 22, 18)
MUTED = (96, 90, 78)
RED = (178, 34, 34)
RED_DARK = (139, 0, 0)
BLACK = (12, 12, 12)
WHITE = (255, 255, 255)
SEA = (214, 231, 238)
LAND = (232, 214, 178)
LAND_EDGE = (160, 140, 100)
PANEL = (255, 252, 244)
LINE = (196, 186, 164)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")

_FONT_CACHE = {}


def font(path, size):
    key = (path, size)
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(path, size)
    return _FONT_CACHE[key]


def serif(size, bold=False):
    return font(SERIF_B if bold else SERIF, size)


def sans(size, bold=False):
    return font(SANS_B if bold else SANS, size)


def text_w(draw, text, fnt):
    left, top, right, bottom = draw.textbbox((0, 0), text, font=fnt)
    return right - left


def text_h(draw, text, fnt):
    left, top, right, bottom = draw.textbbox((0, 0), text, font=fnt)
    return bottom - top


def wrap(draw, text, fnt, width):
    """Split text into lines that fit inside width pixels."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if text_w(draw, trial, fnt) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            if text_w(draw, word, fnt) <= width:
                current = word
            else:
                chunk = ""
                for ch in word:
                    if text_w(draw, chunk + ch, fnt) <= width:
                        chunk += ch
                    else:
                        lines.append(chunk)
                        chunk = ch
                current = chunk
    if current:
        lines.append(current)
    return lines


def draw_wrapped(draw, text, fnt, x, y, width, fill, spacing=2):
    """Draw wrapped lines, return the y just below the last line."""
    lines = wrap(draw, text, fnt, width)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += text_h(draw, line, fnt) + spacing
    return y


def draw_centred(draw, text, fnt, cx, y, fill):
    w = text_w(draw, text, fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)
    return y + text_h(draw, text, fnt)


# ---------------------------------------------------------------------------
# Landmass outlines, coarse hand-drawn lon/lat polygons.
# Each polygon is a list of (longitude, latitude) pairs, ordered so the
# shape reads as the real continent at a glance: North America with its
# Arctic archipelago edge, Greenland, South America, Africa, Eurasia,
# the British Isles, Japan, the Indonesian islands, Madagascar, Australia,
# New Zealand, Iceland, Cuba, and a sliver of Antarctica.
# ---------------------------------------------------------------------------

NORTH_AMERICA = [
    (-168, 66), (-165, 60), (-158, 58), (-152, 60), (-140, 60), (-135, 57),
    (-130, 54), (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24),
    (-105, 20), (-97, 16), (-94, 17), (-90, 14), (-86, 12), (-83, 9),
    (-79, 9), (-81, 13), (-84, 16), (-87, 15), (-88, 18), (-90, 21),
    (-91, 19), (-96, 19), (-97, 26), (-93, 30), (-89, 30), (-84, 30),
    (-81, 25), (-80, 32), (-76, 35), (-74, 40), (-70, 42), (-68, 44),
    (-66, 45), (-60, 47), (-55, 47), (-60, 50), (-65, 58), (-68, 55),
    (-72, 58), (-78, 62), (-85, 66), (-92, 66), (-95, 69), (-110, 68),
    (-125, 70), (-140, 70), (-155, 71), (-165, 68),
]

GREENLAND = [
    (-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68), (-22, 70),
    (-20, 74), (-25, 76), (-35, 78), (-55, 80), (-62, 76), (-58, 70),
]

SOUTH_AMERICA = [
    (-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
    (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50), (-70, -54),
    (-66, -55), (-65, -50), (-62, -45), (-57, -40), (-52, -33), (-48, -28),
    (-41, -23), (-39, -17), (-35, -9), (-35, -6), (-40, -3), (-44, -2),
    (-50, 0), (-53, 4), (-58, 6), (-62, 9), (-68, 11), (-72, 12),
    (-76, 10),
]

AFRICA = [
    (-17, 15), (-17, 21), (-15, 27), (-10, 31), (-5, 35), (0, 36),
    (10, 37), (11, 34), (19, 32), (25, 32), (30, 31), (32, 31),
    (34, 28), (35, 23), (37, 18), (39, 15), (41, 11), (43, 11),
    (46, 11), (51, 11), (51, 5), (48, 0), (42, -5), (40, -10),
    (40, -15), (36, -20), (33, -26), (28, -32), (20, -35), (17, -32),
    (15, -27), (12, -18), (13, -12), (12, -6), (9, -1), (9, 4),
    (4, 6), (-2, 5), (-8, 5), (-13, 8), (-17, 12),
]

EURASIA = [
    (-9, 37), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (0, 50),
    (3, 53), (7, 54), (8, 57), (10, 59), (5, 60), (6, 62),
    (12, 65), (18, 69), (25, 71), (32, 70), (40, 68), (48, 68),
    (55, 69), (62, 69), (68, 70), (73, 72), (78, 72), (85, 73),
    (92, 75), (100, 77), (108, 74), (113, 73), (120, 73), (128, 72),
    (135, 71), (142, 72), (150, 70), (158, 69), (165, 66), (173, 64),
    (178, 65), (178, 62), (170, 60), (162, 57), (158, 52), (156, 50),
    (150, 59), (142, 58), (141, 52), (140, 45), (138, 40), (135, 34),
    (132, 35), (129, 38), (127, 39), (126, 37), (122, 38), (120, 34),
    (121, 28), (118, 24), (114, 22), (110, 20), (108, 18), (106, 10),
    (104, 9), (103, 7), (101, 7), (100, 9), (98, 12), (97, 15),
    (94, 17), (92, 21), (89, 22), (87, 21), (85, 19), (82, 16),
    (80, 13), (79, 9), (77, 8), (75, 11), (73, 16), (70, 20),
    (67, 23), (65, 25), (61, 25), (58, 25), (56, 26), (52, 25),
    (50, 26), (48, 29), (47, 30), (44, 31), (42, 32), (40, 33),
    (36, 36), (30, 36), (27, 36), (23, 36), (22, 37), (20, 39),
    (19, 41), (18, 40), (16, 39), (15, 38), (14, 42), (13, 45),
    (12, 45), (10, 44), (8, 44), (6, 43), (3, 43), (0, 39),
    (-1, 38), (-2, 37), (-5, 36), (-6, 36),
]

BRITAIN = [
    (-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53),
    (1, 51), (-2, 50),
]

IRELAND = [
    (-10, 52), (-8, 51), (-6, 52), (-6, 54), (-8, 55), (-10, 54),
    (-10, 52),
]

ICELAND = [
    (-22, 64), (-18, 63), (-14, 64), (-15, 66), (-19, 66), (-22, 65),
    (-24, 65),
]

JAPAN = [
    (130, 31), (132, 33), (135, 34), (137, 35), (139, 36), (140, 38),
    (141, 40), (142, 42), (143, 44), (145, 44), (143, 42), (141, 39),
    (140, 36), (138, 35), (136, 33), (133, 34), (131, 32),
]

SUMATRA = [
    (95, 5), (98, 3), (101, 0), (104, -3), (106, -6),
    (103, -5), (100, -1), (97, 3),
]

JAVA = [
    (105, -6), (108, -7), (111, -7), (114, -8), (114, -9),
    (111, -8), (108, -8), (105, -7),
]

BORNEO = [
    (109, 1), (111, 2), (114, 3), (117, 4), (119, 1), (118, -2),
    (116, -4), (113, -3), (110, -1),
]

SULAWESI = [
    (119, 0), (121, 1), (123, 0), (121, -2), (120, -3), (119, -1),
]

NEW_GUINEA = [
    (131, -1), (135, -2), (138, -3), (141, -3), (141, -6), (138, -8),
    (135, -8), (132, -5), (131, -2),
]

PHILIPPINES = [
    (120, 18), (122, 18), (122, 16), (121, 14), (122, 11), (124, 10),
    (126, 7), (124, 6), (122, 7), (121, 10), (120, 13), (120, 16),
]

SRI_LANKA = [(80, 9), (81, 8), (80, 6), (79, 8)]

TAIWAN = [(120, 22), (121, 23), (121, 25), (120, 25)]

MADAGASCAR = [
    (44, -16), (47, -15), (50, -16), (50, -20), (47, -24),
    (45, -25), (43, -22), (43, -18),
]

AUSTRALIA = [
    (114, -22), (113, -26), (115, -32), (118, -35), (124, -33),
    (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
    (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
    (146, -19), (142, -15), (142, -11), (139, -17), (136, -15),
    (135, -12), (132, -11), (130, -13), (126, -14), (122, -17),
    (118, -20),
]

NEW_ZEALAND = [
    (167, -45), (169, -43), (171, -42), (173, -41), (175, -38),
    (177, -38), (178, -37), (176, -39), (174, -41), (172, -43),
    (169, -44), (167, -46),
]

CUBA = [
    (-85, 22), (-82, 23), (-79, 23), (-76, 21), (-74, 20),
    (-77, 21), (-80, 22), (-83, 22),
]

ANTARCTICA = [
    (-180, -70), (-120, -72), (-60, -70), (0, -70), (60, -68),
    (120, -66), (180, -65), (180, -78), (-180, -78),
]

LANDMASSES = [
    NORTH_AMERICA, GREENLAND, SOUTH_AMERICA, AFRICA, EURASIA,
    BRITAIN, IRELAND, ICELAND, JAPAN, SUMATRA, JAVA, BORNEO,
    SULAWESI, NEW_GUINEA, PHILIPPINES, SRI_LANKA, TAIWAN,
    MADAGASCAR, AUSTRALIA, NEW_ZEALAND, CUBA, ANTARCTICA,
]


# ---------------------------------------------------------------------------
# Small program-drawn scenes. Every scene is a simple vector sketch in a
# flat colour style: a sky band, a ground line, and one or two recognisable
# shapes for the story's subject. No photographs are used anywhere.
# ---------------------------------------------------------------------------

SKY = (222, 232, 238)
SEA_BLUE = (158, 196, 214)
GROUND = (226, 214, 186)


def scene_sky(draw, box, sky=SKY, ground=GROUND):
    x0, y0, x1, y1 = box
    draw.rectangle([x0, y0, x1, y1], fill=sky)
    draw.rectangle([x0, y1 - (y1 - y0) // 4, x1, y1], fill=ground)


def scene_summit(draw, box):
    x0, y0, x1, y1 = box
    scene_sky(draw, box)
    w, h = x1 - x0, y1 - y0
    bx, by = x0 + w * 0.12, y0 + h * 0.38
    bw, bh = w * 0.76, h * 0.48
    draw.rectangle([bx, by, bx + bw, by + bh], fill=(226, 222, 210),
                   outline=(90, 84, 70))
    draw.polygon([(bx - 4, by), (bx + bw / 2, by - h * 0.22),
                  (bx + bw + 4, by)], fill=(120, 110, 90))
    for i in range(5):
        cx = bx + bw * (0.12 + i * 0.19)
        draw.rectangle([cx, by + bh * 0.18, cx + 3, by + bh * 0.95],
                       fill=(90, 84, 70))
    for i, fx in enumerate((0.22, 0.5, 0.78)):
        px = x0 + w * fx
        draw.line([(px, y0 + h * 0.10), (px, y0 + h * 0.26)],
                  fill=(60, 60, 60), width=2)
        draw.rectangle([px, y0 + h * 0.10, px + 12, y0 + h * 0.20],
                       fill=((31, 78, 121), (178, 34, 34), (14, 122, 62))[i])


def scene_tanker(draw, box):
    x0, y0, x1, y1 = box
    scene_sky(draw, box, sky=(232, 228, 210), ground=SEA_BLUE)
    w, h = x1 - x0, y1 - y0
    draw.polygon([(x0 + w * 0.10, y1 - h * 0.45),
                  (x0 + w * 0.88, y1 - h * 0.45),
                  (x0 + w * 0.80, y1 - h * 0.25),
                  (x0 + w * 0.18, y1 - h * 0.25)], fill=(122, 44, 36))
    draw.rectangle([x0 + w * 0.60, y1 - h * 0.62, x0 + w * 0.78,
                    y1 - h * 0.45], fill=(240, 238, 230),
                   outline=(90, 84, 70))
    draw.line([(x0 + w * 0.68, y1 - h * 0.62), (x0 + w * 0.68,
              y1 - h * 0.72)], fill=(60, 60, 60), width=2)
    for k in range(3):
        yy = y1 - h * (0.16 - k * 0.04)
        draw.arc([x0 + w * 0.06, yy, x0 + w * 0.94, yy + 10],
                 start=200, end=340, fill=(255, 255, 255), width=2)
    cx, cy = x0 + w * 0.30, y0 + h * 0.22
    for r, col in ((10, (255, 200, 60)), (6, (255, 140, 40))):
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)


def scene_podium(draw, box):
    x0, y0, x1, y1 = box
    scene_sky(draw, box)
    w, h = x1 - x0, y1 - y0
    draw.rectangle([x0 + w * 0.30, y1 - h * 0.45, x0 + w * 0.70,
                    y1 - h * 0.14], fill=(90, 70, 60))
    draw.rectangle([x0 + w * 0.30, y1 - h * 0.52, x0 + w * 0.70,
                    y1 - h * 0.45], fill=(120, 96, 80))
    draw.ellipse([x0 + w * 0.44, y0 + h * 0.16, x0 + w * 0.56,
                  y0 + h * 0.30], fill=(232, 196, 160))
    draw.polygon([(x0 + w * 0.42, y0 + h * 0.30),
                  (x0 + w * 0.58, y0 + h * 0.30),
                  (x0 + w * 0.62, y1 - h * 0.52),
                  (x0 + w * 0.38, y1 - h * 0.52)], fill=(52, 68, 96))
    for i, fx in enumerate((0.16, 0.84)):
        px = x0 + w * fx
        draw.line([(px, y0 + h * 0.12), (px, y0 + h * 0.42)],
                  fill=(60, 60, 60), width=2)
        draw.rectangle([px, y0 + h * 0.12, px + 13, y0 + h * 0.24],
                       fill=((31, 78, 121), (178, 34, 34))[i])


def scene_drones(draw, box):
    x0, y0, x1, y1 = box
    scene_sky(draw, box, sky=(38, 44, 66), ground=(52, 48, 44))
    w, h = x1 - x0, y1 - y0
    draw.ellipse([x0 + w * 0.80, y0 + h * 0.08, x0 + w * 0.92,
                  y0 + h * 0.22], fill=(240, 230, 190))
    for i, (fx, fy, s) in enumerate(((0.20, 0.30, 7), (0.45, 0.18, 9),
                                     (0.65, 0.38, 6), (0.32, 0.55, 8))):
        cx, cy = x0 + w * fx, y0 + h * fy
        draw.line([(cx - s, cy), (cx + s, cy)], fill=(230, 230, 230),
                  width=2)
        draw.line([(cx, cy - s // 2), (cx, cy + s // 2)],
                  fill=(230, 230, 230), width=2)
        draw.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(200, 60, 40))
    cx, cy = x0 + w * 0.78, y1 - h * 0.30
    for r, col in ((12, (255, 200, 60)), (7, (255, 120, 30))):
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)


def scene_city_smoke(draw, box):
    x0, y0, x1, y1 = box
    scene_sky(draw, box, sky=(228, 222, 200), ground=(200, 190, 170))
    w, h = x1 - x0, y1 - y0
    for i, (fx, fh, fw) in enumerate(((0.08, 0.42, 0.18), (0.30, 0.55, 0.20),
                                      (0.54, 0.38, 0.16), (0.74, 0.50, 0.20))):
        bx = x0 + w * fx
        draw.rectangle([bx, y1 - h * 0.25 - h * fh, bx + w * fw,
                        y1 - h * 0.25], fill=(150, 140, 122),
                       outline=(90, 84, 70))
    cx, cy = x0 + w * 0.42, y0 + h * 0.30
    for r, col in ((16, (160, 150, 135)), (10, (120, 112, 100)),
                   (6, (90, 84, 76))):
        draw.ellipse([cx - r, cy - r - 8, cx + r, cy + r - 8], fill=col)


def scene_drone_hit(draw, box):
    x0, y0, x1, y1 = box
    scene_sky(draw, box, sky=(226, 226, 214), ground=(210, 200, 180))
    w, h = x1 - x0, y1 - y0
    cx, cy = x0 + w * 0.68, y0 + h * 0.30
    draw.line([(cx - 12, cy), (cx + 12, cy)], fill=(40, 40, 40), width=3)
    draw.line([(cx, cy - 6), (cx, cy + 6)], fill=(40, 40, 40), width=3)
    draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(178, 34, 34))
    bx = x0 + w * 0.10
    draw.rectangle([bx, y1 - h * 0.42, bx + w * 0.34, y1 - h * 0.25],
                   fill=(140, 132, 116), outline=(80, 74, 62))
    draw.polygon([(bx, y1 - h * 0.42), (bx + w * 0.17, y1 - h * 0.56),
                  (bx + w * 0.34, y1 - h * 0.42)], fill=(110, 100, 84))
    ex, ey = x0 + w * 0.30, y0 + h * 0.55
    for r, col in ((11, (255, 200, 60)), (6, (255, 130, 30))):
        draw.ellipse([ex - r, ey - r, ex + r, ey + r], fill=col)


def scene_chart(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle([x0, y0, x1, y1], fill=(244, 248, 244))
    draw.rectangle([x0, y0, x1, y1], outline=LINE)
    w, h = x1 - x0, y1 - y0
    base = y1 - h * 0.22
    bars = [0.25, 0.30, 0.28, 0.42, 0.38, 0.55, 0.72]
    bw = w / (len(bars) * 1.6)
    for i, v in enumerate(bars):
        bx = x0 + w * 0.08 + i * (w * 0.13)
        draw.rectangle([bx, base - h * v, bx + bw, base],
                       fill=(46, 134, 76) if i == len(bars) - 1
                       else (120, 160, 130))
    pts = [(x0 + w * 0.08 + i * (w * 0.13) + bw / 2,
            base - h * v) for i, v in enumerate(bars)]
    draw.line(pts, fill=(178, 34, 34), width=3, joint="curve")
    draw.line([(x0 + w * 0.06, base), (x0 + w * 0.94, base)],
              fill=(80, 80, 80), width=2)


def scene_ballot(draw, box):
    x0, y0, x1, y1 = box
    scene_sky(draw, box)
    w, h = x1 - x0, y1 - y0
    bx, by = x0 + w * 0.30, y0 + h * 0.42
    draw.rectangle([bx, by, bx + w * 0.40, by + h * 0.38],
                   fill=(196, 60, 50), outline=(120, 30, 25))
    draw.rectangle([bx - w * 0.03, by - h * 0.06, bx + w * 0.43,
                    by], fill=(140, 40, 35))
    draw.rectangle([bx + w * 0.15, by - h * 0.10, bx + w * 0.25,
                    by - h * 0.06], fill=(30, 30, 30))
    draw.line([(x0 + w * 0.55, y0 + h * 0.20), (x0 + w * 0.62,
              y0 + h * 0.32), (x0 + w * 0.78, y0 + h * 0.10)],
              fill=(14, 122, 62), width=4, joint="curve")


def scene_stadium(draw, box):
    x0, y0, x1, y1 = box
    scene_sky(draw, box, sky=(30, 90, 60), ground=(46, 120, 70))
    w, h = x1 - x0, y1 - y0
    draw.ellipse([x0 + w * 0.06, y0 + h * 0.10, x0 + w * 0.94,
                  y0 + h * 0.78], outline=(240, 240, 240), width=4)
    draw.ellipse([x0 + w * 0.18, y0 + h * 0.24, x0 + w * 0.82,
                  y0 + h * 0.64], outline=(240, 240, 240), width=2)
    draw.line([(x0 + w * 0.50, y0 + h * 0.24), (x0 + w * 0.50,
              y0 + h * 0.64)], fill=(240, 240, 240), width=2)
    draw.ellipse([x0 + w * 0.46, y0 + h * 0.42, x0 + w * 0.54,
                  y0 + h * 0.50], fill=(255, 255, 255),
                 outline=(120, 80, 40))
    draw.ellipse([x0 + w * 0.47, y0 + h * 0.43, x0 + w * 0.53,
                  y0 + h * 0.49], fill=(120, 80, 40))


def scene_medical(draw, box):
    x0, y0, x1, y1 = box
    scene_sky(draw, box)
    w, h = x1 - x0, y1 - y0
    cx, cy = x0 + w * 0.50, y0 + h * 0.48
    draw.ellipse([cx - h * 0.30, cy - h * 0.30, cx + h * 0.30,
                  cy + h * 0.30], fill=(255, 255, 255),
                 outline=(178, 34, 34), width=3)
    draw.rectangle([cx - 4, cy - h * 0.18, cx + 4, cy + h * 0.18],
                   fill=(178, 34, 34))
    draw.rectangle([cx - h * 0.18, cy - 4, cx + h * 0.18, cy + 4],
                   fill=(178, 34, 34))


def scene_fire(draw, box):
    x0, y0, x1, y1 = box
    scene_sky(draw, box, sky=(60, 60, 64), ground=(70, 64, 58))
    w, h = x1 - x0, y1 - y0
    cx, cy = x0 + w * 0.50, y0 + h * 0.52
    draw.polygon([(cx - w * 0.18, cy + h * 0.18), (cx - w * 0.10, cy),
                  (cx - w * 0.02, cy + h * 0.08), (cx + w * 0.06, cy - h * 0.22),
                  (cx + w * 0.12, cy + h * 0.02), (cx + w * 0.18, cy + h * 0.18)],
                 fill=(255, 150, 40))
    draw.polygon([(cx - w * 0.08, cy + h * 0.16), (cx - w * 0.03, cy + h * 0.02),
                  (cx + w * 0.04, cy - h * 0.08), (cx + w * 0.08, cy + h * 0.16)],
                 fill=(255, 220, 80))
    draw.rectangle([x0 + w * 0.12, y1 - h * 0.30, x0 + w * 0.88,
                    y1 - h * 0.16], fill=(178, 34, 34))
    draw.ellipse([x0 + w * 0.20, y1 - h * 0.16, x0 + w * 0.28,
                  y1 - h * 0.06], fill=(30, 30, 30))
    draw.ellipse([x0 + w * 0.70, y1 - h * 0.16, x0 + w * 0.78,
                  y1 - h * 0.06], fill=(30, 30, 30))


def scene_vehicle(draw, box):
    x0, y0, x1, y1 = box
    scene_sky(draw, box, sky=(214, 226, 214), ground=(200, 196, 180))
    w, h = x1 - x0, y1 - y0
    bx, by = x0 + w * 0.10, y1 - h * 0.52
    draw.rectangle([bx, by, bx + w * 0.72, by + h * 0.22],
                   fill=(90, 104, 84), outline=(50, 56, 46))
    draw.rectangle([bx + w * 0.18, by - h * 0.16, bx + w * 0.48,
                    by], fill=(70, 82, 66))
    draw.line([(bx + w * 0.48, by - h * 0.08), (bx + w * 0.78,
              by - h * 0.08)], fill=(50, 56, 46), width=3)
    for i in range(5):
        wx = bx + w * (0.08 + i * 0.13)
        draw.ellipse([wx, by + h * 0.22, wx + w * 0.08, by + h * 0.34],
                     fill=(30, 30, 30))
    for i, fx in enumerate((0.82, 0.90)):
        px = x0 + w * fx
        draw.line([(px, y0 + h * 0.10), (px, y0 + h * 0.30)],
                  fill=(60, 60, 60), width=2)
        draw.rectangle([px, y0 + h * 0.10, px + 11, y0 + h * 0.20],
                       fill=((31, 78, 121), (232, 160, 32))[i])


def scene_flag_vote(draw, box):
    x0, y0, x1, y1 = box
    scene_sky(draw, box)
    w, h = x1 - x0, y1 - y0
    draw.rectangle([x0 + w * 0.14, y0 + h * 0.52, x0 + w * 0.46,
                    y0 + h * 0.80], fill=(196, 60, 50),
                   outline=(120, 30, 25))
    draw.rectangle([x0 + w * 0.54, y0 + h * 0.52, x0 + w * 0.86,
                    y0 + h * 0.80], fill=(232, 180, 40),
                   outline=(150, 110, 20))
    for i, (fx, fy) in enumerate(((0.60, 0.16), (0.76, 0.30))):
        px, py = x0 + w * fx, y0 + h * fy
        draw.line([(px, py), (px, py + h * 0.34)], fill=(60, 60, 60),
                  width=2)
        draw.rectangle([px, py, px + 13, py + 9],
                       fill=((178, 34, 34), (232, 180, 40))[i])


SCENES = {
    1: scene_summit,
    2: scene_tanker,
    3: scene_podium,
    4: scene_drones,
    5: scene_city_smoke,
    6: scene_drone_hit,
    7: scene_chart,
    8: scene_ballot,
    9: scene_stadium,
    10: scene_medical,
    11: scene_fire,
    12: scene_vehicle,
    13: scene_flag_vote,
}

# Number-label offsets for pins that sit close together on the map.
PIN_OFFSETS = {
    1: (-13, -9),
    2: (12, 10),
    4: (13, -9),
    5: (12, -11),
    6: (13, 9),
    11: (-14, 11),
    12: (13, -11),
    13: (-13, 11),
}

CERT_COLOURS = {
    "CONFIRMED": (14, 122, 62),
    "OFFICIAL": (31, 78, 121),
    "REPORTED": (120, 90, 20),
    "CLAIM": (178, 34, 34),
}


def certainty_chip(draw, x, y, label, fnt):
    w = text_w(draw, label, fnt) + 10
    h = 14
    col = CERT_COLOURS[label]
    draw.rounded_rectangle([x, y, x + w, y + h], radius=7,
                           outline=col, width=1)
    draw.text((x + 5, y + 2), label, font=fnt, fill=col)
    return w


# ---------------------------------------------------------------------------
# Page layout. Vertical plan, in pixels from the top of the 1024 square:
# masthead 14-58, dateline 60-92, regions 96-118, UTC strip 122-164,
# numbers 168-198, features 202-380, grid 384-576, map 580-776,
# briefs 780-968, date-check footer 972-1012.
# ---------------------------------------------------------------------------

MARGIN = 28
RIGHT = PAGE - MARGIN


def load_data():
    with open(SRC_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def draw_masthead(draw, data):
    draw.rectangle([MARGIN, 14, RIGHT, 58], fill=BLACK)
    draw.text((MARGIN + 14, 22), "THE WORLD IN ONE DAY",
              font=serif(30, bold=True), fill=WHITE)
    right = "ONE DAY  •  ONE PAGE"
    w = text_w(draw, right, sans(13, bold=True))
    draw.text((RIGHT - 14 - w, 30), right, font=sans(13, bold=True),
              fill=(200, 200, 200))
    draw_centred(draw, "FRIDAY  27  NOVEMBER  2026", serif(26, bold=True),
                 PAGE // 2, 64, INK)
    sub = "36 dated stories  •  7 regions  •  every story carries its hour and its evidence"
    draw_centred(draw, sub, sans(12), PAGE // 2, 92, MUTED)


def draw_regions(draw, data):
    regions = data["regions"]
    colours = {
        "Europe": (31, 78, 121),
        "Middle East": (178, 34, 34),
        "North America": (39, 68, 139),
        "Asia-Pacific": (211, 84, 0),
        "Africa": (122, 74, 33),
        "Latin America": (230, 126, 34),
        "Oceania": (18, 131, 111),
    }
    y = 110
    draw.line([(MARGIN, y), (RIGHT, y)], fill=LINE, width=1)
    x = MARGIN
    draw.text((x, y + 6), "REGIONS", font=sans(11, bold=True), fill=MUTED)
    x += text_w(draw, "REGIONS", sans(11, bold=True)) + 12
    for name, count in regions.items():
        label = "%s %d" % (name, count)
        fnt = sans(12, bold=True)
        w = text_w(draw, label, fnt) + 14
        draw.rounded_rectangle([x, y + 3, x + w, y + 20], radius=9,
                               fill=colours[name])
        draw.text((x + 7, y + 6), label, font=fnt, fill=WHITE)
        x += w + 8
    draw.line([(MARGIN, y + 26), (RIGHT, y + 26)], fill=LINE, width=1)


def draw_utc_strip(draw, data):
    y0 = 142
    draw.text((MARGIN, y0), "THE DAY IN UTC", font=sans(12, bold=True),
              fill=INK)
    draw.line([(MARGIN, y0 + 17), (RIGHT, y0 + 17)], fill=INK, width=1)
    items = data["utc_strip"]
    col_w = (RIGHT - MARGIN) / 4
    for i, item in enumerate(items):
        row, col = divmod(i, 4)
        x = MARGIN + col * col_w
        y = y0 + 24 + row * 22
        draw.text((x, y), item["time"], font=sans(13, bold=True),
                  fill=RED_DARK)
        tw = text_w(draw, item["time"], sans(13, bold=True))
        lines = wrap(draw, item["text"], sans(11), col_w - tw - 14)
        tx = x + tw + 6
        ty = y + 1
        for line in lines[:1]:
            draw.text((tx, ty), line, font=sans(11), fill=INK)
            ty += 13
        if len(lines) > 1:
            draw.text((tx, ty), lines[1], font=sans(11), fill=INK)


def draw_numbers_strip(draw, data):
    y0 = 206
    draw.rectangle([MARGIN, y0, RIGHT, y0 + 30], fill=(38, 38, 38))
    draw.text((MARGIN + 10, y0 + 10), "THE DAY IN NUMBERS",
              font=sans(12, bold=True), fill=WHITE)
    items = data["numbers_strip"]
    x = MARGIN + 178
    col_w = (RIGHT - MARGIN - 178) / len(items)
    for item in items:
        draw.text((x, y0 + 4), item["value"], font=sans(15, bold=True),
                  fill=(255, 214, 90))
        lines = wrap(draw, item["label"], sans(9), col_w - 8)
        ty = y0 + 19
        for line in lines[:1]:
            draw.text((x, ty), line, font=sans(9), fill=(220, 220, 220))
        x += col_w


def draw_features(draw, data):
    stories = [s for s in data["stories"] if s["tier"] == "feature"]
    y0, y1 = 242, 390
    col_w = (RIGHT - MARGIN - 2 * 12) / 3
    for i, story in enumerate(stories):
        x0 = MARGIN + i * (col_w + 12)
        x1 = x0 + col_w
        draw.rectangle([x0, y0, x1, y1], fill=PANEL, outline=LINE)
        draw.rectangle([x0, y0, x1, y0 + 4], fill=INK)
        SCENES[story["number"]](draw, (x0 + 6, y0 + 8, x1 - 6, y0 + 64))
        badge = str(story["number"])
        draw.ellipse([x0 + 8, y0 + 68, x0 + 30, y0 + 90], fill=RED)
        bw = text_w(draw, badge, sans(13, bold=True))
        draw.text((x0 + 19 - bw / 2, y0 + 72), badge,
                  font=sans(13, bold=True), fill=WHITE)
        hx = x0 + 36
        end = draw_wrapped(draw, story["headline"], serif(14, bold=True),
                           hx, y0 + 68, x1 - hx - 8, INK, spacing=1)
        sy = y0 + 104
        end = draw_wrapped(draw, story["summary"], sans(10), x0 + 8, sy,
                           x1 - x0 - 16, INK, spacing=1)
        chip_y = y1 - 18
        draw.text((x0 + 8, chip_y + 1), story["country"] + ", " +
                  story["place"], font=sans(10, bold=True), fill=MUTED)
        cw = text_w(draw, story["country"] + ", " + story["place"],
                    sans(10, bold=True))
        certainty_chip(draw, x0 + 8 + cw + 8, chip_y,
                       story["certainty"], sans(9, bold=True))


def draw_grid(draw, data):
    stories = [s for s in data["stories"] if s["tier"] == "grid"]
    y0 = 396
    row_h = 107
    col_w = (RIGHT - MARGIN - 4 * 8) / 5
    for i, story in enumerate(stories):
        row, col = divmod(i, 5)
        x0 = MARGIN + col * (col_w + 8)
        x1 = x0 + col_w
        yy0 = y0 + row * (row_h + 6)
        yy1 = yy0 + row_h
        draw.rectangle([x0, yy0, x1, yy1], fill=PANEL, outline=LINE)
        SCENES[story["number"]](draw, (x0 + 4, yy0 + 4, x1 - 4, yy0 + 30))
        badge = str(story["number"])
        draw.ellipse([x0 + 6, yy0 + 33, x0 + 24, yy0 + 51], fill=RED)
        bw = text_w(draw, badge, sans(11, bold=True))
        draw.text((x0 + 15 - bw / 2, yy0 + 36), badge,
                  font=sans(11, bold=True), fill=WHITE)
        hx = x0 + 28
        end = draw_wrapped(draw, story["headline"], sans(10, bold=True),
                           hx, yy0 + 33, x1 - hx - 5, INK, spacing=0)
        sy = yy0 + 58
        end = draw_wrapped(draw, story["summary"], sans(9), x0 + 6, sy,
                           x1 - x0 - 12, MUTED, spacing=0)
        certainty_chip(draw, x0 + 6, yy1 - 14, story["certainty"],
                       sans(8, bold=True))


# ---------------------------------------------------------------------------
# Map section. Equirectangular projection over longitude -180..180 and
# latitude 80..-55, drawn into x 28..468 and y 622..782. Pins sit on the
# true lon/lat of each story; where pins cluster, the number label is
# offset with a thin leader line so every number stays readable.
# ---------------------------------------------------------------------------

MAP_X0, MAP_X1 = 28, 468
MAP_Y0, MAP_Y1 = 622, 782
MAP_LON0, MAP_LON1 = -180.0, 180.0
MAP_LAT0, MAP_LAT1 = 80.0, -55.0


def lon_to_x(lon):
    return MAP_X0 + (lon - MAP_LON0) / (MAP_LON1 - MAP_LON0) * (MAP_X1 - MAP_X0)


def lat_to_y(lat):
    return MAP_Y0 + (MAP_LAT0 - lat) / (MAP_LAT0 - MAP_LAT1) * (MAP_Y1 - MAP_Y0)


def draw_map(draw, data):
    draw.rectangle([MAP_X0, MAP_Y0, MAP_X1, MAP_Y1], fill=SEA,
                   outline=LINE)
    for poly in LANDMASSES:
        pts = [(lon_to_x(lon), lat_to_y(lat)) for lon, lat in poly]
        draw.polygon(pts, fill=LAND, outline=LAND_EDGE)
    pinned = [s for s in data["stories"] if s["tier"] in ("feature", "grid")]
    for story in pinned:
        px = lon_to_x(story["pin"]["lon"])
        py = lat_to_y(story["pin"]["lat"])
        draw.ellipse([px - 5, py - 5, px + 5, py + 5], fill=RED,
                     outline=WHITE, width=1)
        dx, dy = PIN_OFFSETS.get(story["number"], (0, 0))
        lx, ly = px + dx, py + dy
        if (dx, dy) != (0, 0):
            draw.line([(px, py), (lx, ly)], fill=RED, width=1)
        label = str(story["number"])
        fnt = sans(10, bold=True)
        tw = text_w(draw, label, fnt)
        bx = lx - tw / 2 - 4
        by = ly - 7
        draw.rounded_rectangle([bx, by, bx + tw + 8, by + 14], radius=7,
                               fill=RED)
        draw.text((bx + 4, by + 2), label, font=fnt, fill=WHITE)
    legend_x0, legend_x1 = 480, RIGHT
    draw.text((legend_x0, MAP_Y0 + 4), "WHERE IT HAPPENED",
              font=sans(15, bold=True), fill=INK)
    note = "Pins are numbered 1 to 13; each number matches a red pin on the map."
    draw.text((legend_x0, MAP_Y0 + 26), note, font=sans(11), fill=MUTED)
    entries = pinned
    col_w = (legend_x1 - legend_x0) / 2
    fnt_num = sans(12, bold=True)
    fnt_name = sans(11, bold=True)
    fnt_city = sans(11)
    for i, story in enumerate(entries):
        col, row = divmod(i, 7)
        x = legend_x0 + col * col_w
        y = MAP_Y0 + 46 + row * 16
        num = str(story["number"])
        draw.text((x, y), num, font=fnt_num, fill=RED)
        nx = x + text_w(draw, num, fnt_num) + 5
        draw.text((nx, y), story["country"], font=fnt_name,
                  fill=story["colour"])
        cx = nx + text_w(draw, story["country"], fnt_name) + 4
        draw.text((cx, y), ", " + story["place"], font=fnt_city, fill=INK)


def draw_briefs(draw, data):
    briefs = [s for s in data["stories"] if s["tier"] == "brief"]
    y_title = 788
    draw.text((MARGIN, y_title), "ALSO ON FRIDAY",
              font=sans(15, bold=True), fill=INK)
    how = ("HOW SURE:  CONFIRMED = 2+ outlets   •   OFFICIAL = on record"
           "   •   REPORTED = one wire   •   CLAIM = one party's claim")
    hw = text_w(draw, how, sans(10))
    draw.text((RIGHT - hw, y_title + 3), how, font=sans(10), fill=MUTED)
    draw.line([(MARGIN, y_title + 20), (RIGHT, y_title + 20)], fill=INK,
              width=1)
    col_w = (RIGHT - MARGIN - 12) / 2
    fnt_num = sans(11, bold=True)
    fnt_head = sans(11)
    fnt_col = sans(11, bold=True)
    for i, story in enumerate(briefs):
        col, row = divmod(i, 12)
        x = MARGIN + col * (col_w + 12)
        y = y_title + 28 + row * 13
        num = str(story["number"])
        draw.text((x, y), num, font=fnt_num, fill=RED)
        tx = x + text_w(draw, num, fnt_num) + 5
        headline = story["headline"]
        span = None
        for word in (story["country"], story["place"]):
            pos = headline.lower().find(word.lower())
            if pos >= 0:
                span = (pos, pos + len(word))
                break
        if span is None:
            draw.text((tx, y), headline, font=fnt_head, fill=INK)
            continue
        before = headline[:span[0]]
        coloured = headline[span[0]:span[1]]
        after = headline[span[1]:]
        draw.text((tx, y), before, font=fnt_head, fill=INK)
        cx = tx + text_w(draw, before, fnt_head)
        draw.text((cx, y), coloured, font=fnt_col, fill=story["colour"])
        ax = cx + text_w(draw, coloured, fnt_col)
        draw.text((ax, y), after, font=fnt_head, fill=INK)


def draw_footer(draw, data):
    y0, y1 = 972, 1010
    draw.rectangle([MARGIN, y0, RIGHT, y1], outline=RED, width=2)
    check = data["date_check"]
    line1 = "DATE CHECK  —  " + check["statement"]
    draw.text((MARGIN + 10, y0 + 5), line1, font=sans(11, bold=True),
              fill=INK)
    line2 = "Left out:  " + "  •  ".join(
        item["short"] for item in check["excluded"]) + "."
    draw.text((MARGIN + 10, y0 + 21), line2, font=sans(11), fill=INK)


def audit(data):
    """Check the data and the page geometry before drawing."""
    issues = []
    stories = data["stories"]
    if len(stories) < 29:
        issues.append("story count %d is below the hard floor of 29"
                      % len(stories))
    if len(stories) > 38:
        issues.append("story count %d is above the target ceiling of 38"
                      % len(stories))
    numbers = [s["number"] for s in stories]
    if numbers != list(range(1, len(stories) + 1)):
        issues.append("story numbers are not a clean run from 1")
    tiers = {"feature": 0, "grid": 0, "brief": 0}
    for s in stories:
        tiers[s["tier"]] += 1
    if tiers["feature"] != 3:
        issues.append("features should be 3, found %d" % tiers["feature"])
    if tiers["grid"] != 10:
        issues.append("grid items should be 10, found %d" % tiers["grid"])
    if tiers["brief"] < 16:
        issues.append("briefs should be at least 16, found %d"
                      % tiers["brief"])
    for s in stories:
        if s["certainty"] not in CERT_COLOURS:
            issues.append("story %d has an unknown certainty label"
                          % s["number"])
        if s["tier"] in ("feature", "grid"):
            lon = s["pin"]["lon"]
            lat = s["pin"]["lat"]
            if not (-180 <= lon <= 180 and -90 <= lat <= 90):
                issues.append("story %d pin is out of range" % s["number"])
    if len(data["utc_strip"]) < 5 or len(data["utc_strip"]) > 8:
        issues.append("UTC strip should hold 5 to 8 stamps")
    if len(data["numbers_strip"]) < 5 or len(data["numbers_strip"]) > 7:
        issues.append("numbers strip should hold 5 to 7 figures")
    if not data["date_check"]["excluded"]:
        issues.append("date check names no excluded story")
    for name, count in data["regions"].items():
        have = sum(1 for s in stories if s["region"] == name)
        if have != count:
            issues.append("region %s counts %d in the strip but %d in stories"
                          % (name, count, have))
    return issues


def render(out_path=None):
    data = load_data()
    issues = audit(data)
    if issues:
        for item in issues:
            print("AUDIT:", item, file=sys.stderr)
        raise SystemExit("audit failed: %d issue(s)" % len(issues))
    img = Image.new("RGB", (PAGE, PAGE), CREAM)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, PAGE - 1, PAGE - 1], outline=PAPER_EDGE, width=2)
    draw_masthead(draw, data)
    draw_regions(draw, data)
    draw_utc_strip(draw, data)
    draw_numbers_strip(draw, data)
    draw_features(draw, data)
    draw_grid(draw, data)
    draw_map(draw, data)
    draw_briefs(draw, data)
    draw_footer(draw, data)
    target = out_path or OUT_PATH
    img.save(target, format="PNG", optimize=True)
    size = os.path.getsize(target)
    if size > 1024 * 1024:
        raise SystemExit("entry.png is %d bytes, over the 1 MiB cap" % size)
    digest = hashlib.sha256(open(target, "rb").read()).hexdigest()
    return target, size, digest


def report():
    data = load_data()
    issues = audit(data)
    print("stories: %d" % len(data["stories"]))
    for tier in ("feature", "grid", "brief"):
        print("  %s: %d" % (tier, sum(
            1 for s in data["stories"] if s["tier"] == tier)))
    print("regions: %s" % ", ".join(
        "%s %d" % kv for kv in data["regions"].items()))
    print("utc stamps: %d" % len(data["utc_strip"]))
    print("numbers: %d" % len(data["numbers_strip"]))
    print("landmass polygons: %d" % len(LANDMASSES))
    print("landmass points: %d" % sum(len(p) for p in LANDMASSES))
    print("audit issues: %d" % len(issues))
    for item in issues:
        print("  -", item)


def main():
    parser = argparse.ArgumentParser(description="Render the edition page.")
    parser.add_argument("--report", action="store_true",
                        help="print a layout audit instead of rendering")
    parser.add_argument("--out", default=None,
                        help="output PNG path (default entry.png)")
    args = parser.parse_args()
    if args.report:
        report()
        return 0
    target, size, digest = render(args.out)
    print("wrote %s (%d bytes) sha256 %s" % (target, size, digest))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
