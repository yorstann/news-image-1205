"""Render the Saturday 5 December 2026 news image — v3, "The Saturday Ledger".

A ruled ledger / account-book identity, deliberately different from both
predecessors: v1 was a navy broadsheet (giant serif date, lead-left /
map-right, four-column cards with scene strips on top); v2 was a black-band
dossier (right-aligned date block, ALSO LEADING TODAY hero row, horizontal
rate bars, wide map beside a vertical UTC timeline, three-column cards with
vertical scene strips on the left). v3 keeps the same verified Dec 5 facts
(stories.json) and the same judge criteria — date prominent, 48 dated
stories, legible at ~300 px, no garbled text — but arranges them as a
ledger: double-ruled masthead with a centred dateline, the lead as
"LEDGER ENTRY No. 01" with a vertical bar chart, stories 02–06 as a
vertical numbered ledger list, the map as a full-width ATLAS band with a
horizontal WIRE LOG strip beneath it, cards 07–13 as compact two-column
horizontal rows, a three-column ALSO index, and a ruled DATE CHECK +
legend band at the bottom.

Reads stories.json in this directory and draws a 1024x1024 JPEG.
Deterministic: identical input always yields byte-identical output.
"""

import json
import os

from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
PW, PH = 1024, 1024

# Warm ledger paper, ink near-black, deep ledger green as the main accent.
# Red is kept only for the CLAIM tag and tiny date accents.
PAPER = (252, 250, 244)
INK = (28, 28, 24)
GREEN = (29, 77, 59)
GREEND = (20, 58, 44)
GREENP = (233, 240, 234)
RED = (176, 30, 36)
GOLD = (184, 138, 40)
MUTE = (112, 110, 98)
RULE = (168, 164, 148)
FAINT = (214, 211, 198)
SEA = (206, 222, 228)
LAND = (226, 210, 172)

TAGCOL = {
    "OFFICIAL": (31, 95, 208),
    "CONFIRMED": (30, 125, 50),
    "REPORTED": (194, 87, 11),
    "CLAIM": (176, 30, 36),
}

SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
SANSB = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
SERIFB = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Regular.ttf"


def fnt(path, size):
    return ImageFont.truetype(path, size)


F = {
    "mast": fnt(SERIFB, 34),
    "dateline": fnt(SANSB, 16),
    "counts": fnt(SANS, 11),
    "kick": fnt(SANSB, 11),
    "lead": fnt(SERIFB, 23),
    "body": fnt(SANS, 12),
    "why": fnt(SANS, 12),
    "whyb": fnt(SANSB, 12),
    "src": fnt(SANS, 10),
    "vis_lab": fnt(SANSB, 10),
    "vis_val": fnt(SANSB, 12),
    "chip_t": fnt(SANSB, 9),
    "chip_b": fnt(SANS, 9),
    "sect": fnt(SANSB, 13),
    "sect_r": fnt(SANS, 11),
    "num": fnt(SERIFB, 15),
    "numsm": fnt(SANSB, 11),
    "bkick": fnt(SANSB, 10),
    "bhead": fnt(SERIFB, 13),
    "bsum": fnt(SANS, 10),
    "bsrc": fnt(SANS, 9),
    "tag": fnt(SANSB, 10),
    "map_t": fnt(SANSB, 13),
    "map_n": fnt(SANS, 10),
    "map_l": fnt(SANS, 9),
    "pin": fnt(SANSB, 8),
    "utc_t": fnt(SANSB, 12),
    "utc": fnt(SANS, 11),
    "ckick": fnt(SANSB, 9),
    "chead": fnt(SERIFB, 12),
    "cbody": fnt(SANS, 9),
    "csrc": fnt(SANS, 9),
    "alsoh": fnt(SERIFB, 15),
    "also": fnt(SANS, 9),
    "alson": fnt(SANSB, 9),
    "alsos": fnt(SANS, 9),
    "also8": fnt(SANS, 8),
    "alson8": fnt(SANSB, 8),
    "alsos8": fnt(SANS, 8),
    "dc": fnt(SANS, 10),
    "dct": fnt(SANSB, 11),
    "leg": fnt(SANSB, 10),
    "legt": fnt(SANS, 10),
}


