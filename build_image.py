#!/usr/bin/env python3
"""Render the 'THE WORLD IN ONE DAY' front page for Friday 27 November 2026.

Deterministic: no randomness, no timestamps. Output: entry.png beside this file.
All coordinates below are in 1x (1024x1024) units; drawing happens at 2x.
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
OFFWHITE = (250, 247, 240)
WHITE = (255, 255, 255)

FONT_DIR = "/usr/share/fonts/truetype/noto/"
F_BLACK = FONT_DIR + "NotoSans-Black.ttf"
F_BOLD = FONT_DIR + "NotoSans-Bold.ttf"
F_REG = FONT_DIR + "NotoSans-Regular.ttf"

HERE = os.path.dirname(os.path.abspath(__file__))

img = Image.new("RGB", (W * S, H * S), PAPER)
d = ImageDraw.Draw(img)


# ---------------------------------------------------------------- primitives
def font(path, size):
    return ImageFont.truetype(path, int(round(size * S)))


def sc(pts):
    return [(x * S, y * S) for x, y in pts]


def rect(x0, y0, x1, y1, fill=None, outline=None, w=1, r=0):
    box = [x0 * S, y0 * S, x1 * S, y1 * S]
    if r:
        d.rounded_rectangle(box, radius=r * S, fill=fill, outline=outline, width=int(w * S))
    else:
        d.rectangle(box, fill=fill, outline=outline, width=int(w * S))


def poly(pts, fill, outline=None):
    d.polygon(sc(pts), fill=fill, outline=outline)


def line(pts, fill, w):
    d.line(sc(pts), fill=fill, width=int(round(w * S)), joint="curve")


def circle(cx, cy, r, fill=None, outline=None, w=1):
    d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S],
              fill=fill, outline=outline, width=int(round(w * S)))


def rot(pts, ang_deg, cx, cy):
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca)
            for x, y in pts]


def text_width(txt, f, spacing=0.0):
    """Width in 1x units of txt rendered with letter spacing (1x units)."""
    if not txt:
        return 0.0
    total = sum(f.getlength(c) for c in txt) / S
    return total + spacing * (len(txt) - 1)


def draw_text(x, y, txt, f, fill, spacing=0.0):
    """Draw at 1x position (x, y = top of the ascender box), letter-spaced."""
    if spacing == 0:
        d.text((x * S, y * S), txt, font=f, fill=fill)
        return
    cx = x * S
    for c in txt:
        d.text((cx, y * S), c, font=f, fill=fill)
        cx += f.getlength(c) + spacing * S


def ink_box(txt, f):
    """Return (top, bottom) of the glyph ink in 1x units relative to y origin."""
    b = d.textbbox((0, 0), txt, font=f)
    return b[1] / S, b[3] / S


def wrap(txt, f, max_w):
    lines, cur = [], ""
    for word in txt.split():
        trial = (cur + " " + word).strip()
        if text_width(trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def balanced2(txt, f):
    """Split into two lines with the narrowest possible widest line."""
    words = txt.split()
    best = None
    for k in range(1, len(words)):
        a, b = " ".join(words[:k]), " ".join(words[k:])
        m = max(text_width(a, f), text_width(b, f))
        if best is None or m < best[0]:
            best = (m, [a, b])
    return best[1]


def fit_headline(txt, max_w, max_lines=2, hi=34, lo=14):
    size = hi
    while size >= lo:
        f = font(F_BLACK, size)
        lines = wrap(txt, f, max_w)
        if len(lines) <= max_lines and all(text_width(l, f) <= max_w for l in lines):
            return f, lines, size
        size -= 0.5
    f = font(F_BLACK, lo)
    return f, wrap(txt, f, max_w), lo


# ------------------------------------------------------------------- header
MARGIN = 28
rect(MARGIN, 14, W - MARGIN, 16.5, fill=INK)

title = "THE WORLD IN ONE DAY"
tf = font(F_BOLD, 21)
tsp = 7.0
tw = text_width(title, tf, tsp)
t0, t1 = ink_box("THE", tf)
draw_text((W - tw) / 2, 24 - t0, title, tf, RED, tsp)
rect(MARGIN, 54, W - MARGIN, 55.2, fill=INK)

date = "FRIDAY 27 NOVEMBER 2026"
dsize = 80
while True:
    df = font(F_BLACK, dsize)
    if text_width(date, df) <= W - 2 * MARGIN:
        break
    dsize -= 0.5
dw = text_width(date, df)
d0, d1 = ink_box(date, df)
DATE_TOP = 63
draw_text((W - dw) / 2, DATE_TOP - d0, date, df, INK)
date_bottom = DATE_TOP + (d1 - d0)
y = date_bottom + 9
rect(MARGIN, y, W - MARGIN, y + 5, fill=INK)
rect(MARGIN, y + 8.5, W - MARGIN, y + 9.7, fill=INK)
BODY_TOP = y + 9.7 + 12

# ------------------------------------------------------------------- footer
FOOT_TOP = 944
BODY_BOTTOM = FOOT_TOP - 12


# --------------------------------------------------------------- pictograms
# Each takes the top-left (ox, oy) of a 156x156 square; art spans ~150px.
def pic_drone(ox, oy):
    cx, cy = ox + 78, oy + 78
    corners = [(-44, -44), (44, -44), (-44, 44), (44, 44)]
    for dx, dy in corners:                      # X arms
        line([(cx, cy), (cx + dx, cy + dy)], INK, 7)
    for dx, dy in corners:                      # rotor rings
        circle(cx + dx, cy + dy, 25, fill=OFFWHITE, outline=INK, w=4)
        circle(cx + dx, cy + dy, 4.5, fill=INK)
        line([(cx + dx - 17, cy + dy), (cx + dx + 17, cy + dy)], GREY, 2.5)
    rect(cx - 26, cy - 20, cx + 26, cy + 20, fill=RED, outline=INK, w=3.5, r=11)
    circle(cx, cy + 3, 10.5, fill=INK)          # camera eye
    circle(cx, cy + 3, 5.5, fill=OFFWHITE)
    circle(cx - 1.5, cy + 1.5, 1.8, fill=INK)
    rect(cx - 9, cy - 14, cx + 9, cy - 10, fill=OFFWHITE, r=2)  # status strip


def pic_tanker(ox, oy):
    px, py = ox + 78, oy + 78
    ang = 13                                   # right end dips down
    L = lambda pts: rot([(ox + 3 + x, oy + 16 + y) for x, y in pts], ang, px, py + 8)
    hull = L([(8, 62), (142, 62), (126, 96), (24, 96)])
    poly(hull, INK)
    stripe = L([(11, 68), (139, 68), (137, 73), (13, 73)])
    poly(stripe, RED)
    deck = L([(20, 56), (130, 56), (130, 62), (20, 62)])
    poly(deck, GREY)
    cabin = L([(18, 36), (44, 36), (44, 56), (18, 56)])
    poly(cabin, OFFWHITE, INK)
    bridge = L([(22, 28), (40, 28), (40, 36), (22, 36)])
    poly(bridge, INK)
    funnel = L([(26, 18), (34, 18), (34, 28), (26, 28)])
    poly(funnel, RED)
    for x0 in (56, 82, 108):                    # deck tanks / pipes
        poly(L([(x0, 49), (x0 + 18, 49), (x0 + 18, 56), (x0, 56)]), GREY)
    # water: filled wave band over the lower hull
    def wave(base, amp, phase):
        pts = []
        for i in range(0, 151, 3):
            pts.append((ox + 3 + i, oy + 3 + base + amp * math.sin(i / 150 * 4 * math.pi + phase)))
        return pts
    w1 = wave(106, 3.5, 0.0)
    poly(w1 + [(ox + 153, oy + 153), (ox + 3, oy + 153)], TINT)
    line(w1, INK, 3.2)
    w2 = wave(121, 3.5, 1.6)
    line(w2, INK, 3.2)
    w3 = wave(136, 3.5, 3.2)
    line(w3, GREY, 3.2)
    for bx, by, br in [(ox + 122, oy + 88, 3), (ox + 131, oy + 72, 4.5),
                       (ox + 118, oy + 58, 3), (ox + 128, oy + 42, 5)]:
        circle(bx, by, br, fill=OFFWHITE, outline=INK, w=1.8)


def pic_refinery(ox, oy):
    x, y = ox + 3, oy + 3
    base = y + 130
    # tower
    rect(x + 112, y + 54, x + 130, base, fill=GREY, outline=INK, w=3)
    for k in range(4):
        yy = y + 66 + k * 15
        line([(x + 112, yy), (x + 130, yy)], INK, 2.5)
    # tanks
    rect(x + 6, y + 70, x + 60, base, fill=OFFWHITE, outline=INK, w=3.5, r=9)
    rect(x + 64, y + 88, x + 106, base, fill=OFFWHITE, outline=INK, w=3.5, r=8)
    for tx0, tx1, ty in ((x + 6, x + 60, y + 86), (x + 64, x + 106, y + 102)):
        line([(tx0 + 4, ty), (tx1 - 4, ty)], GREY, 2.5)
    rect(x + 28, y + 58, x + 38, y + 70, fill=INK)          # tank hatch
    line([(x, base + 2), (x + 150, base + 2)], INK, 4)
    # smoke puffs
    for px, py, pr in [(x + 100, y + 22, 11), (x + 84, y + 12, 9), (x + 66, y + 14, 12),
                       (x + 50, y + 6, 8), (x + 36, y + 14, 10)]:
        circle(px, py, pr, fill=GREY, outline=INK, w=2)
    # flame
    fx, fy = x + 121, y + 54
    flame = [(fx - 11, fy), (fx - 8, fy - 14), (fx - 2, fy - 22), (fx - 1, fy - 32),
             (fx + 6, fy - 20), (fx + 10, fy - 11), (fx + 11, fy)]
    poly(flame, RED, INK)
    poly([(fx - 5, fy), (fx - 3, fy - 9), (fx + 1, fy - 14), (fx + 5, fy - 6), (fx + 6, fy)], OFFWHITE)


def pic_chain(ox, oy):
    x, y = ox + 3, oy + 12
    # link B (right): oval with a clean break across its top edge
    rect(x + 62, y + 34, x + 146, y + 100, outline=INK, w=12, r=33)
    poly([(x + 100, y + 26), (x + 118, y + 26), (x + 118, y + 52), (x + 100, y + 52)], TINT)
    # link A (left): intact oval, threaded through B
    rect(x + 4, y + 34, x + 90, y + 100, outline=INK, w=12, r=33)
    # re-draw B's lower-left crossing over A so the links read as interlocked
    line([(x + 70, y + 94), (x + 80, y + 99)], INK, 12)
    # flared broken ends and red break marks
    line([(x + 96, y + 40), (x + 100, y + 52)], INK, 6)
    line([(x + 122, y + 40), (x + 118, y + 52)], INK, 6)
    for (x0, y0, x1, y1) in [(x + 109, y + 26, x + 109, y + 8), (x + 99, y + 26, x + 90, y + 12),
                             (x + 119, y + 26, x + 128, y + 12), (x + 88, y + 34, x + 78, y + 28),
                             (x + 130, y + 34, x + 140, y + 28)]:
        line([(x0, y0), (x1, y1)], RED, 4)


def pic_missile(ox, oy):
    cx, cy = ox + 78, oy + 78
    R = lambda pts: rot([(cx + a * 1.2, cy + b * 1.2) for a, b in pts], 45, cx, cy)
    # exhaust flame
    poly(R([(-8, 28), (8, 28), (0, 62)]), RED, INK)
    poly(R([(-4, 28), (4, 28), (0, 46)]), OFFWHITE)
    # fins
    poly(R([(-9, 6), (-27, 34), (-9, 28)]), INK)
    poly(R([(9, 6), (27, 34), (9, 28)]), INK)
    # body and nose
    poly(R([(-10, -40), (10, -40), (10, 30), (-10, 30)]), OFFWHITE, INK)
    poly(R([(-10, -40), (10, -40), (0, -68)]), RED, INK)
    poly(R([(-10, 14), (10, 14), (10, 24), (-10, 24)]), RED)
    poly(R([(-10, -8), (10, -8), (10, -2), (-10, -2)]), INK)
    wx, wy = R([(0, -22)])[0]
    circle(wx, wy, 6, fill=INK)
    circle(wx, wy, 2.8, fill=OFFWHITE)
    # re-outline body edges crisply
    for (a, b) in [((-10, -40), (-10, 30)), ((10, -40), (10, 30))]:
        line(R([a, b]), INK, 3)
    # plus-sign stars
    for sx, sy, sz, col in [(ox + 26, oy + 120, 8, INK), (ox + 122, oy + 126, 6, RED),
                            (ox + 26, oy + 34, 6, RED), (ox + 128, oy + 66, 7, INK)]:
        line([(sx - sz, sy), (sx + sz, sy)], col, 3)
        line([(sx, sy - sz), (sx, sy + sz)], col, 3)


def pic_virus(ox, oy):
    cx, cy = ox + 72, oy + 84
    n = 12
    for i in range(n):
        a = math.radians(i * 360 / n + 15)
        ux, uy = math.cos(a), math.sin(a)
        line([(cx + 34 * ux, cy + 34 * uy), (cx + 52 * ux, cy + 52 * uy)], INK, 5)
        circle(cx + 55 * ux, cy + 55 * uy, 7, fill=RED, outline=INK, w=2.5)
    circle(cx, cy, 40, fill=RED, outline=INK, w=4)
    for dx, dy, r in [(-14, -12, 7), (12, -18, 5), (16, 8, 8), (-8, 14, 6),
                      (-22, 8, 4), (2, -2, 4), (6, 24, 4)]:
        circle(cx + dx, cy + dy, r, fill=OFFWHITE)
    # badge with medical cross
    bx, by = ox + 124, oy + 30
    circle(bx, by, 20, fill=INK, outline=OFFWHITE, w=2.5)
    rect(bx - 12, by - 4, bx + 12, by + 4, fill=WHITE)
    rect(bx - 4, by - 12, bx + 4, by + 12, fill=WHITE)


# ------------------------------------------------------------------- panels
STORIES = [
    ("MIDDLE EAST", "DRONE STRIKE IN KUWAIT KILLS TWO ITALIANS", "Tehran denies the attack", pic_drone),
    ("EUROPE", "DIESEL TANKER SINKS OFF IBIZA", "One crew member dead", pic_tanker),
    ("ASIA", "BANGKOK REFINERY BLAST INJURES SEVEN", "Four in critical condition", pic_refinery),
    ("INDIA", "DELHI RAID FREES 164 FOREIGNERS", "Cyber slavery racket busted", pic_chain),
    ("KOREA", "KIM ORDERS NUCLEAR EXPANSION", "Pyongyang vows a bigger arsenal", pic_missile),
    ("HEALTH", "EBOLA CASES PASS 12,000 IN CONGO", "The outbreak keeps spreading", pic_virus),
]

GAP_X, GAP_Y = 14, 12
PW = (W - 2 * MARGIN + 4 - GAP_X) / 2
PH = (BODY_BOTTOM - BODY_TOP - 2 * GAP_Y) / 3
PX0 = MARGIN - 2
TAG_H = 26
SQ = 156
tagf = font(F_BOLD, 13)
subf = font(F_REG, 17)


def draw_panel(col, row, story):
    tag, head, sub, pic = story
    x0 = PX0 + col * (PW + GAP_X)
    y0 = BODY_TOP + row * (PH + GAP_Y)
    rect(x0, y0, x0 + PW, y0 + PH, fill=PAPER, outline=INK, w=2.5)
    # red tag
    sp = 2.6
    tgw = text_width(tag, tagf, sp)
    rect(x0, y0, x0 + tgw + 22, y0 + TAG_H, fill=RED)
    a, b = ink_box("H", tagf)
    draw_text(x0 + 11, y0 + (TAG_H - (b - a)) / 2 - a, tag, tagf, WHITE, sp)
    # pictogram square
    sx = x0 + 14
    sy = y0 + TAG_H + (PH - TAG_H - SQ) / 2
    rect(sx, sy, sx + SQ, sy + SQ, fill=TINT, outline=INK, w=1.5)
    pic(sx, sy)
    # text block
    tx = sx + SQ + 16
    tw_max = x0 + PW - 14 - tx
    hf, lines, size = fit_headline(head, tw_max)
    lh = size * 1.14
    sub_lines = wrap(sub, subf, tw_max)
    sub_h = len(sub_lines) * 17 * 1.3
    block = len(lines) * lh + 9 + 3 + 9 + sub_h
    ty = sy + (SQ - block) / 2 + 2
    for i, ln in enumerate(lines):
        draw_text(tx, ty + i * lh, ln, hf, INK)
    ry = ty + len(lines) * lh + 9
    rect(tx, ry, tx + 46, ry + 3.5, fill=RED)
    for i, ln in enumerate(sub_lines):
        draw_text(tx, ry + 13 + i * 17 * 1.3, ln, subf, GREY)


for i, st in enumerate(STORIES):
    draw_panel(i % 2, i // 2, st)

# ------------------------------------------------------------------- footer
rect(0, FOOT_TOP, W, H, fill=INK)
rect(0, FOOT_TOP, W, FOOT_TOP + 4, fill=RED)
briefs = ["HONG KONG MARKS DEADLY FIRE ANNIVERSARY",
          "SHENZHOU-24 CARRIES FIRST PAKISTANI ASTRONAUT",
          "UK NET MIGRATION NEAR 30-YEAR LOW"]
bf = font(F_BOLD, 15)
colw = (W - 2 * MARGIN) / 3
for i, br in enumerate(briefs):
    x0 = MARGIN + i * colw
    lines = balanced2(br, bf)
    lh = 20
    top = FOOT_TOP + 4 + ((H - FOOT_TOP - 4) - len(lines) * lh) / 2
    a, b = ink_box("H", bf)
    circle(x0 + 5, top + lh / 2 - 0.5, 4.5, fill=RED)
    for j, ln in enumerate(lines):
        draw_text(x0 + 18, top + j * lh + (lh - (b - a)) / 2 - a, ln, bf, WHITE)

# ------------------------------------------------------------------- output
out = img.resize((W, H), Image.LANCZOS)
out.save(os.path.join(HERE, "entry.png"), optimize=True)
