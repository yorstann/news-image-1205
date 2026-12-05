"""Render the Saturday 5 December 2026 broadsheet news image.

Reads stories.json in this directory and draws a 1024x1024 JPEG:
navy masthead, giant serif date headline, red sub-headline, UTC strip,
lead story with a rate chart, world map with numbered pins, 12 numbered
story cards with flat drawn scenes and status tags, a dense ALSO ON
list, a DATE CHECK strip and a status-tag legend. Deterministic:
identical input always yields byte-identical output.
"""

import json
import os

from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
PW, PH = 1024, 1024

CREAM = (246, 241, 229)
PAPER = (253, 252, 248)
NAVY = (18, 40, 75)
RED = (176, 30, 36)
GOLD = (232, 185, 60)
INK = (28, 28, 28)
MUTE = (105, 105, 105)
SEA = (207, 224, 234)
LAND = (232, 221, 192)
EDGE = (150, 150, 150)

TAGCOL = {
    "OFFICIAL": (31, 95, 208),
    "CONFIRMED": (30, 125, 50),
    "REPORTED": (194, 87, 11),
    "CLAIM": (176, 30, 36),
}

SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANSB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SERIFB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def fnt(path, size):
    return ImageFont.truetype(path, size)


T = {
    "mast": fnt(SANSB, 21),
    "count": fnt(SANSB, 13),
    "date": fnt(SERIFB, 58),
    "sub": fnt(SANSB, 21),
    "utclab": fnt(SANSB, 14),
    "utc": fnt(SANS, 13),
    "utct": fnt(SANSB, 13),
    "kick": fnt(SANSB, 12),
    "lead": fnt(SERIFB, 27),
    "body": fnt(SANS, 13),
    "why": fnt(SANS, 13),
    "src": fnt(SANS, 10),
    "mapt": fnt(SANSB, 13),
    "mapn": fnt(SANS, 10),
    "mapl": fnt(SANS, 10),
    "ckick": fnt(SANSB, 11),
    "chead": fnt(SERIFB, 14),
    "cbody": fnt(SANS, 11),
    "csrc": fnt(SANS, 10),
    "tag": fnt(SANSB, 10),
    "alsoh": fnt(SERIFB, 15),
    "also": fnt(SANS, 10),
    "dc": fnt(SANS, 11),
    "dct": fnt(SANSB, 11),
    "leg": fnt(SANSB, 10),
    "legt": fnt(SANS, 10),
    "huge": fnt(SANSB, 26),
    "mid": fnt(SANSB, 16),
    "sm": fnt(SANSB, 11),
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


def fit_center(d, text, cy, font, color, maxw, start_size):
    """Draw text centred at cy, shrinking the font until it fits."""
    size = start_size
    cur = font
    while cur.getlength(text) > maxw and size > 13:
        size -= 1
        cur = fnt(SANSB, size)
    d.text((PW // 2, cy), text, font=cur, fill=color, anchor="ma")
    return cur


def draw_top(d, data):
    d.rectangle([4, 4, 1020, 40], fill=NAVY)
    d.text((14, 10), "THE WORLD ON ONE PAGE", font=T["mast"], fill="white")
    cw = T["count"].getlength(data["counts"])
    d.text((1010 - cw, 13), data["counts"], font=T["count"], fill=GOLD)
    d.text((PW // 2, 46), data["date"], font=T["date"], fill=NAVY,
           anchor="ma")
    fit_center(d, data["subhead"], 112, T["sub"], RED, 1000, 21)


def draw_utc(d, data):
    d.rectangle([4, 138, 1020, 160], fill=NAVY)
    d.text((12, 143), "SATURDAY IN UTC", font=T["utclab"], fill=GOLD)
    items = data["utc"]
    spans = []
    for when, what in items:
        spans.append(int(T["utct"].getlength(when)) + 5 +
                      int(T["utc"].getlength(what)))
    total = sum(spans)
    start = 148
    gap = max(10, (1016 - start - total) // max(1, len(items) - 1))
    x = start
    for (when, what), _w in zip(items, spans):
        d.text((x, 144), when, font=T["utct"], fill=GOLD)
        x += int(T["utct"].getlength(when)) + 5
        d.text((x, 144), what, font=T["utc"], fill="white")
        x += int(T["utc"].getlength(what)) + gap


def draw_lead(d, data):
    lead = data["lead"]
    x0, y0, x1, y1 = 8, 166, 640, 388
    d.rectangle([x0, y0, x1, y1], outline=EDGE, width=1)
    d.text((x0 + 10, y0 + 8), lead["kicker"], font=T["kick"], fill=RED)
    tag_pill(d, x1 - 8, y0 + 6, lead["tag"])
    y = y0 + 26
    for ln in wrap_text(lead["headline"], T["lead"], x1 - x0 - 20)[:2]:
        d.text((x0 + 10, y), ln, font=T["lead"], fill=INK)
        y += 30
    y = y0 + 90
    for ln in wrap_text(lead["body"], T["body"], x1 - x0 - 20)[:2]:
        d.text((x0 + 10, y), ln, font=T["body"], fill=INK)
        y += 17
    # data visual: repo-rate bars, before vs now, plus growth call-out.
    # Values ride inside their bars (white on colour) so nothing can
    # collide with the body text above or the labels below.
    cy = y0 + 124
    base = cy + 34
    d.line([(x0 + 10, base), (x0 + 330, base)], fill=NAVY, width=2)
    bars = [("BEFORE", 5.50, (120, 130, 140)), ("NOW", 6.00, RED)]
    for i, (lab, val, col) in enumerate(bars):
        bx = x0 + 30 + i * 110
        bh = int(val * 5)
        d.rectangle([bx, base - bh, bx + 56, base], fill=col)
        d.text((bx + 28, base - bh + 8), "%.2f%%" % val, font=T["sm"],
               fill="white", anchor="ma")
        d.text((bx + 28, base + 4), lab, font=T["sm"], fill=MUTE,
               anchor="ma")
    d.text((x0 + 380, cy + 2), "FY27 GROWTH", font=T["sm"], fill=MUTE)
    d.text((x0 + 380, cy + 16), "7.5%", font=T["huge"], fill=NAVY)
    d.text((x0 + 470, cy + 24), "forecast", font=T["body"], fill=INK)
    y = y0 + 176
    why = "WHY IT MATTERS  " + lead["why"]
    for ln in wrap_text(why, T["why"], x1 - x0 - 20)[:2]:
        d.text((x0 + 10, y), ln, font=T["why"], fill=INK)
        y += 17
    d.text((x0 + 10, y1 - 16), lead["source"], font=T["src"], fill=MUTE)


def draw_map(d, data):
    x0, y0, x1, y1 = 648, 166, 1016, 388
    d.rectangle([x0, y0, x1, y1], outline=EDGE, width=1)
    d.text((x0 + 8, y0 + 6), data["map_title"], font=T["mapt"], fill=RED)
    note = data["map_note"]
    d.text((x1 - 8 - T["mapn"].getlength(note), y0 + 8), note,
           font=T["mapn"], fill=MUTE)
    mx0, my0, mx1, my1 = x0 + 8, y0 + 24, x1 - 8, y0 + 158
    d.rectangle([mx0, my0, mx1, my1], fill=SEA)
    land = [
        [(664, 214), (700, 200), (742, 206), (748, 224), (726, 246),
         (700, 252), (676, 240), (662, 226)],
        [(748, 196), (764, 194), (768, 204), (752, 206)],
        [(726, 262), (748, 260), (756, 282), (744, 306), (730, 292),
         (724, 272)],
        [(812, 222), (842, 216), (858, 228), (852, 258), (838, 282),
         (822, 262), (810, 240)],
        [(806, 200), (836, 192), (848, 202), (838, 214), (818, 214),
         (806, 208)],
        [(856, 196), (960, 190), (1000, 202), (992, 232), (960, 250),
         (920, 252), (880, 244), (858, 224)],
        [(930, 258), (952, 256), (956, 268), (934, 270)],
        [(952, 282), (992, 280), (996, 298), (960, 302), (950, 292)],
    ]
    for poly in land:
        d.polygon(poly, fill=LAND)
    for pin in data["map_pins"]:
        px, py = pin["x"], pin["y"]
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=NAVY)
        d.text((px, py), str(pin["n"]), font=T["mapl"], fill="white",
               anchor="mm")
    groups = [data["map_legend"][0:5], data["map_legend"][5:10],
              data["map_legend"][10:13]]
    for ci, col in enumerate(groups):
        lx = x0 + 8 + ci * 128
        for ri, item in enumerate(col):
            d.text((lx, y0 + 164 + ri * 11), item, font=T["mapl"],
                   fill=INK)


# ---- flat drawn scenes: one 52 px strip per card ----

def sc_mine(d, x, y, w):
    d.rectangle([x, y, x + w, y + 52], fill=(238, 222, 180))
    # sun left of the pyramid, clear of the number badge and the pill
    d.ellipse([x + 28, y + 6, x + 48, y + 26], fill=(240, 190, 90))
    d.polygon([(x + 30, y + 52), (x + 60, y + 12), (x + 90, y + 52)],
              fill=(120, 100, 80))
    d.line([(x + 60, y + 12), (x + 60, y + 52)], fill=(80, 70, 60),
           width=3)
    d.rectangle([x + 110, y + 30, x + 170, y + 52], fill=(170, 140, 100))
    d.rectangle([x + 120, y + 36, x + 132, y + 44], fill=(90, 110, 130))
    d.rectangle([x + 140, y + 36, x + 152, y + 44], fill=(90, 110, 130))
    d.rectangle([x + 180, y + 38, x + 225, y + 52], fill=(90, 90, 90))
    d.ellipse([x + 188, y + 48, x + 196, y + 52], fill=(30, 30, 30))
    d.ellipse([x + 212, y + 48, x + 220, y + 52], fill=(30, 30, 30))


def sc_bitcoin(d, x, y, w):
    d.rectangle([x, y, x + w, y + 52], fill=NAVY)
    d.ellipse([x + 18, y + 8, x + 58, y + 48], fill=GOLD)
    d.text((x + 38, y + 28), "B", font=T["huge"], fill=NAVY, anchor="mm")
    # short label, kept left of the status pill; bars kept short so
    # their tops stay well below the label (no overlap with the text)
    d.text((x + 70, y + 6), "under $50k", font=T["mid"], fill="white")
    bars = [20, 17, 18, 13, 9]
    bx = x + 70
    for i, bh in enumerate(bars):
        d.rectangle([bx + i * 16, y + 48 - bh, bx + i * 16 + 10, y + 48],
                    fill=RED if i == len(bars) - 1 else (200, 80, 80))
    d.text((x + w - 8, y + 36), "fear: record low", font=T["sm"],
           fill=GOLD, anchor="ra")


def sc_parliament(d, x, y, w):
    d.rectangle([x, y, x + w, y + 52], fill=(222, 230, 238))
    d.rectangle([x, y + 42, x + w, y + 52], fill=(120, 150, 110))
    d.line([(x + w // 2, y + 2), (x + w // 2, y + 8)], fill=(80, 80, 80),
           width=1)
    d.polygon([(x + w // 2, y + 2), (x + w // 2 + 12, y + 5),
               (x + w // 2, y + 8)], fill=(255, 153, 51))
    d.ellipse([x + w // 2 - 24, y + 8, x + w // 2 + 24, y + 26],
              fill=(238, 232, 214))
    d.rectangle([x + 40, y + 26, x + w - 40, y + 42], fill=(238, 232, 214))
    for cx in range(x + 52, x + w - 52, 22):
        d.rectangle([cx, y + 28, cx + 5, y + 42], fill=(170, 160, 140))
    d.rectangle([x + 100, y + 34, x + w - 100, y + 42], fill=(90, 90, 90))


def sc_cheetah(d, x, y, w):
    d.rectangle([x, y, x + w, y + 52], fill=(245, 220, 160))
    d.ellipse([x + w - 46, y + 4, x + w - 22, y + 28], fill=(240, 180, 80))
    d.rectangle([x, y + 40, x + w, y + 52], fill=(200, 170, 90))
    d.line([(x + 30, y + 14), (x + 30, y + 40)], fill=(120, 85, 60),
           width=3)
    d.ellipse([x + 8, y + 8, x + 52, y + 20], fill=(90, 140, 90))
    d.ellipse([x + 110, y + 26, x + 180, y + 44], fill=(220, 170, 110))
    d.ellipse([x + 176, y + 22, x + 196, y + 38], fill=(220, 170, 110))
    d.ellipse([x + 186, y + 18, x + 192, y + 24], fill=(220, 170, 110))
    for sx, sy in ((125, 32), (145, 36), (165, 30), (135, 40), (155, 41)):
        d.ellipse([x + sx, y + sy, x + sx + 3, y + sy + 3], fill=(60, 40, 20))
    d.line([(x + 116, y + 44), (x + 112, y + 52)], fill=(220, 170, 110),
           width=3)
    d.line([(x + 172, y + 44), (x + 176, y + 52)], fill=(220, 170, 110),
           width=3)
    d.line([(x + 196, y + 28), (x + 206, y + 20)], fill=(220, 170, 110),
           width=3)


def sc_courthouse(d, x, y, w):
    d.rectangle([x, y, x + w, y + 52], fill=(214, 222, 232))
    d.polygon([(x + 60, y + 8), (x + 187, y + 8), (x + 123, y + 22)],
              fill=(160, 170, 180))
    d.rectangle([x + 70, y + 22, x + 177, y + 52], fill=(240, 240, 238))
    for cx in (x + 82, x + 112, x + 142):
        d.rectangle([cx, y + 26, cx + 9, y + 52], fill=(180, 185, 190))
    d.rectangle([x + 60, y + 48, x + 187, y + 52], fill=(140, 145, 150))
    d.ellipse([x + 192, y + 22, x + 222, y + 48], fill=GOLD)
    d.text((x + 207, y + 32), "65", font=T["mid"], fill=NAVY, anchor="mm")
    d.text((x + 207, y + 44), "yrs", font=T["sm"], fill=NAVY, anchor="ma")


def sc_street(d, x, y, w):
    d.rectangle([x, y, x + w, y + 52], fill=(226, 214, 196))
    d.rectangle([x + 12, y + 16, x + 70, y + 52], fill=(150, 140, 130))
    d.rectangle([x + 80, y + 8, x + 150, y + 52], fill=(170, 160, 145))
    d.rectangle([x + 160, y + 22, x + 210, y + 52], fill=(140, 130, 120))
    for wy in (20, 32):
        for wx in (x + 22, x + 44, x + 92, x + 116, x + 172, x + 190):
            d.rectangle([wx, y + wy, wx + 10, y + wy + 8],
                        fill=(240, 220, 160))
    d.line([(x + 48, y + 30), (x + 48, y + 48)], fill=(60, 60, 60), width=2)
    d.rectangle([x + 36, y + 18, x + 60, y + 30], fill=RED)
    d.ellipse([x + 100, y + 40, x + 106, y + 46], fill=NAVY)
    d.ellipse([x + 120, y + 42, x + 126, y + 48], fill=NAVY)
    d.ellipse([x + 138, y + 40, x + 144, y + 46], fill=NAVY)


def sc_chess(d, x, y, w):
    d.rectangle([x, y, x + w, y + 34], fill=(198, 220, 235))
    d.rounded_rectangle([x + 28, y + 6, x + 92, y + 22], radius=8,
                        fill=NAVY)
    d.text((x + 60, y + 14), "DRAW", font=T["sm"], fill="white",
           anchor="mm")
    d.text((x + w // 2 + 20, y + 21), "41 moves · 5–3", font=T["sm"],
           fill=NAVY, anchor="mm")
    for i in range(8):
        cx0 = x + i * (w // 8)
        fill = (120, 85, 60) if i % 2 == 0 else (240, 222, 190)
        d.rectangle([cx0, y + 34, cx0 + w // 8, y + 52], fill=fill)
    d.ellipse([x + 52, y + 30, x + 66, y + 44], fill=(30, 30, 30))
    d.ellipse([x + 150, y + 32, x + 162, y + 44], fill="white",
              outline=(60, 60, 60))
    d.ellipse([x + 196, y + 30, x + 208, y + 42], fill=(30, 30, 30))


def sc_cricket(d, x, y, w):
    d.rectangle([x, y, x + w, y + 52], fill=(190, 220, 190))
    d.rectangle([x, y + 30, x + w, y + 52], fill=(60, 150, 80))
    d.rectangle([x + 60, y + 30, x + w - 60, y + 52], fill=(220, 200, 150))
    for sx in (x + 70, x + 76, x + 82):
        d.rectangle([sx, y + 34, sx + 3, y + 46], fill=(240, 220, 130))
    d.rectangle([x + 70, y + 32, x + 85, y + 34], fill=(150, 110, 60))
    d.polygon([(x + 160, y + 10), (x + 168, y + 34), (x + 158, y + 36),
               (x + 150, y + 14)], fill=(200, 170, 120))
    d.rectangle([x + 158, y + 34, x + 164, y + 48], fill=(120, 85, 50))
    d.ellipse([x + 200, y + 36, x + 212, y + 48], fill=RED)


def sc_aid(d, x, y, w):
    d.rectangle([x, y, x + w, y + 52], fill=(210, 228, 240))
    d.ellipse([x + 16, y + 8, x + 56, y + 48], fill=(120, 170, 200))
    d.ellipse([x + 16, y + 8, x + 56, y + 48], outline=(60, 110, 150),
              width=2)
    d.arc([x + 22, y + 12, x + 50, y + 44], 200, 340, fill=(60, 110, 150),
          width=2)
    d.line([(x + 36, y + 8), (x + 36, y + 48)], fill=(60, 110, 150),
           width=2)
    d.rectangle([x + 80, y + 26, x + 140, y + 52], fill=(200, 170, 120))
    d.rectangle([x + 80, y + 26, x + 140, y + 32], fill=(170, 140, 95))
    d.rectangle([x + 104, y + 34, x + 112, y + 48], fill="white")
    d.rectangle([x + 98, y + 40, x + 118, y + 44], fill="white")
    d.rectangle([x + 150, y + 32, x + 200, y + 52], fill=(180, 150, 105))
    d.rectangle([x + 150, y + 32, x + 200, y + 38], fill=(150, 120, 85))
    # amount sits left of the crates, clear of the status pill
    d.text((x + 64, y + 10), "$2.8bn", font=T["mid"], fill=NAVY)


def sc_meeting(d, x, y, w):
    d.rectangle([x, y, x + w, y + 52], fill=(228, 222, 208))
    d.rectangle([x + 60, y + 34, x + 187, y + 52], fill=(140, 110, 80))
    d.rectangle([x + 60, y + 34, x + 187, y + 38], fill=(110, 85, 60))
    d.line([(x + 90, y + 6), (x + 90, y + 34)], fill=(80, 80, 80), width=2)
    d.rectangle([x + 90, y + 8, x + 118, y + 16], fill=(130, 20, 60))
    d.rectangle([x + 90, y + 16, x + 118, y + 24], fill="white")
    d.line([(x + 160, y + 6), (x + 160, y + 34)], fill=(80, 80, 80),
           width=2)
    d.rectangle([x + 160, y + 8, x + 188, y + 16], fill=(0, 90, 60))
    d.rectangle([x + 160, y + 16, x + 188, y + 24], fill="white")
    d.ellipse([x + 116, y + 22, x + 128, y + 34], fill=NAVY)
    d.ellipse([x + 132, y + 22, x + 144, y + 34], fill=(90, 90, 90))


def sc_whitehouse(d, x, y, w):
    d.rectangle([x, y, x + w, y + 52], fill=(200, 222, 235))
    d.rectangle([x, y + 42, x + w, y + 52], fill=(110, 150, 100))
    d.rectangle([x + 70, y + 20, x + 177, y + 42], fill="white")
    d.ellipse([x + 103, y + 8, x + 143, y + 24], fill="white")
    d.rectangle([x + 118, y + 4, x + 128, y + 10], fill="white")
    for cx in (x + 82, x + 106, x + 130, x + 154):
        d.rectangle([cx, y + 24, cx + 6, y + 42], fill=(200, 205, 210))
    d.rectangle([x + 30, y + 28, x + 60, y + 42], fill=(230, 230, 225))
    d.rectangle([x + 190, y + 28, x + 220, y + 42], fill=(230, 230, 225))


def sc_stadium(d, x, y, w):
    d.rectangle([x, y, x + w, y + 52], fill=(40, 60, 110))
    for ry in (6, 13, 20):
        for cx in range(x + 12, x + w - 6, 9):
            d.ellipse([cx, y + ry, cx + 3, y + ry + 3],
                      fill=(235, 220, 200))
    d.rectangle([x, y + 26, x + w, y + 52], fill=(40, 140, 70))
    d.rectangle([x, y + 26, x + w, y + 28], fill="white")
    d.ellipse([x + w // 2 - 14, y + 28, x + w // 2 + 14, y + 48],
              outline="white", width=1)
    d.rectangle([x + 8, y + 32, x + 10, y + 48], fill="white")
    d.rectangle([x + 34, y + 32, x + 36, y + 48], fill="white")
    d.rectangle([x + 8, y + 32, x + 36, y + 34], fill="white")
    bx, by = x + w - 52, y + 40
    d.ellipse([bx - 9, by - 9, bx + 9, by + 9], fill="white",
              outline=(60, 60, 60))
    d.polygon([(bx, by - 4), (bx + 4, by - 1), (bx + 2, by + 4),
               (bx - 2, by + 4), (bx - 4, by - 1)], fill=(30, 30, 30))
    # no text in the stands band: the 12:30 UTC kickoff is already in
    # the summary below, and a label up here sat too close to the top
    # edge and read as clipped.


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
    xs = [8, 261, 514, 767]
    ys = [392, 534, 676]
    cw, ch = 247, 142
    for i, card in enumerate(data["cards"]):
        x = xs[i % 4]
        y = ys[i // 4]
        d.rectangle([x, y, x + cw, y + ch], fill=PAPER, outline=EDGE,
                    width=1)
        SCENES[card["scene"]](d, x, y, cw)
        d.ellipse([x + 3, y + 3, x + 23, y + 23], fill=NAVY)
        d.text((x + 13, y + 13), str(card["n"]), font=T["tag"],
               fill="white", anchor="mm")
        tag_pill(d, x + cw - 6, y + 5, card["tag"])
        d.text((x + 6, y + 57), card["kicker"], font=T["ckick"], fill=RED)
        hy = y + 70
        for ln in wrap_text(card["headline"], T["chead"], cw - 12)[:3]:
            d.text((x + 6, hy), ln, font=T["chead"], fill=INK)
            hy += 17
        hy += 2
        for ln in wrap_text(card["summary"], T["cbody"], cw - 12)[:2]:
            d.text((x + 6, hy), ln, font=T["cbody"], fill=INK)
            hy += 13
        d.text((x + 6, y + ch - 11), card["source"], font=T["csrc"],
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
    d.text((8, 822), "ALSO ON SATURDAY 5 DECEMBER", font=T["alsoh"],
           fill=NAVY)
    note = "35 more dated stories, each with its source"
    d.text((1016 - T["src"].getlength(note), 826), note, font=T["src"],
           fill=MUTE)
    cols = [8, 345, 682]
    for ci in range(3):
        items = data["also"][ci * 12:(ci + 1) * 12]
        for ri, item in enumerate(items):
            yy = 840 + ri * 11
            d.text((cols[ci], yy), also_line(item, 330), font=T["also"],
                   fill=INK)


def draw_check(d, data):
    d.rectangle([8, 970, 110, 988], fill=RED)
    d.text((59, 979), "DATE CHECK", font=T["dct"], fill="white",
           anchor="mm")
    y = 972
    for ln in wrap_text(data["datecheck"], T["dc"], 890)[:2]:
        d.text((118, y), ln, font=T["dc"], fill=INK)
        y += 13


def draw_legend(d):
    y = 1000
    x = 8
    for tag, desc in [
            ("OFFICIAL", "an authority's own word or count"),
            ("CONFIRMED", "two or more outlets"),
            ("REPORTED", "one outlet or monitor"),
            ("CLAIM", "one side's word, unverified")]:
        w = int(T["leg"].getlength(tag)) + 12
        d.rounded_rectangle([x, y, x + w, y + 16], radius=8,
                            fill=TAGCOL[tag])
        d.text((x + 6, y + 2), tag, font=T["leg"], fill="white")
        x += w + 5
        d.text((x, y + 2), desc, font=T["legt"], fill=INK)
        x += int(T["legt"].getlength(desc)) + 20
    note = "Times are UTC · Scenes are drawings, not photos"
    d.text((1016 - T["legt"].getlength(note), y + 2), note,
           font=T["legt"], fill=MUTE)


def render(data):
    img = Image.new("RGB", (PW, PH), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle([2, 2, 1021, 1021], outline=NAVY, width=4)
    draw_top(d, data)
    draw_utc(d, data)
    draw_lead(d, data)
    draw_map(d, data)
    draw_cards(d, data)
    draw_also(d, data)
    draw_check(d, data)
    draw_legend(d)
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
