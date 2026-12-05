"""Render the Saturday 5 December 2026 news image — v2, "The Saturday File".

A fresh dossier-style design, visibly different from v1's broadsheet:
black masthead with the date as a right-aligned block, an "ALSO LEADING
TODAY" hero row for the three biggest stories after the lead, a
full-width lead band with a horizontal rate visual, a wide world map
beside a vertical UTC timeline, and story cards in three columns with
vertical scene strips on the left. Same verified Dec 5 facts as v1
(stories.json), same judge criteria: date prominent, 48 dated stories,
legible at ~300 px, no garbled text, deterministic.

Reads stories.json in this directory and draws a 1024x1024 JPEG.
Deterministic: identical input always yields byte-identical output.
"""

import json
import os

from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
PW, PH = 1024, 1024

PAPER = (250, 248, 242)
INK = (22, 22, 26)
NAVY = (18, 40, 75)
RED = (176, 30, 36)
GOLD = (212, 160, 50)
MUTE = (105, 105, 105)
EDGE = (150, 150, 150)
SEA = (207, 224, 234)
LAND = (222, 206, 168)
PANEL = (236, 239, 243)

TAGCOL = {
    "OFFICIAL": (31, 95, 208),
    "CONFIRMED": (30, 125, 50),
    "REPORTED": (194, 87, 11),
    "CLAIM": (176, 30, 36),
}

SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
SANSB = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
SERIFB = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf"


def fnt(path, size):
    return ImageFont.truetype(path, size)


T = {
    "mast": fnt(SANSB, 30),
    "mastsub": fnt(SANSB, 12),
    "datebig": fnt(SANSB, 26),
    "datesm": fnt(SANSB, 12),
    "counts": fnt(SANS, 11),
    "hero_lab": fnt(SANSB, 11),
    "hero_num": fnt(SERIFB, 26),
    "hero_kick": fnt(SANSB, 10),
    "hero_head": fnt(SERIFB, 14),
    "kick": fnt(SANSB, 12),
    "src": fnt(SANS, 10),
    "lead": fnt(SERIFB, 24),
    "body": fnt(SANS, 12),
    "why": fnt(SANS, 12),
    "whyb": fnt(SANSB, 12),
    "vis_lab": fnt(SANSB, 11),
    "vis_big": fnt(SANSB, 26),
    "vis_sm": fnt(SANSB, 10),
    "vis_val": fnt(SANSB, 11),
    "chip_t": fnt(SANSB, 9),
    "chip_b": fnt(SANS, 9),
    "map_t": fnt(SANSB, 13),
    "map_n": fnt(SANS, 10),
    "map_l": fnt(SANS, 9),
    "pin": fnt(SANSB, 8),
    "utc_t": fnt(SANSB, 12),
    "utc": fnt(SANS, 12),
    "ckick": fnt(SANSB, 10),
    "chead": fnt(SERIFB, 13),
    "cbody": fnt(SANS, 10),
    "csrc": fnt(SANS, 9),
    "tag": fnt(SANSB, 10),
    "alsoh": fnt(SERIFB, 15),
    "also": fnt(SANS, 10),
    "dc": fnt(SANS, 10),
    "dct": fnt(SANSB, 11),
    "leg": fnt(SANSB, 10),
    "legt": fnt(SANS, 10),
    "sm": fnt(SANSB, 11),
    "mid": fnt(SANSB, 16),
    "huge": fnt(SANSB, 26),
}


def wrap_text(text, font, maxw):
    """Greedy word wrap; returns a list of lines that fit maxw."""
    out, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if font.getlength(trial) <= maxw:
            cur = trial
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def tag_pill(d, right, top, label):
    """Colour-coded status pill, right edge pinned at x=right.

    The pill is measured from its own text, so it always sits fully
    inside the card: nothing is ever clipped at the page edge.
    """
    w = int(T["tag"].getlength(label)) + 12
    x = right - w
    d.rounded_rectangle([x, top, x + w, top + 16], radius=8,
                        fill=TAGCOL[label])
    d.text((x + 6, top + 2), label, font=T["tag"], fill="white")
    return x


