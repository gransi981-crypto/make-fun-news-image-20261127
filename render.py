#!/usr/bin/env python3
"""Render the front page of THE WORLD for Friday 27 November 2026.

Architecture: a Poster composes Panel closures. Each panel is a small
function that knows how to paint itself into a rectangle; the Poster
stacks them vertically with fixed gaps. No network, no clock, no
randomness — the same input always produces the same PNG bytes.

Run:  python3 render.py   (writes entry.png next to this file)
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 36
PAPER = (247, 243, 234)
INK = (20, 20, 20)
NAVY = (20, 38, 74)
NAVY_LIGHT = (38, 62, 108)
GOLD = (200, 162, 74)
RED = (179, 32, 44)
TEAL = (31, 111, 107)
GREY = (110, 108, 100)
RULE = (180, 174, 158)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
F_SERIF = lambda s: font("DejaVuSerif.ttf", s)
F_SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
F_SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap by measured width; returns a list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill, leading):
    """Draw lines top-down; returns the y just below the block."""
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def rule(draw, x0, x1, y, fill=RULE, width=1):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- panels

def masthead_panel(draw):
    """The nameplate: THE WORLD, dateline, double rule."""
    def paint(box):
        x0, y0, x1, y1 = box
        name = F_SERIF_B(76)
        draw.text((x0, y0), "THE WORLD", font=name, fill=INK)
        date = F_SANS(19)
        dtext = "FRIDAY 27 NOVEMBER 2026"
        draw.text((x1 - draw.textlength(dtext, font=date), y0 + 8),
                  dtext, font=date, fill=GREY)
        tag = F_SANS(15)
        draw.text((x0, y0 + 84), "ONE DAY, ONE PAGE  ·  PRICELESS, AS EVER",
                  font=tag, fill=GREY)
        rule(draw, x0, x1, y1 - 8, fill=INK, width=3)
        rule(draw, x0, x1, y1 - 2, fill=INK, width=1)
    return paint


def radar_motif(draw, cx, cy, r):
    """Geometric drone-over-radar illustration, drawn from primitives."""
    for i, rr in enumerate((r, int(r * 0.66), int(r * 0.33))):
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                     outline=GOLD if i == 0 else NAVY_LIGHT, width=3)
    draw.line([(cx - r, cy), (cx + r, cy)], fill=NAVY_LIGHT, width=2)
    draw.line([(cx, cy - r), (cx, cy + r)], fill=NAVY_LIGHT, width=2)
    # drone: small diamond with four rotor arms
    d = 26
    draw.polygon([(cx, cy - d), (cx + d, cy), (cx, cy + d), (cx - d, cy)],
                 fill=RED)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        draw.line([(cx + sx * d, cy + sy * d),
                   (cx + sx * (d + 26), cy + sy * (d + 26))],
                  fill=GOLD, width=3)
        draw.ellipse([cx + sx * (d + 26) - 7, cy + sy * (d + 26) - 7,
                      cx + sx * (d + 26) + 7, cy + sy * (d + 26) + 7],
                     outline=GOLD, width=2)


def lead_panel(draw):
    """Full-width lead story on a navy ground, illustration at right."""
    kicker = "LEAD  ·  KUWAIT"
    head = "Drone strike in Kuwait kills two Italians"
    stand = ("Tehran denies any role as Rome demands answers. The attack, "
             "the first of its kind on Kuwaiti soil, sharpens fears of a "
             "wider regional war.")
    foot = "By our correspondents  ·  Full report, page 2"

    def paint(box):
        x0, y0, x1, y1 = box
        draw.rectangle([x0, y0, x1, y1], fill=NAVY)
        tx = x0 + 28
        ty = y0 + 26
        draw.text((tx, ty), kicker, font=F_SANS_B(17), fill=GOLD)
        ty += 34
        lines = wrap(draw, head, F_SERIF_B(52), 560)
        ty = text_block(draw, tx, ty, lines, F_SERIF_B(52),
                        (250, 248, 242), 62)
        ty += 14
        slines = wrap(draw, stand, F_SANS(21), 560)
        ty = text_block(draw, tx, ty, slines, F_SANS(21),
                        (214, 220, 232), 29)
        ty += 18
        draw.text((tx, ty), foot, font=F_SANS(14), fill=GOLD)
        radar_motif(draw, x1 - 150, y0 + 190, 118)
    return paint


def column_panel(draw, story, accent):
    """One of the four lower story columns."""
    kicker, head, body = story

    def paint(box):
        x0, y0, x1, y1 = box
        draw.rectangle([x0, y0, x1, y0 + 6], fill=accent)
        y = y0 + 18
        draw.text((x0, y), kicker, font=F_SANS_B(14), fill=accent)
        y += 26
        lines = wrap(draw, head, F_SANS_B(21), x1 - x0)
        y = text_block(draw, x0, y, lines, F_SANS_B(21), INK, 26)
        y += 8
        blines = wrap(draw, body, F_SANS(15), x1 - x0)
        text_block(draw, x0, y, blines, F_SANS(15), (60, 58, 52), 20)
    return paint


def ticker_panel(draw, items):
    """Dark IN BRIEF strip; drops trailing items that do not fit."""
    def paint(box):
        x0, y0, x1, y1 = box
        draw.rectangle([x0, y0, x1, y1], fill=INK)
        label = "IN BRIEF"
        fnt = F_SANS_B(14)
        lx = x0 + 16
        cy = y0 + (y1 - y0 - 14) // 2
        draw.text((lx, cy), label, font=fnt, fill=GOLD)
        x = lx + draw.textlength(label, font=fnt) + 22
        body = F_SANS(14)
        for item in items:
            piece = item + "  ·  "
            if x + draw.textlength(piece, font=body) > x1 - 12:
                break
            draw.text((x, cy), piece, font=body, fill=(232, 230, 224))
            x += draw.textlength(piece, font=body)
    return paint


def footer_panel(draw):
    def paint(box):
        x0, y0, x1, y1 = box
        note = "THE WORLD  ·  Friday 27 November 2026  ·  Printed in one pass, no network, no clock"
        fnt = F_SANS(13)
        draw.text(((x0 + x1 - draw.textlength(note, font=fnt)) // 2, y0),
                  note, font=fnt, fill=GREY)
    return paint


# ---------------------------------------------------------------- poster

class Poster:
    """Stacks panel closures vertically inside the page margins."""

    def __init__(self):
        self.img = Image.new("RGB", (W, H), PAPER)
        self.draw = ImageDraw.Draw(self.img)
        self.cursor = MARGIN

    def add(self, panel, height, gap=0):
        box = (MARGIN, self.cursor, W - MARGIN, self.cursor + height)
        panel(box)
        self.cursor += height + gap

    def save(self, path):
        self.img.save(path, "PNG")


STORIES = [
    ("GAZA", "Hamas weighs reply as Gaza strikes kill 10",
     "Mediators press for calm after a day of air strikes; families "
     "bury the dead as talks hang in the balance."),
    ("THAILAND", "Bangkok refinery ablaze, Bangchak shuts all units",
     "Fire crews battled the blaze through the night at the Bangchak "
     "plant; fuel supplies in the capital are under watch."),
    ("UNITED STATES", "Thanksgiving storm grounds flights; Macy's 100th parade postponed",
     "A fierce winter storm snarled holiday travel across the east, "
     "forcing the centenary parade to a later date."),
    ("SPAIN", "Tanker capsizes off Ibiza, one dead",
     "Rescuers pulled survivors from the water after the vessel "
     "overturned in heavy seas; one crew member is missing."),
]

BRIEFS = [
    "UK migration lowest since 1997",
    "Gukesh–Sindarov Game 3 drawn",
    "Musk SpaceX shares",
    "Depardieu trial",
    "Karachi collapse",
    "Trump tariffs",
]


def build():
    poster = Poster()
    d = poster.draw
    poster.add(masthead_panel(d), 116, gap=12)
    poster.add(lead_panel(d), 408, gap=16)
    # four equal columns with gutters
    cols = 4
    gutter = 16
    total = W - 2 * MARGIN
    cw = (total - (cols - 1) * gutter) // cols
    y0 = poster.cursor
    for i, story in enumerate(STORIES):
        accent = (RED, TEAL, GOLD, NAVY_LIGHT)[i]
        x0 = MARGIN + i * (cw + gutter)
        column_panel(d, story, accent)((x0, y0, x0 + cw, y0 + 320))
    poster.cursor += 320 + 14
    poster.add(ticker_panel(d, BRIEFS), 44, gap=10)
    poster.add(footer_panel(d), 20, gap=0)
    return poster


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    poster = build()
    poster.save(os.path.join(here, "entry.png"))
    print("wrote entry.png")


if __name__ == "__main__":
    main()