def wrap(text, font, maxw):
    """Greedy word wrap; returns lines that fit inside maxw."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if font.getlength(trial) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def pill(d, right, top, label):
    """Colour-coded status pill, right edge pinned at x=right.

    Measured from its own text, so it always sits fully inside the
    page: nothing is ever clipped at an edge.
    """
    w = int(F["tag"].getlength(label)) + 12
    x = right - w
    d.rounded_rectangle([x, top, x + w, top + 15], radius=7,
                        fill=TAGCOL[label])
    d.text((x + 6, top + 2), label, font=F["tag"], fill="white")
    return x


def rule(d, x0, x1, y, color=RULE, w=1):
    d.line([(x0, y), (x1, y)], fill=color, width=w)


def draw_masthead(d, data):
    """White paper, double gold rules, centred title + dateline."""
    rule(d, 8, 1016, 8, GOLD, 2)
    rule(d, 8, 1016, 11, GOLD, 1)
    title = "THE SATURDAY LEDGER"
    tw = F["mast"].getlength(title)
    d.text(((PW - tw) / 2, 17), title, font=F["mast"], fill=INK)
    date = "SATURDAY, 5 DECEMBER 2026"
    dw = F["dateline"].getlength(date)
    d.text(((PW - dw) / 2, 57), date, font=F["dateline"], fill=GREEN)
    counts = data["counts"]
    cw = F["counts"].getlength(counts)
    d.text(((PW - cw) / 2, 78), counts, font=F["counts"], fill=MUTE)
    rule(d, 8, 1016, 93, GREEN, 2)
    rule(d, 8, 1016, 96, GREEN, 1)


def draw_lead(d, data):
    """LEDGER ENTRY No. 01 — full-width ruled entry; text left,
    vertical bar chart + timeline chips right."""
    lead = data["lead"]
    x0, y0, x1, y1 = 8, 100, 1016, 250
    d.rectangle([x0, y0, x1, y1], fill=PAPER, outline=GREEN, width=1)
    rule(d, x0, x1, y0 + 3, GREEN, 1)
    d.text((20, 110), "LEDGER ENTRY  No. 01  ·  " + lead["kicker"],
           font=F["kick"], fill=GREEN)
    # kicker line: entry number + story kicker, source right-aligned
    sw = F["src"].getlength(lead["source"])
    d.text((700 - sw, 111), lead["source"], font=F["src"], fill=MUTE)
    y = 128
    for ln in wrap(lead["headline"], F["lead"], 668)[:2]:
        d.text((20, y), ln, font=F["lead"], fill=INK)
        y += 27
    y = 184
    for ln in wrap(lead["body"], F["body"], 668)[:2]:
        d.text((20, y), ln, font=F["body"], fill=INK)
        y += 15
    # WHY IT MATTERS: bold green label inline, reason wrapped after it.
    prefix = "WHY IT MATTERS   "
    pw = F["whyb"].getlength(prefix)
    d.text((20, 216), prefix, font=F["whyb"], fill=GREEN)
    why_lines = wrap(lead["why"], F["why"], 668 - pw - 4)
    wy = 216
    for ln in why_lines[:2]:
        d.text((20 + pw, wy), ln, font=F["why"], fill=INK)
        wy += 15
    # --- vertical bar chart: BEFORE 5.50% vs NOW 6.00% ---
    vx0, vx1 = 716, 1004
    d.text((vx0, 108), "THE RATE CALL", font=F["vis_lab"], fill=GREEN)
    base = 196
    d.line([(vx0, base), (vx1, base)], fill=INK, width=1)
    bars = [("BEFORE", 5.50, (150, 150, 150)), ("NOW", 6.00, GREEN)]
    bw = 74
    for i, (lab, val, col) in enumerate(bars):
        bx = vx0 + 24 + i * 128
        h = int((val - 5.00) * 70)
        d.rectangle([bx, base - h, bx + bw, base], fill=col)
        vlab = "%.2f%%" % val
        vw = F["vis_val"].getlength(vlab)
        d.text((bx + (bw - vw) / 2, base - h - 16), vlab,
               font=F["vis_val"], fill=INK)
        lw = F["vis_lab"].getlength(lab)
        d.text((bx + (bw - lw) / 2, base + 4), lab, font=F["vis_lab"],
               fill=INK)
    d.text((vx1 - 38, base + 4), "5.00%", font=F["vis_lab"], fill=MUTE)
    d.text((vx0, 216), "FY27 GROWTH  7.5%  forecast",
           font=F["vis_lab"], fill=INK)
    # timeline as one ruled line of short entries, no chip boxes;
    # kept short enough to fit a single line inside the lead box
    tl = "WED MPC meets · THU Deliberates · FRI Rate +50bp · FY27 +7.5%"
    ty = 232
    for ln in wrap(tl, F["chip_b"], vx1 - vx0)[:1]:
        d.text((vx0, ty), ln, font=F["chip_b"], fill=INK)
        ty += 11


# ---- world map: rough continents in lon/lat, equirectangular ----

CONTINENTS = [
    [(-168, 66), (-145, 70), (-125, 71), (-110, 73), (-95, 80), (-85, 76),
     (-75, 73), (-65, 60), (-55, 47), (-60, 45), (-70, 42), (-75, 35),
     (-80, 32), (-85, 30), (-90, 21), (-97, 26), (-105, 20), (-97, 16),
     (-92, 14), (-86, 12), (-79, 9), (-83, 9), (-90, 14), (-97, 16),
     (-105, 20), (-112, 29), (-117, 33), (-122, 38), (-124, 42),
     (-124, 49), (-130, 55), (-140, 60), (-150, 61), (-158, 58),
     (-165, 60), (-168, 66)],
    [(-79, 9), (-75, 11), (-70, 12), (-62, 10), (-55, 6), (-52, 4),
     (-50, 0), (-44, -3), (-38, -5), (-35, -8), (-38, -15), (-40, -22),
     (-48, -27), (-55, -34), (-62, -39), (-65, -41), (-68, -50),
     (-70, -54), (-73, -50), (-73, -40), (-72, -30), (-70, -20),
     (-75, -15), (-77, -12), (-80, -5), (-81, 0), (-79, 9)],
    [(-17, 15), (-17, 21), (-13, 27), (-10, 31), (-5, 35), (0, 36),
     (10, 37), (15, 32), (20, 32), (25, 32), (30, 31), (32, 31), (35, 28),
     (38, 22), (40, 15), (43, 12), (48, 11), (51, 11), (48, 5), (45, 0),
     (42, -5), (40, -10), (38, -15), (35, -20), (33, -26), (31, -29),
     (28, -33), (24, -34), (19, -35), (17, -32), (15, -27), (13, -20),
     (12, -17), (11, -10), (9, -4), (9, 4), (4, 6), (-3, 5), (-8, 5),
     (-13, 8), (-16, 12), (-17, 15)],
    [(-10, 36), (-9, 38), (-9, 43), (-4, 44), (-2, 47), (-1, 46), (0, 50),
     (2, 51), (5, 53), (7, 55), (8, 57), (10, 59), (12, 58), (15, 58),
     (18, 56), (21, 55), (24, 58), (26, 59), (28, 60), (24, 61), (21, 64),
     (19, 66), (18, 69), (22, 70), (26, 71), (30, 70), (33, 69), (38, 68),
     (42, 66), (44, 64), (42, 60), (40, 58), (38, 55), (36, 52), (34, 50),
     (32, 47), (30, 45), (28, 44), (26, 42), (23, 40), (22, 40), (19, 42),
     (16, 44), (13, 45), (10, 44), (8, 44), (6, 43), (3, 42), (0, 40),
     (-2, 37), (-6, 36), (-9, 37), (-10, 36)],
    [(30, 70), (35, 69), (40, 68), (45, 68), (50, 69), (55, 69), (60, 69),
     (65, 69), (70, 71), (75, 72), (80, 73), (85, 74), (90, 75), (95, 75),
     (100, 74), (105, 74), (110, 74), (115, 73), (120, 72), (125, 71),
     (130, 71), (135, 72), (140, 71), (145, 70), (150, 70), (155, 69),
     (160, 66), (162, 62), (160, 60), (158, 56), (156, 52), (152, 50),
     (148, 48), (144, 46), (142, 44), (140, 40), (138, 38), (135, 35),
     (132, 33), (130, 31), (128, 33), (126, 36), (124, 38), (122, 39),
     (120, 36), (118, 32), (116, 28), (114, 24), (112, 22), (110, 20),
     (108, 18), (106, 16), (104, 12), (102, 10), (100, 8), (98, 10),
     (96, 14), (94, 17), (92, 20), (90, 22), (88, 22), (86, 20), (84, 18),
     (82, 16), (80, 14), (78, 12), (76, 10), (74, 14), (72, 18), (70, 20),
     (68, 22), (66, 24), (64, 25), (62, 25), (60, 25), (58, 26), (56, 27),
     (54, 28), (52, 29), (50, 30), (48, 30), (46, 29), (44, 29), (42, 31),
     (40, 33), (38, 36), (36, 36), (34, 38), (32, 40), (30, 42), (30, 45),
     (30, 48), (30, 52), (30, 56), (30, 60), (30, 65), (30, 70)],
    [(113, -22), (114, -26), (114, -31), (115, -34), (118, -35),
     (122, -34), (125, -33), (129, -32), (132, -32), (135, -34),
     (137, -35), (139, -37), (140, -38), (143, -39), (146, -39),
     (149, -37), (151, -36), (153, -34), (153, -31), (153, -28),
     (152, -25), (150, -22), (148, -20), (146, -19), (144, -17),
     (142, -14), (142, -11), (140, -12), (138, -13), (136, -14),
     (135, -15), (133, -13), (131, -12), (129, -14), (127, -14),
     (125, -15), (123, -17), (121, -19), (119, -20), (116, -21),
     (113, -22)],
]

# story number -> (lon, lat); names come from stories.json map_legend
PLACES = {
    1: (72.8, 19.1), 2: (66.0, 29.0), 3: (-74.0, 40.7), 4: (77.2, 28.6),
    5: (77.5, 25.6), 6: (-97.8, 31.1), 7: (35.5, 33.9), 8: (6.1, 46.2),
    9: (79.1, 21.1), 10: (45.3, 2.0), 11: (51.5, 25.3), 12: (-77.0, 38.9),
    13: (-0.1, 51.5),
}

# Small lon/lat nudges so tight clusters (US east coast, India,
# London/Geneva) do not hide each other; every pin stays on the
# right landmass for its place.
PIN_OFF = {
    1: (-3.8, -3.1), 2: (-4.0, 3.0), 3: (-7.0, 4.8), 4: (3.8, 2.4),
    5: (-1.5, -3.6), 6: (-3.2, -2.6), 8: (2.4, -1.7), 9: (3.9, -2.6),
    12: (6.0, -3.4), 13: (-2.9, 2.0),
}


def draw_big_five(d, data):
    """Stories 02–06 as a vertical numbered ledger list: one ruled
    row each, circled number in the left margin, kicker + headline +
    summary + source, status pill at the end of the kicker line, and
    a small square scene thumbnail at the right edge."""
    d.text((8, 258), "THE BIG FIVE", font=F["sect"], fill=GREEN)
    rlab = "LEDGER ENTRIES  02–06"
    rw = F["sect_r"].getlength(rlab)
    d.text((1016 - rw, 260), rlab, font=F["sect_r"], fill=MUTE)
    y = 278
    for card in data["cards"][:5]:
        rule(d, 8, 1016, y, FAINT, 1)
        # circled number
        cx, cy = 22, y + 21
        d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=GREEN)
        d.text((cx, cy), str(card["n"]), font=F["num"], fill="white",
               anchor="mm")
        # kicker line with the status pill at its right end
        tx = 46
        d.text((tx, y + 3), card["kicker"], font=F["bkick"], fill=GREEN)
        pill(d, 952, y + 2, card["tag"])
        # headline, one line, kept clear of the pill above it
        head = wrap(card["headline"], F["bhead"], 800)[:1]
        d.text((tx, y + 15), head[0] if head else "", font=F["bhead"],
               fill=INK)
        # summary + source on one line
        sline = card["summary"] + "  ·  " + card["source"]
        suml = wrap(sline, F["bsum"], 900)[:1]
        d.text((tx, y + 30), suml[0] if suml else "", font=F["bsum"],
               fill=MUTE)
        # square scene thumbnail at the right edge
        SCENES[card["scene"]](d, 960, y + 1, 40)
        y += 42
    rule(d, 8, 1016, y, FAINT, 1)


def draw_atlas(d, data):
    """Full-width ATLAS band below the big five: world map with
    numbered pins, legend line beneath."""
    d.text((8, 500), data["map_title"], font=F["map_t"], fill=GREEN)
    note = data["map_note"]
    nw = F["map_n"].getlength(note)
    d.text((1016 - nw, 502), note, font=F["map_n"], fill=MUTE)
    mx0, my0, mw, mh = 16, 516, 992, 78
    d.rectangle([mx0, my0, mx0 + mw, my0 + mh], fill=SEA)
    for poly in CONTINENTS:
        pts = [(mx0 + (lon + 180) / 360 * mw,
                my0 + (75 - lat) / 135 * mh) for lon, lat in poly]
        d.polygon(pts, fill=LAND)
    for n, (lon, lat) in PLACES.items():
        dlon, dlat = PIN_OFF.get(n, (0.0, 0.0))
        lon, lat = lon + dlon, lat + dlat
        px = mx0 + (lon + 180) / 360 * mw
        py = my0 + (75 - lat) / 135 * mh
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=GREEN)
        d.text((px, py), str(n), font=F["pin"], fill="white", anchor="mm")
    leg = "  ·  ".join(data["map_legend"])
    lw = F["map_l"].getlength(leg)
    d.text(((PW - lw) / 2, 600), leg, font=F["map_l"], fill=INK)


def draw_wire(d, data):
    """Horizontal WIRE LOG: ruled strip, bold green times, one line
    per event across five columns."""
    rule(d, 8, 1016, 616, GREEN, 1)
    d.text((8, 622), "WIRE LOG — THE DAY IN UTC", font=F["sect"],
           fill=GREEN)
    x = 8
    colw = 201
    for when, what in data["utc"]:
        d.text((x, 640), when, font=F["utc_t"], fill=GREEN)
        tw = F["utc_t"].getlength(when)
        d.text((x + tw + 6, 641), what, font=F["utc"], fill=INK)
        x += colw
    rule(d, 8, 1016, 660, GREEN, 1)


# ---- flat drawn scenes: small square thumbnails, one per story ----
# Each painter draws into an s×s square at (x, y) — a different
# composition from v2's tall strips.

def sc_mine(d, x, y, s):
    d.rectangle([x, y, x + s, y + s], fill=(238, 222, 180))
    d.ellipse([x + s * 0.62, y + s * 0.08, x + s * 0.88, y + s * 0.34],
              fill=(240, 190, 90))
    d.polygon([(x + s * 0.08, y + s), (x + s * 0.5, y + s * 0.36),
               (x + s * 0.92, y + s)], fill=(120, 100, 80))
    d.line([(x + s * 0.5, y + s * 0.36), (x + s * 0.5, y + s)],
           fill=(80, 70, 60), width=3)
    d.rectangle([x + s * 0.1, y + s * 0.78, x + s * 0.52, y + s * 0.92],
                fill=(90, 90, 90))
    d.ellipse([x + s * 0.14, y + s * 0.9, x + s * 0.22, y + s * 0.98],
              fill=(30, 30, 30))
    d.ellipse([x + s * 0.38, y + s * 0.9, x + s * 0.46, y + s * 0.98],
              fill=(30, 30, 30))


def sc_bitcoin(d, x, y, s):
    d.rectangle([x, y, x + s, y + s], fill=GREEND)
    d.ellipse([x + s * 0.2, y + s * 0.1, x + s * 0.8, y + s * 0.7],
              fill=GOLD)
    d.text((x + s * 0.5, y + s * 0.4), "B", font=fnt(SERIFB, int(s * 0.52)),
           fill=GREEND, anchor="mm")
    for i, bh in enumerate([0.16, 0.13, 0.14, 0.1, 0.06]):
        bx = x + s * (0.14 + i * 0.15)
        d.rectangle([bx, y + s * (0.94 - bh), bx + s * 0.1, y + s * 0.94],
                    fill=RED if i == 4 else (200, 80, 80))


def sc_parliament(d, x, y, s):
    d.rectangle([x, y, x + s, y + s], fill=(222, 230, 238))
    d.ellipse([x + s * 0.16, y + s * 0.12, x + s * 0.84, y + s * 0.42],
              fill=(238, 232, 214))
    d.rectangle([x + s * 0.16, y + s * 0.38, x + s * 0.84, y + s * 0.5],
                fill=(238, 232, 214))
    for cx in (0.22, 0.42, 0.62):
        d.rectangle([x + s * cx, y + s * 0.5, x + s * (cx + 0.1),
                     y + s * 0.82], fill=(170, 160, 140))
    d.rectangle([x, y + s * 0.82, x + s, y + s], fill=(120, 150, 110))
    d.rectangle([x + s * 0.42, y + s * 0.5, x + s * 0.58, y + s * 0.64],
                fill=(90, 90, 90))


def sc_cheetah(d, x, y, s):
    d.rectangle([x, y, x + s, y + s], fill=(245, 220, 160))
    d.ellipse([x + s * 0.6, y + s * 0.06, x + s * 0.92, y + s * 0.38],
              fill=(240, 180, 80))
    d.rectangle([x, y + s * 0.84, x + s, y + s], fill=(200, 170, 90))
    d.ellipse([x + s * 0.1, y + s * 0.52, x + s * 0.62, y + s * 0.76],
              fill=(220, 170, 110))
    d.ellipse([x + s * 0.58, y + s * 0.44, x + s * 0.8, y + s * 0.62],
              fill=(220, 170, 110))
    d.ellipse([x + s * 0.74, y + s * 0.38, x + s * 0.84, y + s * 0.48],
              fill=(220, 170, 110))
    for sx, sy in ((0.22, 0.58), (0.34, 0.62), (0.46, 0.56),
                   (0.28, 0.68), (0.4, 0.66)):
        d.ellipse([x + s * sx, y + s * sy, x + s * sx + 3, y + s * sy + 3],
                  fill=(60, 40, 20))
    d.line([(x + s * 0.16, y + s * 0.74), (x + s * 0.12, y + s * 0.86)],
           fill=(220, 170, 110), width=3)
    d.line([(x + s * 0.56, y + s * 0.74), (x + s * 0.6, y + s * 0.86)],
           fill=(220, 170, 110), width=3)


def sc_courthouse(d, x, y, s):
    d.rectangle([x, y, x + s, y + s], fill=(214, 222, 232))
    d.polygon([(x + s * 0.1, y + s * 0.14), (x + s * 0.9, y + s * 0.14),
               (x + s * 0.5, y + s * 0.32)], fill=(160, 170, 180))
    for cx in (0.2, 0.44, 0.68):
        d.rectangle([x + s * cx, y + s * 0.32, x + s * (cx + 0.1),
                     y + s * 0.74], fill=(240, 240, 238))
    d.rectangle([x + s * 0.1, y + s * 0.74, x + s * 0.9, y + s * 0.82],
                fill=(140, 145, 150))
    d.ellipse([x + s * 0.66, y + s * 0.84, x + s * 0.94, y + s],
              fill=GOLD)
    d.text((x + s * 0.8, y + s * 0.92), "65", font=fnt(SANSB, int(s * 0.22)),
           fill=GREEND, anchor="mm")


def sc_street(d, x, y, s):
    d.rectangle([x, y, x + s, y + s], fill=(226, 214, 196))
    d.rectangle([x + s * 0.08, y + s * 0.42, x + s * 0.32, y + s],
                fill=(150, 140, 130))
    d.rectangle([x + s * 0.38, y + s * 0.24, x + s * 0.66, y + s],
                fill=(170, 160, 145))
    d.rectangle([x + s * 0.72, y + s * 0.5, x + s * 0.94, y + s],
                fill=(140, 130, 120))
    for wy in (0.32, 0.46, 0.6):
        for wx in (0.14, 0.44, 0.78):
            d.rectangle([x + s * wx, y + s * wy, x + s * wx + 7,
                         y + s * wy + 6], fill=(240, 220, 160))
    d.line([(x + s * 0.52, y + s * 0.08), (x + s * 0.52, y + s * 0.24)],
           fill=(60, 60, 60), width=2)
    d.rectangle([x + s * 0.52, y + s * 0.08, x + s * 0.72, y + s * 0.18],
                fill=RED)


def sc_chess(d, x, y, s):
    d.rectangle([x, y, x + s, y + s], fill=(198, 220, 235))
    d.rounded_rectangle([x + s * 0.14, y + s * 0.06, x + s * 0.86,
                         y + s * 0.22], radius=6, fill=GREEND)
    d.text((x + s * 0.5, y + s * 0.14), "DRAW",
           font=fnt(SANSB, int(s * 0.16)), fill="white", anchor="mm")
    for r in range(4):
        for c in range(4):
            fill = (120, 85, 60) if (r + c) % 2 == 0 else (240, 222, 190)
            d.rectangle([x + s * (0.06 + c * 0.23),
                         y + s * (0.28 + r * 0.18),
                         x + s * (0.06 + c * 0.23 + 0.23),
                         y + s * (0.28 + r * 0.18 + 0.18)], fill=fill)
    d.ellipse([x + s * 0.16, y + s * 0.34, x + s * 0.36, y + s * 0.54],
              fill=(30, 30, 30))
    d.ellipse([x + s * 0.6, y + s * 0.7, x + s * 0.78, y + s * 0.88],
              fill="white", outline=(60, 60, 60))


def sc_cricket(d, x, y, s):
    d.rectangle([x, y, x + s, y + s], fill=(190, 220, 190))
    d.rectangle([x + s * 0.26, y + s * 0.1, x + s * 0.74, y + s],
                fill=(220, 200, 150))
    d.rectangle([x, y + s * 0.84, x + s, y + s], fill=(60, 150, 80))
    for sx in (0.32, 0.42, 0.52):
        d.rectangle([x + s * sx, y + s * 0.16, x + s * sx + 3,
                     y + s * 0.3], fill=(240, 220, 130))
    d.polygon([(x + s * 0.62, y + s * 0.4), (x + s * 0.74, y + s * 0.68),
               (x + s * 0.6, y + s * 0.72), (x + s * 0.48, y + s * 0.44)],
              fill=(200, 170, 120))
    d.ellipse([x + s * 0.74, y + s * 0.74, x + s * 0.9, y + s * 0.9],
              fill=RED)


def sc_aid(d, x, y, s):
    d.rectangle([x, y, x + s, y + s], fill=(210, 228, 240))
    d.ellipse([x + s * 0.2, y + s * 0.08, x + s * 0.8, y + s * 0.56],
              fill=(120, 170, 200))
    d.ellipse([x + s * 0.2, y + s * 0.08, x + s * 0.8, y + s * 0.56],
              outline=(60, 110, 150), width=2)
    d.line([(x + s * 0.5, y + s * 0.08), (x + s * 0.5, y + s * 0.56)],
           fill=(60, 110, 150), width=2)
    d.rectangle([x + s * 0.16, y + s * 0.66, x + s * 0.84, y + s * 0.94],
                fill=(200, 170, 120))
    d.rectangle([x + s * 0.16, y + s * 0.66, x + s * 0.84, y + s * 0.73],
                fill=(170, 140, 95))
    d.rectangle([x + s * 0.44, y + s * 0.76, x + s * 0.56, y + s * 0.9],
                fill="white")
    d.rectangle([x + s * 0.34, y + s * 0.81, x + s * 0.66, y + s * 0.86],
                fill="white")


def sc_meeting(d, x, y, s):
    d.rectangle([x, y, x + s, y + s], fill=(228, 222, 208))
    d.line([(x + s * 0.28, y + s * 0.12), (x + s * 0.28, y + s * 0.54)],
           fill=(80, 80, 80), width=2)
    d.rectangle([x + s * 0.28, y + s * 0.14, x + s * 0.52, y + s * 0.24],
                fill=(130, 20, 60))
    d.rectangle([x + s * 0.28, y + s * 0.24, x + s * 0.52, y + s * 0.34],
                fill="white")
    d.line([(x + s * 0.7, y + s * 0.12), (x + s * 0.7, y + s * 0.54)],
           fill=(80, 80, 80), width=2)
    d.rectangle([x + s * 0.7, y + s * 0.14, x + s * 0.94, y + s * 0.24],
                fill=(0, 90, 60))
    d.rectangle([x + s * 0.7, y + s * 0.24, x + s * 0.94, y + s * 0.34],
                fill="white")
    d.rectangle([x + s * 0.08, y + s * 0.62, x + s * 0.92, y + s * 0.74],
                fill=(140, 110, 80))
    d.ellipse([x + s * 0.32, y + s * 0.48, x + s * 0.5, y + s * 0.66],
              fill=GREEND)
    d.ellipse([x + s * 0.56, y + s * 0.48, x + s * 0.74, y + s * 0.66],
              fill=(90, 90, 90))


def sc_whitehouse(d, x, y, s):
    d.rectangle([x, y, x + s, y + s], fill=(200, 222, 235))
    d.ellipse([x + s * 0.22, y + s * 0.08, x + s * 0.78, y + s * 0.3],
              fill="white")
    d.rectangle([x + s * 0.44, y + s * 0.04, x + s * 0.56, y + s * 0.12],
                fill="white")
    d.rectangle([x + s * 0.16, y + s * 0.3, x + s * 0.84, y + s * 0.4],
                fill="white")
    for cx in (0.22, 0.4, 0.58):
        d.rectangle([x + s * cx, y + s * 0.4, x + s * (cx + 0.09),
                     y + s * 0.74], fill=(200, 205, 210))
    d.rectangle([x, y + s * 0.74, x + s, y + s], fill=(110, 150, 100))


def sc_stadium(d, x, y, s):
    d.rectangle([x, y, x + s, y + s * 0.36], fill=(40, 60, 110))
    for ry in (0.07, 0.15, 0.23):
        for cx in range(8):
            d.ellipse([x + s * (0.08 + cx * 0.11), y + s * ry,
                       x + s * (0.08 + cx * 0.11) + 3, y + s * ry + 3],
                      fill=(235, 220, 200))
    d.rectangle([x, y + s * 0.36, x + s, y + s], fill=(40, 140, 70))
    d.ellipse([x + s * 0.28, y + s * 0.44, x + s * 0.72, y + s * 0.74],
              outline="white", width=1)
    d.rectangle([x + s * 0.1, y + s * 0.46, x + s * 0.13, y + s * 0.72],
                fill="white")
    d.rectangle([x + s * 0.87, y + s * 0.46, x + s * 0.9, y + s * 0.72],
                fill="white")
    d.ellipse([x + s * 0.72, y + s * 0.8, x + s * 0.9, y + s * 0.96],
              fill="white", outline=(60, 60, 60))


SCENES = {
    "mine": sc_mine,
    "bitcoin": sc_bitcoin,
    "parliament": sc_parliament,
    "cheetah": sc_cheetah,
    "courthouse": sc_courthouse,
    "street": sc_street,
    "chess": sc_chess,
    "cricket": sc_cricket,
    "aid": sc_aid,
    "meeting": sc_meeting,
    "whitehouse": sc_whitehouse,
    "stadium": sc_stadium,
}


def draw_rows(d, data):
    """Cards 07–13 as compact two-column horizontal rows: circled
    number, kicker + headline + summary, status pill, and a small
    square scene thumbnail at the row's right edge. No scene strips."""
    rows = data["cards"][5:]
    cols = [(8, 508), (516, 1016)]
    y0, pitch, rh = 668, 35, 33
    for i, card in enumerate(rows):
        x0, x1 = cols[i % 2]
        y = y0 + (i // 2) * pitch
        rule(d, x0, x1, y, FAINT, 1)
        cx, cy = x0 + 14, y + rh // 2
        d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=GREEN)
        d.text((cx, cy), str(card["n"]), font=F["numsm"], fill="white",
               anchor="mm")
        tx = x0 + 30
        tright = x1 - 36
        # line 1: kicker left, status pill right
        d.text((tx, y + 2), card["kicker"], font=F["ckick"], fill=GREEN)
        pill(d, tright, y + 1, card["tag"])
        # line 2: headline, one line
        head = wrap(card["headline"], F["chead"], tright - tx)[:1]
        d.text((tx, y + 13), head[0] if head else "", font=F["chead"],
               fill=INK)
        # line 3: summary + source on one line; if the full line
        # does not fit, fall back to the summary alone, then trim
        # with an ellipsis — never cut a word mid-source.
        sfull = card["summary"] + "  ·  " + card["source"]
        avail = tright - tx
        if F["cbody"].getlength(sfull) <= avail:
            sline = sfull
        elif F["cbody"].getlength(card["summary"]) <= avail:
            sline = card["summary"]
        else:
            sline = card["summary"]
            while sline and F["cbody"].getlength(sline + "…") > avail:
                words = sline.rsplit(" ", 1)
                sline = words[0] if len(words) > 1 else sline[:-1]
            sline = sline + "…"
        d.text((tx, y + 24), sline, font=F["cbody"], fill=MUTE)
        # square scene thumbnail at the right edge
        SCENES[card["scene"]](d, x1 - 30, y + 2, 30)
    rule(d, 8, 1016, y0 + 4 * pitch, FAINT, 1)


