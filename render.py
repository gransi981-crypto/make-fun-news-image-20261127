#!/usr/bin/env python3
"""Render THE WORLD front page for Friday 27 November 2026.

Architecture: column-flow newspaper. A Sheet object owns the page and
exposes layout verbs (masthead, lead, column, rail, ticker); stories are
plain dicts fed through a flow that wraps and measures text before ink
touches the page. All drawing is deterministic: fixed palette, fixed
fonts, no randomness, no clock, no network.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 36
PAPER = (247, 243, 234)
INK = (20, 18, 16)
RED = (163, 29, 29)
BLUE = (31, 78, 121)
GREY = (107, 101, 92)
LIGHT = (233, 227, 214)
DARK = (28, 26, 24)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap returning a list of lines that fit `width` px."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


class Sheet:
    def __init__(self):
        self.img = Image.new("RGB", (W, H), PAPER)
        self.d = ImageDraw.Draw(self.img)

    def rule(self, x0, x1, y, weight=2, color=INK):
        self.d.line([(x0, y), (x1, y)], fill=color, width=weight)

    def text_block(self, x, y, width, text, fnt, color=INK, leading=None, align="left"):
        """Draw wrapped text; return the y just below the last line."""
        lh = leading or int(fnt.size * 1.32)
        for line in wrap(self.d, text, fnt, width):
            if align == "center":
                lx = x + (width - self.d.textlength(line, font=fnt)) / 2
            elif align == "right":
                lx = x + width - self.d.textlength(line, font=fnt)
            else:
                lx = x
            self.d.text((lx, y), line, font=fnt, fill=color)
            y += lh
        return y

    def kicker(self, x, y, text, color=RED):
        self.d.text((x, y), text, font=font(SANS_B, 15), fill=color)
        return y + 24

    def masthead(self):
        d = self.d
        d.text((MARGIN, 18), "No. 331", font=font(SANS, 13), fill=GREY)
        price = "PRICE: ONE DAY"
        d.text((W - MARGIN - d.textlength(price, font=font(SANS, 13)), 18),
               price, font=font(SANS, 13), fill=GREY)
        title = "THE WORLD"
        f = font(SERIF_B, 98)
        d.text(((W - d.textlength(title, font=f)) / 2, 30), title, font=f, fill=INK)
        self.rule(MARGIN, W - MARGIN, 138, 4)
        self.rule(MARGIN, W - MARGIN, 144, 1)
        date = "FRIDAY, 27 NOVEMBER 2026"
        d.text((MARGIN, 152), date, font=font(SANS_B, 16), fill=INK)
        tag = "ONE DAY  ·  ONE PAGE  ·  SUMMED UP IN A SINGLE IMAGE"
        d.text((W - MARGIN - d.textlength(tag, font=font(SANS, 13)), 153),
               tag, font=font(SANS, 13), fill=GREY)

    def plate(self, x, y, w, h, kind, caption):
        """Framed pictogram panel drawn from flat primitives."""
        d = self.d
        sky = (214, 226, 232) if kind != "flame" else (238, 214, 180)
        d.rectangle([x, y, x + w, y + h], fill=sky, outline=INK, width=2)
        cx, cy = x + w // 2, y + h // 2 - 14
        if kind == "drone":
            # horizon, sun, drone silhouette with rotor wash
            d.rectangle([x + 2, y + h - 46, x + w - 2, y + h - 2], fill=(178, 190, 196))
            d.ellipse([x + w - 78, y + 22, x + w - 38, y + 62], fill=(232, 196, 120))
            d.line([(cx - 90, cy - 26), (cx + 90, cy - 26)], fill=INK, width=5)
            d.line([(cx - 118, cy - 26), (cx - 62, cy - 26)], fill=INK, width=3)
            d.line([(cx + 62, cy - 26), (cx + 118, cy - 26)], fill=INK, width=3)
            d.rectangle([cx - 46, cy - 12, cx + 46, cy + 16], fill=INK)
            d.line([(cx - 30, cy + 16), (cx - 52, cy + 52)], fill=INK, width=4)
            d.line([(cx + 30, cy + 16), (cx + 52, cy + 52)], fill=INK, width=4)
            d.ellipse([cx - 58, cy + 46, cx - 40, cy + 64], fill=INK)
            d.ellipse([cx + 40, cy + 46, cx + 58, cy + 64], fill=INK)
        elif kind == "flame":
            d.rectangle([x + 2, y + h - 40, x + w - 2, y + h - 2], fill=(120, 116, 110))
            for tx in (x + 60, x + 150, x + 240):
                d.rectangle([tx, y + h - 110, tx + 34, y + h - 40], fill=(90, 86, 80))
            d.polygon([(cx - 46, cy + 58), (cx - 12, cy - 30), (cx + 8, cy + 6),
                       (cx + 30, cy - 52), (cx + 52, cy + 58)], fill=(196, 64, 24))
            d.polygon([(cx - 22, cy + 58), (cx - 4, cy + 2), (cx + 24, cy + 58)],
                      fill=(240, 170, 60))
        elif kind == "storm":
            d.ellipse([cx - 96, cy - 52, cx - 6, cy + 6], fill=(96, 104, 112))
            d.ellipse([cx - 30, cy - 70, cx + 92, cy + 6], fill=(70, 78, 86))
            for i, rx in enumerate(range(cx - 84, cx + 92, 34)):
                d.line([(rx, cy + 22), (rx - 10, cy + 58)], fill=BLUE, width=4)
            d.line([(x + 2, y + h - 30), (x + w - 2, y + h - 30)], fill=(178, 190, 196), width=6)
        # caption bar
        d.rectangle([x, y + h - 26, x + w, y + h], fill=DARK)
        d.text((x + 10, y + h - 21), caption, font=font(SANS, 12), fill=(247, 243, 234))

    def story(self, x, y, width, kicker_text, headline, head_size, body, body_size=15):
        y = self.kicker(x, y, kicker_text)
        y = self.text_block(x, y, width, headline, font(SERIF_B, head_size),
                            leading=int(head_size * 1.12))
        y += 6
        y = self.text_block(x, y, width, body, font(SERIF, body_size))
        return y


def build():
    s = Sheet()
    s.masthead()
    # ---- lead story: Kuwait drone strike ----
    lead_body = ("Two Italian workers were killed when a drone struck in Kuwait early "
                 "on Friday, officials said, in an attack that raised fears of a "
                 "widening regional conflict. Iran denied responsibility, as the "
                 "United States warned its citizens to leave Iran and Saudi Arabia "
                 "said it had intercepted missiles fired toward Riyadh.")
    s.story(MARGIN, 184, 620, "THE GULF  ·  LEAD",
            "Drone strike in Kuwait kills two Italians",
            40, lead_body, 15)
    s.plate(684, 184, 304, 268, "drone", "A drone over the Gulf — Iran denies blame.")
    s.rule(MARGIN, W - MARGIN, 468, 2)
    # ---- second row: Gaza + Bangkok / Ibiza ----
    gaza = ("Hamas was weighing its response on Friday after Israeli strikes "
            "killed 10 people in Gaza, Reuters reported, as the number of "
            "schoolchildren killed in the territory this month reached 16.")
    s.story(MARGIN, 486, 452, "GAZA",
            "Hamas weighs reply as Gaza strikes kill 10", 27, gaza, 15)
    bang = ("A massive fire swept a Bangkok oil refinery on Friday, injuring "
            "several workers. Operator Bangchak shut every unit as crews "
            "fought the blaze.")
    s.story(524, 486, 464, "THAILAND",
            "Bangkok refinery ablaze; all units shut", 27, bang, 15)
    ibiza = ("A diesel tanker carrying up to 7,000 tonnes capsized near Ibiza "
             "on Friday, killing one person.")
    s.story(524, 640, 464, "SPAIN",
            "Tanker capsizes off Ibiza; one dead", 24, ibiza, 14)
    s.rule(MARGIN, W - MARGIN, 758, 2)
    # ---- third row: Thanksgiving storm + In Brief rail ----
    storm = ("A severe storm battered America's north-west on Thanksgiving, "
             "cutting power to more than half a million homes, cancelling "
             "hundreds of flights and forcing the postponement of New York's "
             "100th Macy's parade — the first time it has ever been delayed.")
    s.story(MARGIN, 776, 600, "UNITED STATES",
            "Storm grounds Thanksgiving travel; parade put off", 27, storm, 15)
    # right rail
    rx, rw = 664, 324
    d = s.d
    d.rectangle([rx, 776, rx + rw, 936], outline=INK, width=2)
    d.rectangle([rx, 776, rx + rw, 806], fill=DARK)
    d.text((rx + 12, 782), "IN BRIEF", font=font(SANS_B, 15), fill=(247, 243, 234))
    briefs = [
        "UK migration lowest since 1997.",
        "Gukesh–Sindarov draw Game 3.",
        "Musk: two SpaceX shares per US child.",
        "Depardieu to stand trial.",
        "Karachi collapse kills three.",
        "Trump unveils new tariffs.",
    ]
    by = 812
    for b in briefs:
        by = s.text_block(rx + 12, by, rw - 24, "▪  " + b, font(SERIF, 12), leading=16)
        by += 4
    # ---- ticker ----
    d.rectangle([MARGIN, 944, W - MARGIN, 984], fill=DARK)
    tick = ("MARKETS  ·  Nasdaq nears bear market in AI rout   —   OIL up after "
            "Houthi attacks   —   CHESS  ·  Gukesh–Sindarov 1½–1½")
    d.text((MARGIN + 10, 956), tick, font=font(SANS_B, 13), fill=(247, 243, 234))
    foot = "THE WORLD — Friday 27 November 2026 · Drawn by program, offline, from the day's reporting"
    d.text(((W - d.textlength(foot, font=font(SANS, 11))) / 2, 996),
           foot, font=font(SANS, 11), fill=GREY)
    return s.img


if __name__ == "__main__":
    out = os.environ.get("OUT", "entry.png")
    img = build()
    img.save(out, "PNG", optimize=True)
    print(out, img.size, os.path.getsize(out), "bytes")