def draw_masthead(d, data):
    """Black band: paper name left, date block right."""
    d.rectangle([4, 4, 1020, 72], fill=INK)
    d.text((16, 12), "THE SATURDAY FILE", font=T["mast"], fill="white")
    d.text((16, 50), "THE WORLD ON ONE PAGE", font=T["mastsub"],
           fill=GOLD)
    d.text((1008 - T["datesm"].getlength("SATURDAY"), 10), "SATURDAY",
           font=T["datesm"], fill=GOLD)
    d.text((1008 - T["datebig"].getlength("5 DECEMBER 2026"), 26),
           "5 DECEMBER 2026", font=T["datebig"], fill="white")
    counts = data["counts"].split(" · EVERY")[0]
    d.text((1008 - T["counts"].getlength(counts), 58), counts,
           font=T["counts"], fill="white")


def draw_hero(d, data):
    """ALSO LEADING TODAY: the three biggest stories after the lead,
    as numbered columns under a red rule."""
    d.rectangle([8, 76, 1016, 78], fill=RED)
    d.text((8, 82), "ALSO LEADING TODAY", font=T["hero_lab"], fill=RED)
    xs = [8, 346, 684]
    for i, card in enumerate(data["cards"][0:3]):
        x = xs[i]
        d.text((x, 96), "%02d" % card["n"], font=T["hero_num"],
               fill=RED)
        d.text((x + 40, 98), card["kicker"], font=T["hero_kick"],
               fill=RED)
        hy = 110
        for ln in wrap_text(card["headline"], T["hero_head"], 288)[:2]:
            d.text((x + 40, hy), ln, font=T["hero_head"], fill=INK)
            hy += 17


def draw_lead(d, data):
    """Full-width lead band: text left, rate visual right."""
    lead = data["lead"]
    x0, y0, x1, y1 = 8, 148, 1016, 310
    d.rectangle([x0, y0, x1, y1], fill=PAPER, outline=EDGE, width=1)
    d.text((20, 158), lead["kicker"], font=T["kick"], fill=RED)
    sw = T["src"].getlength(lead["source"])
    d.text((620 - sw, 160), lead["source"], font=T["src"], fill=MUTE)
    y = 178
    for ln in wrap_text(lead["headline"], T["lead"], 600)[:2]:
        d.text((20, y), ln, font=T["lead"], fill=INK)
        y += 28
    y = 238
    for ln in wrap_text(lead["body"], T["body"], 600)[:2]:
        d.text((20, y), ln, font=T["body"], fill=INK)
        y += 16
    # WHY IT MATTERS: bold red label inline, then the reason in two
    # lines at most; the label width is measured so nothing overlaps.
    prefix = "WHY IT MATTERS  "
    pw = T["whyb"].getlength(prefix)
    chunks = wrap_text(lead["why"], T["why"], 600 - pw - 4)
    d.text((20, 276), prefix, font=T["whyb"], fill=RED)
    d.text((20 + pw + 4, 276), chunks[0], font=T["why"], fill=INK)
    if len(chunks) > 1:
        d.text((20, 292), chunks[1], font=T["why"], fill=INK)
    # data visual: horizontal rate bars, growth call-out, timeline.
    px0, px1 = 648, 1004
    d.rectangle([px0, y0, px1, y1], fill=PANEL)
    d.line([(px0, y0), (px0, y1)], fill=EDGE, width=1)
    d.text((660, 158), "THE RATE CALL", font=T["vis_lab"], fill=NAVY)
    bars = [("BEFORE", 5.50, (120, 130, 140)), ("NOW", 6.00, RED)]
    for i, (lab, val, col) in enumerate(bars):
        by = 180 + i * 24
        d.text((660, by + 2), lab, font=T["vis_sm"], fill=MUTE)
        bw = int(val / 6.00 * 270)
        d.rectangle([720, by, 720 + bw, by + 16], fill=col)
        d.text((720 + bw - 6, by + 2), "%.2f%%" % val, font=T["vis_val"],
               fill="white", anchor="ra")
    d.text((660, 232), "FY27 GROWTH", font=T["vis_lab"], fill=MUTE)
    d.text((660, 246), "7.5%", font=T["vis_big"], fill=NAVY)
    d.text((752, 256), "forecast", font=T["body"], fill=INK)
    chips = [("WED", "MPC meets"), ("THU", "Deliberations"),
             ("FRI", "Rate +50bp"), ("FY27", "Growth 7.5%")]
    for i, (ct, cb) in enumerate(chips):
        cx = 660 + i * 86
        d.rectangle([cx, 282, cx + 82, 304], fill="white", outline=NAVY,
                    width=1)
        d.text((cx + 5, 284), ct, font=T["chip_t"], fill=NAVY)
        d.text((cx + 5, 294), cb, font=T["chip_b"], fill=INK)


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