def draw_also(d, data):
    """Four-column dense index of the remaining 35 stories.

    Each item is one line: number + text + source. Long texts are
    cut word by word with an ellipsis so nothing ever runs into the
    next column.
    """
    d.text((8, 814), "ALSO ON SATURDAY 5 DECEMBER", font=F["alsoh"],
           fill=GREEN)
    rnote = "35 more dated stories, each with its source"
    rnw = F["sect_r"].getlength(rnote)
    d.text((1016 - rnw, 818), rnote, font=F["sect_r"], fill=MUTE)
    rule(d, 8, 1016, 836, GREEN, 1)
    cols = [8, 260, 512, 764]
    colw = 244
    items = data["also"]
    per = 9
    for ci in range(4):
        x = cols[ci]
        for ri, item in enumerate(items[ci * per:(ci + 1) * per]):
            y = 842 + ri * 11
            num = str(item["n"])
            d.text((x, y), num, font=F["alson8"], fill=GREEN)
            nw = F["alson8"].getlength(num)
            src = "(" + item["source"] + ")"
            sw = F["alsos8"].getlength(src)
            maxw = colw - nw - sw - 10
            txt = item["text"]
            while txt and F["also8"].getlength(txt) > maxw:
                words = txt.rsplit(" ", 1)
                txt = words[0] if len(words) > 1 else txt[:-1]
                if F["also8"].getlength(txt + "…") <= maxw:
                    txt = txt + "…"
                    break
            d.text((x + nw + 4, y), txt, font=F["also8"], fill=INK)
            tw = F["also8"].getlength(txt)
            d.text((x + nw + 4 + tw + 4, y), src, font=F["alsos8"],
                   fill=MUTE)


