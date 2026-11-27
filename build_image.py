#!/usr/bin/env python3
"""Build entry.png: a newspaper front-page infographic for 27 November 2026.

Deterministic: fixed fonts, no randomness, no timestamps. All text is rendered
with PIL TrueType fonts; pictograms are flat PIL shapes. Drawn at 2x and
downsampled for smooth edges.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
S = 2  # supersampling factor
PAPER = (245, 240, 227)
TINT = (231, 224, 205)
INK = (18, 18, 18)
RED = (200, 30, 36)
GREY = (120, 116, 106)
WHITE = (250, 247, 240)

FONT_DIR = "/usr/share/fonts/truetype/noto/"
F_BLACK = FONT_DIR + "NotoSans-Black.ttf"
F_BOLD = FONT_DIR + "NotoSans-Bold.ttf"
F_REG = FONT_DIR + "NotoSans-Regular.ttf"

_fc = {}


def font(path, size):
    key = (path, size)
    if key not in _fc:
        _fc[key] = ImageFont.truetype(path, int(round(size * S)))
    return _fc[key]


img = Image.new("RGB", (W * S, H * S), PAPER)
d = ImageDraw.Draw(img)


def sc(pts):
    return [v * S for v in pts]


def rect(x0, y0, x1, y1, fill=None, outline=None, width=1):
    d.rectangle(sc([x0, y0, x1, y1]), fill=fill, outline=outline, width=width * S)


def rrect(x0, y0, x1, y1, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(sc([x0, y0, x1, y1]), radius=r * S, fill=fill,
                        outline=outline, width=width * S)


def ell(x0, y0, x1, y1, fill=None, outline=None, width=1):
    d.ellipse(sc([x0, y0, x1, y1]), fill=fill, outline=outline, width=width * S)


def poly(pts, fill=None):
    d.polygon([(x * S, y * S) for x, y in pts], fill=fill)


def line(pts, fill=INK, width=1):
    d.line([(x * S, y * S) for x, y in pts], fill=fill, width=int(width * S), joint="curve")


def rot_ellipse(cx, cy, rx, ry, ang_deg, n=72):
    a = math.radians(ang_deg)
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        out.append((cx + x * math.cos(a) - y * math.sin(a),
                    cy + x * math.sin(a) + y * math.cos(a)))
    return out


def text_w(s, f):
    return d.textlength(s, font=f) / S


def text(x, y, s, f, fill=INK):
    d.text((x * S, y * S), s, font=f, fill=fill)


def spaced(x, y, s, f, fill, track):
    for ch in s:
        text(x, y, ch, f, fill)
        x += text_w(ch, f) + track
    return x


def spaced_w(s, f, track):
    return sum(text_w(c, f) + track for c in s) - track


# ----------------------------------------------------------------- pictograms
def pic_drone(ox, oy):
    # quadcopter: X arms, four rotor rings, body, camera eye; motion dashes
    cx, cy = ox + 75, oy + 74
    for dx, dy in ((-44, -34), (44, -34), (-44, 34), (44, 34)):
        line([(cx, cy), (cx + dx, cy + dy)], fill=INK, width=7)
    for dx, dy in ((-44, -34), (44, -34), (-44, 34), (44, 34)):
        ell(cx + dx - 24, cy + dy - 9, cx + dx + 24, cy + dy + 9, outline=INK, width=4)
        ell(cx + dx - 3, cy + dy - 3, cx + dx + 3, cy + dy + 3, fill=INK)
    rrect(cx - 20, cy - 13, cx + 20, cy + 13, 8, fill=RED)
    ell(cx - 8, cy + 8, cx + 8, cy + 24, fill=INK)
    ell(cx - 3, cy + 12, cx + 3, cy + 18, fill=PAPER)
    for yy, x0, x1 in ((18, 6, 30), (130, 4, 26), (130, 118, 142)):
        line([(ox + x0, oy + yy), (ox + x1, oy + yy)], fill=GREY, width=3)


def pic_sinkingship(ox, oy):
    # tilted tanker going down at the bow, waves over the hull
    poly([(ox + 16, oy + 62), (ox + 118, oy + 84), (ox + 108, oy + 106),
          (ox + 26, oy + 88)], fill=INK)
    rect(ox + 34, oy + 48, ox + 58, oy + 68, fill=GREY)
    poly([(ox + 60, oy + 52), (ox + 84, oy + 58), (ox + 84, oy + 76), (ox + 60, oy + 70)], fill=RED)
    line([(ox + 100, oy + 66), (ox + 108, oy + 40)], fill=INK, width=3)
    # bubbles rising
    for bx, by, r in ((124, 52, 5), (134, 34, 4), (118, 22, 3), (140, 58, 3)):
        ell(ox + bx - r, oy + by - r, ox + bx + r, oy + by + r, outline=INK, width=2)
    # waves
    for k, (yy, col) in enumerate(((102, INK), (120, GREY), (136, INK))):
        pts = []
        for i in range(0, 151, 3):
            pts.append((ox + i, oy + yy + 5 * math.sin((i + k * 25) / 150 * 6 * math.pi)))
        line(pts, fill=col, width=4)


def pic_refinery(ox, oy):
    # storage tanks + tower; flame and smoke above
    rrect(ox + 8, oy + 84, ox + 62, oy + 132, 6, fill=INK)
    rrect(ox + 70, oy + 84, ox + 124, oy + 132, 6, fill=GREY)
    rect(ox + 92, oy + 34, ox + 104, oy + 132, fill=INK)
    rect(ox + 86, oy + 30, ox + 110, oy + 38, fill=INK)
    # flame
    poly([(ox + 88, oy + 30), (ox + 94, oy + 8), (ox + 99, oy + 20),
          (ox + 103, oy + 2), (ox + 110, oy + 30)], fill=RED)
    poly([(ox + 94, oy + 30), (ox + 99, oy + 16), (ox + 104, oy + 30)], fill=INK)
    # smoke puffs
    for sx, sy, r in ((52, 22, 12), (70, 12, 9), (36, 12, 8)):
        ell(ox + sx - r, oy + sy - r, ox + sx + r, oy + sy + r, fill=GREY)
    rect(ox + 4, oy + 132, ox + 146, oy + 140, fill=INK)
    line([(ox + 20, oy + 96), (ox + 20, oy + 122)], fill=WHITE, width=2)
    line([(ox + 82, oy + 96), (ox + 82, oy + 122)], fill=WHITE, width=2)


def pic_chain(ox, oy):
    # two chain links, one broken open, with a gap and motion marks
    poly(rot_ellipse(ox + 48, oy + 66, 34, 20, -30), fill=None)
    # left link (closed) drawn as thick ring
    pts = rot_ellipse(ox + 48, oy + 62, 32, 19, -30)
    line(pts + [pts[0]], fill=INK, width=11)
    # right link (broken): arc with a gap
    pts = rot_ellipse(ox + 104, oy + 92, 32, 19, -30)
    line(pts[10:58], fill=GREY, width=11)
    line(pts[64:] + pts[:4], fill=GREY, width=11)
    # break sparks
    for dx, dy in ((-8, -14), (2, -18), (12, -12)):
        line([(ox + 92 + dx, oy + 62 + dy + 12), (ox + 92 + dx, oy + 62 + dy)], fill=RED, width=3)
    # freed figures: simple raised-arm person
    ell(ox + 118, oy + 16, ox + 132, oy + 30, fill=RED)
    line([(ox + 125, oy + 30), (ox + 125, oy + 52)], fill=INK, width=5)
    line([(ox + 125, oy + 36), (ox + 110, oy + 24)], fill=INK, width=4)
    line([(ox + 125, oy + 36), (ox + 140, oy + 24)], fill=INK, width=4)
    line([(ox + 125, oy + 52), (ox + 116, oy + 70)], fill=INK, width=4)
    line([(ox + 125, oy + 52), (ox + 134, oy + 70)], fill=INK, width=4)


def pic_missile(ox, oy):
    # diagonal missile with fins and exhaust, star accents
    line([(ox + 44, oy + 106), (ox + 100, oy + 50)], fill=INK, width=20)
    poly([(ox + 100, oy + 50), (ox + 118, oy + 30), (ox + 124, oy + 26),
          (ox + 122, oy + 44), (ox + 106, oy + 62)], fill=RED)
    poly([(ox + 52, oy + 92), (ox + 34, oy + 96), (ox + 48, oy + 110)], fill=GREY)
    poly([(ox + 92, oy + 52), (ox + 96, oy + 34), (ox + 110, oy + 48)], fill=GREY)
    # exhaust flame
    poly([(ox + 40, oy + 102), (ox + 22, oy + 118), (ox + 16, oy + 132),
          (ox + 30, oy + 128), (ox + 46, oy + 116)], fill=RED)
    poly([(ox + 38, oy + 108), (ox + 28, oy + 120), (ox + 38, oy + 118)], fill=INK)
    # smoke trail dots
    for bx, by, r in ((20, 96, 4), (12, 112, 5), (26, 130, 4), (8, 84, 3)):
        ell(ox + bx - r, oy + by - r, ox + bx + r, oy + by + r, fill=GREY)
    # stars
    for sx, sy in ((30, 26), (128, 116), (70, 16)):
        line([(ox + sx - 6, oy + sy), (ox + sx + 6, oy + sy)], fill=INK, width=2)
        line([(ox + sx, oy + sy - 6), (ox + sx, oy + sy + 6)], fill=INK, width=2)


def pic_virus(ox, oy):
    # microbe: spiked circle with inner dots, plus a medical cross badge
    cx, cy = ox + 66, oy + 70
    for k in range(10):
        a = 2 * math.pi * k / 10
        x0, y0 = cx + 34 * math.cos(a), cy + 34 * math.sin(a)
        x1, y1 = cx + 50 * math.cos(a), cy + 50 * math.sin(a)
        line([(x0, y0), (x1, y1)], fill=INK, width=5)
        ell(x1 - 6, y1 - 6, x1 + 6, y1 + 6, fill=INK)
    ell(cx - 36, cy - 36, cx + 36, cy + 36, fill=RED)
    for dx, dy, r in ((-14, -8, 7), (12, -16, 5), (4, 12, 8), (-16, 14, 4), (16, 6, 4)):
        ell(cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r, fill=PAPER)
    # cross badge
    bx, by = ox + 116, oy + 108
    ell(bx - 20, by - 20, bx + 20, by + 20, fill=INK, outline=WHITE, width=3)
    rect(bx - 3, by - 11, bx + 3, by + 11, fill=WHITE)
    rect(bx - 11, by - 3, bx + 11, by + 3, fill=WHITE)


# -------------------------------------------------------------------- stories
STORIES = [
    ("MIDDLE EAST", "DRONE STRIKE IN KUWAIT KILLS TWO ITALIANS", "Tehran denies the attack", pic_drone),
    ("EUROPE", "DIESEL TANKER SINKS OFF IBIZA", "One crew member dead", pic_sinkingship),
    ("ASIA", "BANGKOK REFINERY BLAST INJURES SEVEN", "Four in critical condition", pic_refinery),
    ("INDIA", "DELHI RAID FREES 164 FOREIGNERS", "Cyber slavery racket busted", pic_chain),
    ("KOREA", "KIM ORDERS NUCLEAR EXPANSION", "Pyongyang vows a bigger arsenal", pic_missile),
    ("HEALTH", "EBOLA CASES PASS 12,000 IN CONGO", "The outbreak keeps spreading", pic_virus),
]
BRIEFS = [
    "HONG KONG MARKS DEADLY FIRE ANNIVERSARY",
    "SHENZHOU-24 CARRIES FIRST PAKISTANI ASTRONAUT",
    "UK NET MIGRATION NEAR 30-YEAR LOW",
]


def wrap(s, f, maxw):
    lines, cur = [], ""
    for word in s.split():
        t = (cur + " " + word).strip()
        if text_w(t, f) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    return lines


def fit_headline(s, maxw, hi=26, lo=18):
    for size in range(hi, lo - 1, -1):
        f = font(F_BLACK, size)
        ls = wrap(s, f, maxw)
        if len(ls) <= 2 and all(text_w(l, f) <= maxw for l in ls):
            return size, f, ls
    raise SystemExit("headline does not fit: " + s)


def fit_line(s, path, maxw, hi, lo):
    for size in range(hi, lo - 1, -1):
        f = font(path, size)
        if text_w(s, f) <= maxw:
            return size, f
    raise SystemExit("line does not fit: " + s)


# --------------------------------------------------------------------- header
M = 24
rect(M, 14, W - M, 18, fill=INK)
f_small = font(F_BOLD, 15)
label = "THE WORLD IN ONE DAY"
tw = spaced_w(label, f_small, 7)
spaced((W - tw) / 2, 24, label, f_small, RED, 7)
rect(M, 46, W - M, 47.5, fill=INK)
date = "FRIDAY 27 NOVEMBER 2026"
dsize, fdate = fit_line(date, F_BLACK, W - 2 * M, 80, 20)
dw = text_w(date, fdate)
text((W - dw) / 2, 50 + (46 - dsize) * 0.15 - 2, date, fdate, INK)
HEAD_END = 119
rect(M, HEAD_END, W - M, HEAD_END + 4, fill=INK)
rect(M, HEAD_END + 7, W - M, HEAD_END + 8.5, fill=INK)

# ----------------------------------------------------------------------- grid
GRID_TOP = HEAD_END + 16
FOOT_TOP = 936
GAP = 12
PW = (W - 2 * M - GAP) // 2
PH = (FOOT_TOP - 10 - GRID_TOP - 2 * GAP) // 3
PIC = 150

for i, (tag, head, sub, pic) in enumerate(STORIES):
    col, row = i % 2, i // 2
    px = M + col * (PW + GAP)
    py = GRID_TOP + row * (PH + GAP)
    rect(px, py, px + PW, py + PH, outline=INK, width=2)
    ft = font(F_BOLD, 14)
    tww = spaced_w(tag, ft, 2)
    rect(px, py, px + tww + 24, py + 26, fill=RED)
    spaced(px + 12, py + 3, tag, ft, WHITE, 2)
    bs = 156
    bx, by = px + 12, py + 26 + (PH - 26 - bs) / 2
    rect(bx, by, bx + bs, by + bs, fill=TINT)
    pic(bx + (bs - PIC) / 2, by + (bs - PIC) / 2)
    tx = bx + bs + 14
    tmax = px + PW - 12 - tx
    hs, hf, hl = fit_headline(head, tmax)
    lh = hs * 1.28
    ss, sf = fit_line(sub, F_REG, tmax, 17, 13)
    block_h = lh * len(hl) + 8 + ss * 1.3
    ty = by + (bs - block_h) / 2
    for k, l in enumerate(hl):
        text(tx, ty + k * lh, l, hf, INK)
    ry = ty + lh * len(hl) + 3
    rect(tx, ry, tx + 36, ry + 3, fill=RED)
    text(tx, ry + 7, sub, sf, (60, 57, 50))

# --------------------------------------------------------------------- footer
rect(0, FOOT_TOP, W, H, fill=INK)
rect(0, FOOT_TOP, W, FOOT_TOP + 4, fill=RED)
fb = font(F_BOLD, 16)
y = FOOT_TOP + 11
for b in BRIEFS:
    assert text_w(b, fb) <= W - 2 * M - 30, b
    cy = y + 11
    ell(M + 2, cy - 5, M + 12, cy + 5, fill=RED)
    text(M + 26, y, b, fb, WHITE)
    y += 25

out = img.resize((W, H), Image.LANCZOS)
dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
out.save(dest, format="PNG", optimize=True)
print("wrote", dest)