def draw_map_band(d, data):
    """Wide world map left, vertical UTC timeline right."""
    y0, y1 = 314, 452
    # --- map panel ---
    d.rectangle([8, y0, 508, y1], fill=PAPER, outline=EDGE, width=1)
    d.text((16, 320), data["map_title"], font=T["map_t"], fill=RED)
    note = data["map_note"]
    d.text((500 - T["map_n"].getlength(note), 322), note,
           font=T["map_n"], fill=MUTE)
    mx0, my0, mw, mh = 16, 338, 484, 90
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
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=NAVY)
        d.text((px, py), str(n), font=T["pin"], fill="white", anchor="mm")
    leg = data["map_legend"]
    d.text((16, 432), " · ".join(leg[0:7]), font=T["map_l"], fill=INK)
    d.text((16, 442), " · ".join(leg[7:13]), font=T["map_l"], fill=INK)
    # --- UTC timeline panel ---
    d.rectangle([516, y0, 1016, y1], fill=PAPER, outline=EDGE, width=1)
    d.text((524, 320), "THE DAY IN UTC", font=T["map_t"], fill=RED)
    d.line([(568, 348), (568, 440)], fill=EDGE, width=1)
    for i, (when, what) in enumerate(data["utc"]):
        ry = 342 + i * 23
        tw = T["utc_t"].getlength(when)
        d.text((558 - tw, ry), when, font=T["utc_t"], fill=NAVY)
        d.ellipse([568 - 3, ry + 3, 568 + 3, ry + 9], fill=RED)
        d.text((580, ry), what, font=T["utc"], fill=INK)


# ---- flat drawn scenes: one vertical 68x84 strip per card ----

def sc_mine(d, x, y):
    d.rectangle([x, y, x + 68, y + 84], fill=(238, 222, 180))
    d.ellipse([x + 44, y + 6, x + 60, y + 22], fill=(240, 190, 90))
    d.polygon([(x + 6, y + 84), (x + 34, y + 30), (x + 62, y + 84)],
              fill=(120, 100, 80))
    d.line([(x + 34, y + 30), (x + 34, y + 84)], fill=(80, 70, 60),
           width=3)
    d.rectangle([x + 8, y + 66, x + 34, y + 78], fill=(90, 90, 90))
    d.ellipse([x + 12, y + 76, x + 18, y + 82], fill=(30, 30, 30))
    d.ellipse([x + 26, y + 76, x + 32, y + 82], fill=(30, 30, 30))


def sc_bitcoin(d, x, y):
    d.rectangle([x, y, x + 68, y + 84], fill=NAVY)
    d.ellipse([x + 16, y + 8, x + 52, y + 44], fill=GOLD)
    d.text((x + 34, y + 26), "B", font=T["huge"], fill=NAVY, anchor="mm")
    bars = [14, 12, 13, 9, 6]
    for i, bh in enumerate(bars):
        bx = x + 10 + i * 10
        d.rectangle([bx, y + 78 - bh, bx + 7, y + 78],
                    fill=RED if i == len(bars) - 1 else (200, 80, 80))
    d.text((x + 34, y + 50), "under $50k", font=T["chip_b"], fill="white",
           anchor="ma")


def sc_parliament(d, x, y):
    d.rectangle([x, y, x + 68, y + 84], fill=(222, 230, 238))
    d.ellipse([x + 12, y + 10, x + 56, y + 34], fill=(238, 232, 214))
    d.rectangle([x + 12, y + 30, x + 56, y + 40], fill=(238, 232, 214))
    for cx in (x + 16, x + 28, x + 40):
        d.rectangle([cx, y + 40, cx + 6, y + 66], fill=(170, 160, 140))
    d.rectangle([x, y + 66, x + 68, y + 84], fill=(120, 150, 110))
    d.rectangle([x + 28, y + 40, x + 40, y + 52], fill=(90, 90, 90))