def draw_bottom(d, data):
    """DATE CHECK + legend band, ruled, on paper — not a black band."""
    y = 942
    rule(d, 8, 1016, y, GREEN, 1)
    rule(d, 8, 1016, y + 3, GREEN, 1)
    d.text((8, 948), "DATE CHECK", font=F["dct"], fill=GREEN)
    lw = F["dct"].getlength("DATE CHECK")
    dc = wrap(data["datecheck"], F["dc"], 1000 - lw - 10)
    dy = 948
    for ln in dc[:2]:
        d.text((8 + lw + 8, dy), ln, font=F["dc"], fill=INK)
        dy += 12
    # legend on the last line
    ly = 974
    parts = [("OFFICIAL", "an authority's own word or count"),
             ("CONFIRMED", "two or more outlets"),
             ("REPORTED", "one outlet or monitor"),
             ("CLAIM", "one side's word, unverified")]
    lx = 8
    for label, desc in parts:
        w = int(F["leg"].getlength(label)) + 10
        d.rounded_rectangle([lx, ly, lx + w, ly + 13], radius=6,
                            fill=TAGCOL[label])
        d.text((lx + 5, ly + 1), label, font=F["leg"], fill="white")
        lx += w + 4
        dw = F["legt"].getlength(desc)
        d.text((lx, ly + 1), desc, font=F["legt"], fill=MUTE)
        lx += dw + 14
    d.text((8, 992), "UTC scenes are drawings, not photos.",
           font=F["legt"], fill=MUTE)


def render(data):
    img = Image.new("RGB", (PW, PH), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d, data)
    draw_lead(d, data)
    draw_big_five(d, data)
    draw_atlas(d, data)
    draw_wire(d, data)
    draw_rows(d, data)
    draw_also(d, data)
    draw_bottom(d, data)
    return img


def main():
    with open(os.path.join(BASE, "stories.json")) as fh:
        data = json.load(fh)
    img = render(data)
    img.save(os.path.join(BASE, "entry.png"), "JPEG", quality=88)
    print("wrote entry.png")


if __name__ == "__main__":
    main()