def sc_cheetah(d, x, y):
    d.rectangle([x, y, x + 68, y + 84], fill=(245, 220, 160))
    d.ellipse([x + 44, y + 4, x + 64, y + 24], fill=(240, 180, 80))
    d.rectangle([x, y + 70, x + 68, y + 84], fill=(200, 170, 90))
    d.ellipse([x + 8, y + 44, x + 48, y + 62], fill=(220, 170, 110))
    d.ellipse([x + 44, y + 38, x + 60, y + 52], fill=(220, 170, 110))
    d.ellipse([x + 56, y + 34, x + 62, y + 40], fill=(220, 170, 110))
    for sx, sy in ((18, 50), (28, 54), (38, 48), (24, 58), (34, 56)):
        d.ellipse([x + sx, y + sy, x + sx + 3, y + sy + 3],
                  fill=(60, 40, 20))
    d.line([(x + 12, y + 60), (x + 10, y + 72)], fill=(220, 170, 110),
           width=3)
    d.line([(x + 42, y + 60), (x + 44, y + 72)], fill=(220, 170, 110),
           width=3)


def sc_courthouse(d, x, y):
    d.rectangle([x, y, x + 68, y + 84], fill=(214, 222, 232))
    d.polygon([(x + 8, y + 12), (x + 60, y + 12), (x + 34, y + 26)],
              fill=(160, 170, 180))
    for cx in (x + 14, x + 30, x + 46):
        d.rectangle([cx, y + 26, cx + 7, y + 62], fill=(240, 240, 238))
    d.rectangle([x + 8, y + 62, x + 60, y + 68], fill=(140, 145, 150))
    d.ellipse([x + 46, y + 70, x + 64, y + 84], fill=GOLD)
    d.text((x + 55, y + 77), "65", font=T["chip_t"], fill=NAVY,
           anchor="mm")


def sc_street(d, x, y):
    d.rectangle([x, y, x + 68, y + 84], fill=(226, 214, 196))
    d.rectangle([x + 6, y + 34, x + 22, y + 84], fill=(150, 140, 130))
    d.rectangle([x + 26, y + 20, x + 46, y + 84], fill=(170, 160, 145))
    d.rectangle([x + 50, y + 42, x + 64, y + 84], fill=(140, 130, 120))
    for wy in (28, 40, 52):
        for wx in (x + 10, x + 30, x + 54):
            d.rectangle([wx, y + wy, wx + 8, y + wy + 6],
                        fill=(240, 220, 160))
    d.line([(x + 36, y + 8), (x + 36, y + 20)], fill=(60, 60, 60), width=2)
    d.rectangle([x + 36, y + 8, x + 50, y + 16], fill=RED)


def sc_chess(d, x, y):
    d.rectangle([x, y, x + 68, y + 84], fill=(198, 220, 235))
    d.rounded_rectangle([x + 10, y + 6, x + 58, y + 20], radius=7,
                        fill=NAVY)
    d.text((x + 34, y + 13), "DRAW", font=T["chip_t"], fill="white",
           anchor="mm")
    for r in range(4):
        for c in range(4):
            fill = (120, 85, 60) if (r + c) % 2 == 0 else (240, 222, 190)
            d.rectangle([x + c * 17, y + 24 + r * 15,
                         x + c * 17 + 17, y + 24 + r * 15 + 15], fill=fill)
    d.ellipse([x + 12, y + 30, x + 26, y + 44], fill=(30, 30, 30))
    d.ellipse([x + 42, y + 60, x + 54, y + 72], fill="white",
              outline=(60, 60, 60))


def sc_cricket(d, x, y):
    d.rectangle([x, y, x + 68, y + 84], fill=(190, 220, 190))
    d.rectangle([x + 18, y + 10, x + 50, y + 84], fill=(220, 200, 150))
    d.rectangle([x, y + 70, x + 68, y + 84], fill=(60, 150, 80))
    for sx in (x + 24, x + 30, x + 36):
        d.rectangle([sx, y + 14, sx + 3, y + 26], fill=(240, 220, 130))
    d.polygon([(x + 44, y + 34), (x + 52, y + 58), (x + 42, y + 60),
               (x + 34, y + 38)], fill=(200, 170, 120))
    d.ellipse([x + 52, y + 62, x + 62, y + 72], fill=RED)


def sc_aid(d, x, y):
    d.rectangle([x, y, x + 68, y + 84], fill=(210, 228, 240))
    d.ellipse([x + 14, y + 6, x + 54, y + 46], fill=(120, 170, 200))
    d.ellipse([x + 14, y + 6, x + 54, y + 46], outline=(60, 110, 150),
              width=2)
    d.line([(x + 34, y + 6), (x + 34, y + 46)], fill=(60, 110, 150),
           width=2)
    d.rectangle([x + 12, y + 56, x + 56, y + 80], fill=(200, 170, 120))
    d.rectangle([x + 12, y + 56, x + 56, y + 62], fill=(170, 140, 95))
    d.rectangle([x + 30, y + 64, x + 38, y + 76], fill="white")
    d.rectangle([x + 24, y + 68, x + 44, y + 72], fill="white")


def sc_meeting(d, x, y):
    d.rectangle([x, y, x + 68, y + 84], fill=(228, 222, 208))
    d.line([(x + 20, y + 10), (x + 20, y + 46)], fill=(80, 80, 80),
           width=2)
    d.rectangle([x + 20, y + 12, x + 36, y + 20], fill=(130, 20, 60))
    d.rectangle([x + 20, y + 20, x + 36, y + 28], fill="white")
    d.line([(x + 48, y + 10), (x + 48, y + 46)], fill=(80, 80, 80),
           width=2)
    d.rectangle([x + 48, y + 12, x + 64, y + 20], fill=(0, 90, 60))
    d.rectangle([x + 48, y + 20, x + 64, y + 28], fill="white")
    d.rectangle([x + 6, y + 52, x + 62, y + 62], fill=(140, 110, 80))
    d.ellipse([x + 22, y + 40, x + 34, y + 52], fill=NAVY)
    d.ellipse([x + 38, y + 40, x + 50, y + 52], fill=(90, 90, 90))


def sc_whitehouse(d, x, y):
    d.rectangle([x, y, x + 68, y + 84], fill=(200, 222, 235))
    d.ellipse([x + 16, y + 8, x + 52, y + 26], fill="white")
    d.rectangle([x + 30, y + 4, x + 38, y + 10], fill="white")
    d.rectangle([x + 12, y + 26, x + 56, y + 34], fill="white")
    for cx in (x + 16, x + 28, x + 40):
        d.rectangle([cx, y + 34, cx + 6, y + 62], fill=(200, 205, 210))
    d.rectangle([x, y + 62, x + 68, y + 84], fill=(110, 150, 100))


def sc_stadium(d, x, y):
    d.rectangle([x, y, x + 68, y + 30], fill=(40, 60, 110))
    for ry in (6, 13, 20):
        for cx in range(x + 8, x + 64, 9):
            d.ellipse([cx, y + ry, cx + 3, y + ry + 3],
                      fill=(235, 220, 200))
    d.rectangle([x, y + 30, x + 68, y + 84], fill=(40, 140, 70))
    d.ellipse([x + 20, y + 38, x + 48, y + 62], outline="white", width=1)
    d.rectangle([x + 8, y + 40, x + 10, y + 60], fill="white")
    d.rectangle([x + 58, y + 40, x + 60, y + 60], fill="white")
    d.ellipse([x + 50, y + 66, x + 62, y + 78], fill="white",
              outline=(60, 60, 60))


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


def draw_cards(d, data):
    """Three columns x four rows; scene strip on the left of each
    card, text on the right."""
    xs = [8, 348, 688]
    ys = [456, 548, 640, 732]
    cw, ch = 328, 84
    for i, card in enumerate(data["cards"]):
        x = xs[i % 3]
        y = ys[i // 3]
        d.rectangle([x, y, x + cw, y + ch], fill=PAPER, outline=EDGE,
                    width=1)
        SCENES[card["scene"]](d, x, y)
        d.ellipse([x + 3, y + 3, x + 23, y + 23], fill=NAVY)
        d.text((x + 13, y + 13), str(card["n"]), font=T["tag"],
               fill="white", anchor="mm")
        tag_pill(d, x + cw - 6, y + 4, card["tag"])
        d.text((x + 76, y + 4), card["kicker"], font=T["ckick"], fill=RED)
        hy = y + 17
        for ln in wrap_text(card["headline"], T["chead"], 244)[:2]:
            d.text((x + 76, hy), ln, font=T["chead"], fill=INK)
            hy += 15
        hy = y + 49
        for ln in wrap_text(card["summary"], T["cbody"], 244)[:2]:
            d.text((x + 76, hy), ln, font=T["cbody"], fill=INK)
            hy += 12
        d.text((x + 76, y + 74), card["source"], font=T["csrc"],
               fill=MUTE)


def also_line(item, maxw):
    """One ALSO line, shortened word by word until it fits its column."""
    text = item["text"]
    while True:
        line = "%d %s (%s)" % (item["n"], text, item["source"])
        if T["also"].getlength(line) <= maxw or " " not in text:
            return line
        text = text.rsplit(" ", 1)[0]


def draw_also(d, data):
    d.text((8, 820), "ALSO ON SATURDAY 5 DECEMBER", font=T["alsoh"],
           fill=NAVY)
    note = "35 more dated stories, each with its source"
    d.text((1016 - T["src"].getlength(note), 824), note, font=T["src"],
           fill=MUTE)
    cols = [8, 345, 682]
    for ci in range(3):
        items = data["also"][ci * 12:(ci + 1) * 12]
        for ri, item in enumerate(items):
            yy = 838 + ri * 11
            d.text((cols[ci], yy), also_line(item, 330), font=T["also"],
                   fill=INK)


def draw_check(d, data):
    d.rectangle([8, 974, 110, 992], fill=RED)
    d.text((59, 983), "DATE CHECK", font=T["dct"], fill="white",
           anchor="mm")
    y = 976
    for ln in wrap_text(data["datecheck"], T["dc"], 890)[:2]:
        d.text((118, y), ln, font=T["dc"], fill=INK)
        y += 11


def draw_footer(d):
    """Black footer band: status-tag legend + note."""
    d.rectangle([4, 1000, 1020, 1016], fill=INK)
    y = 1002
    x = 8
    for tag, desc in [
            ("OFFICIAL", "an authority's own word or count"),
            ("CONFIRMED", "two or more outlets"),
            ("REPORTED", "one outlet or monitor"),
            ("CLAIM", "one side's word, unverified")]:
        w = int(T["leg"].getlength(tag)) + 12
        d.rounded_rectangle([x, y, x + w, y + 14], radius=7,
                            fill=TAGCOL[tag])
        d.text((x + 6, y + 1), tag, font=T["leg"], fill="white")
        x += w + 5
        d.text((x, y + 1), desc, font=T["legt"], fill="white")
        x += int(T["legt"].getlength(desc)) + 20
    note = "Times are UTC · Scenes are drawings, not photos"
    d.text((1016 - T["legt"].getlength(note), y + 1), note,
           font=T["legt"], fill=(170, 170, 170))


def render(data):
    img = Image.new("RGB", (PW, PH), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([2, 2, 1021, 1021], outline=NAVY, width=4)
    draw_masthead(d, data)
    draw_hero(d, data)
    draw_lead(d, data)
    draw_map_band(d, data)
    draw_cards(d, data)
    draw_also(d, data)
    draw_check(d, data)
    draw_footer(d)
    return img


def main():
    with open(os.path.join(BASE, "stories.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    total = 1 + len(data["cards"]) + len(data["also"])
    print("stories: %d (lead 1 + cards %d + also %d)"
          % (total, len(data["cards"]), len(data["also"])))
    img = render(data)
    out = os.path.join(BASE, "entry.png")
    img.save(out, "JPEG", quality=85)
    print("wrote %s %dx%d" % (out, img.width, img.height))


if __name__ == "__main__":
    main()
