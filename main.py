#!/usr/bin/env python3
"""Dec 7, 2026 world news in one image. Python 3.13, standard library only.

Draws an illustrated newspaper front page (1024x1024) with a bitmap font
defined in code and a hand-written PNG encoder. Fully deterministic:
no time, no randomness, no network. Writes exactly one file:
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 231)
INK = (26, 26, 26)
PANEL = (255, 253, 247)
BORDER = (178, 168, 148)
RED = (139, 30, 35)
NAVY = (30, 45, 70)
SPACE = (16, 24, 48)
GOLD = (198, 160, 60)
TEAL = (40, 110, 110)
OCEAN = (214, 230, 238)
LAND = (196, 190, 150)
MUTED = (110, 100, 84)
WHITE = (255, 255, 255)

# ---------------------------------------------------------------- bitmap font
# 5x7 glyphs, '#' = on. Uppercase + digits + punctuation only.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
}

# ---------------------------------------------------------------- canvas
buf = bytearray(W * H * 3)
for i in range(0, len(buf), 3):
    buf[i], buf[i + 1], buf[i + 2] = PAPER


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        o = (y * W + x) * 3
        buf[o], buf[o + 1], buf[o + 2] = c


def rect(x, y, w, h, c):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            px(xx, yy, c)


def hline(x, y, w, c):
    rect(x, y, w, 1, c)


def vline(x, y, h, c):
    rect(x, y, 1, h, c)


def outline(x, y, w, h, c, t=1):
    rect(x, y, w, t, c)
    rect(x, y + h - t, w, t, c)
    rect(x, y, t, h, c)
    rect(x + w - t, y, t, h, c)


def line(x0, y0, x1, y1, c):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def circle(cx, cy, r, c, fill=True):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d = (xx - cx) ** 2 + (yy - cy) ** 2
            if fill:
                if d <= r * r:
                    px(xx, yy, c)
            else:
                if abs(d - r * r) <= r:
                    px(xx, yy, c)


def ellipse(cx, cy, rx, ry, c):
    for yy in range(cy - ry, cy + ry + 1):
        for xx in range(cx - rx, cx + rx + 1):
            if ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1:
                px(xx, yy, c)


def poly(points, c):
    # scanline polygon fill
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                px(x, y, c)


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, c, align="left"):
    if align == "center":
        x -= text_w(s, scale) // 2
    elif align == "right":
        x -= text_w(s, scale)
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[' '])
        for r in range(7):
            for col in range(5):
                if g[r][col] == '1':
                    rect(cx + col * scale, y + r * scale, scale, scale, c)
        cx += 6 * scale
    return cx


def wrap(text, max_w, scale):
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if text_w(t, scale) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- story data
# 12 verified stories for Monday 7 December 2026 (dossier + Reuters morning
# wires 07/12: six tanker attacks off UAE, Brent $91.60; Bitcoin slide).
STORIES = [
    # num, headline, source, region tag
    (1, "NASA UNVEILS FIRST ROMAN SPACE TELESCOPE IMAGES", "NASA", "SPACE"),
    (2, "CENTRAL BANK SUPER-WEEK OPENS ACROSS SIX ECONOMIES", "REUTERS", "ECONOMY"),
    (3, "UN MYANMAR SESSION AND BIO-WEAPONS TALKS", "UN", "DIPLOMACY"),
    (4, "SIX TANKERS ATTACKED OFF UAE; BRENT NEAR $91.60", "REUTERS", "ENERGY"),
    (5, "BITCOIN NEAR $46,500 AFTER 20% WEEKLY SLIDE", "REUTERS", "MARKETS"),
    (6, "GUINEA-BISSAU VOTE TALLY; CLASHES NEAR UVIRA, DRC", "AFP", "AFRICA"),
    (7, "WHO AND UNICEF LAUNCH CHILD WASTING GUIDE", "WHO", "HEALTH"),
    (8, "TOKYO MINERALS FORUM OPENS; SINGAPORE SICC-13 BEGINS", "APF", "ASIA"),
    (9, "RBA OPENS DEC 7-8 MEETING AS PACIFIC PUSHES COP31 BID", "RBA", "OCEANIA"),
    (10, "COLOMBIA LIGHTS DIA DE LAS VELITAS LANTERNS", "COLOMBIA", "CULTURE"),
    (11, "SPACEX OPENS VANDENBERG WINDOW FOR ONEWEB-21", "SPACEX", "SPACE"),
    (12, "PEARL HARBOR 85TH REMEMBERED; SERIE A AND AFC IN PLAY", "WHITE HOUSE", "HISTORY"),
]

ALSO = [
    (8, "TOKYO MINERALS FORUM OPENS IN JAPAN; SINGAPORE SICC-13 BEGINS"),
    (9, "RBA OPENS DEC 7-8 MEETING AS PACIFIC PUSHES COP31 CLIMATE BID"),
    (10, "COLOMBIA LIGHTS DIA DE LAS VELITAS LANTERNS ACROSS THE NATION"),
    (11, "SPACEX OPENS VANDENBERG WINDOW FOR EUTELSAT ONEWEB-21 LAUNCH"),
    (12, "PEARL HARBOR 85TH REMEMBERED; SERIE A, LA LIGA AND AFC IN PLAY"),
]

# ---------------------------------------------------------------- icons
def icon_bank(x, y, s):
    # bank building with columns
    rect(x, y, s * 10, s, NAVY)
    for i in range(4):
        rect(x + 1 + i * (s * 10 - 2) // 3, y + s, s, s * 5, NAVY)
    rect(x, y + s * 6, s * 10, s, NAVY)
    rect(x, y + s * 7, s * 10 + s, s, NAVY)
    draw_text(x + s * 11, y + s * 2, "%", 2, RED)


def icon_un(x, y, s):
    circle(x + s * 5, y + s * 5, s * 5, TEAL)
    circle(x + s * 5, y + s * 5, s * 4, (120, 180, 180))
    ellipse(x + s * 5, y + s * 5, s * 4, s * 2, TEAL)
    hline(x + s, y + s * 5, s * 8, TEAL)
    vline(x + s * 5, y + s, s * 8, TEAL)


def icon_tanker(x, y, s):
    # ship hull + flames + waves
    poly([(x, y + s * 6), (x + s * 11, y + s * 6), (x + s * 9, y + s * 9),
          (x + s * 2, y + s * 9)], RED)
    rect(x + s * 3, y + s * 4, s * 2, s * 2, NAVY)
    rect(x + s * 6, y + s * 3, s * 2, s * 3, NAVY)
    poly([(x + s * 4, y + s * 3), (x + s * 5, y), (x + s * 6, y + s * 3)],
         (240, 150, 30))
    poly([(x + s * 7, y + s * 4), (x + s * 8, y + s), (x + s * 9, y + s * 4)],
         (240, 150, 30))
    for i in range(3):
        hline(x + i * s * 4, y + s * 11, s * 3, TEAL)


def icon_bitcoin(x, y, s):
    circle(x + s * 6, y + s * 6, s * 6, GOLD)
    circle(x + s * 6, y + s * 6, s * 5, (240, 200, 90))
    draw_text(x + s * 4, y + s * 3, "B", 2, (120, 80, 0))
    line(x + s * 11, y + s, x + s * 13, y + s * 4, RED)
    line(x + s * 13, y + s * 4, x + s * 15, y + s * 8, RED)
    poly([(x + s * 15, y + s * 8), (x + s * 14, y + s * 6),
          (x + s * 16, y + s * 6)], RED)


def icon_ballot(x, y, s):
    rect(x + s, y + s * 4, s * 10, s * 7, NAVY)
    rect(x, y + s * 3, s * 12, s, NAVY)
    rect(x + s * 5, y + s * 2, s * 2, s, NAVY)
    draw_text(x + s * 4, y + s * 6, "VOTE", 1, WHITE)
    line(x + s * 13, y + s, x + s * 15, y + s * 3, RED)
    line(x + s * 15, y + s * 3, x + s * 17, y - s, RED)


def icon_health(x, y, s):
    circle(x + s * 6, y + s * 6, s * 6, TEAL)
    rect(x + s * 5, y + s * 3, s * 2, s * 6, WHITE)
    rect(x + s * 3, y + s * 5, s * 6, s * 2, WHITE)
    circle(x + s * 15, y + s * 3, s * 2, RED)
    circle(x + s * 13, y + s * 6, s, RED)
    circle(x + s * 17, y + s * 6, s, RED)


# ---------------------------------------------------------------- layout
M = 24  # margin

# Masthead
draw_text(W // 2, 22, "THE WORLD IN ONE DAY", 6, INK, align="center")
rect(M, 74, W - 2 * M, 2, INK)
draw_text(W // 2, 80, "TWELVE STORIES FROM SIX CONTINENTS", 2, MUTED,
          align="center")

# Date banner
rect(M, 108, W - 2 * M, 40, RED)
draw_text(W // 2, 118, "MONDAY, 7 DECEMBER 2026", 3, WHITE, align="center")

# ---- hero panel: Roman telescope
HX, HY, HW, HH = M, 158, W - 2 * M, 196
rect(HX, HY, HW, HH, SPACE)
outline(HX, HY, HW, HH, INK, 2)
# stars
for sx, sy, sr in [(60, 180, 2), (120, 320, 2), (200, 190, 1), (300, 330, 2),
                   (90, 260, 1), (340, 200, 2), (260, 170, 1), (160, 300, 1),
                   (380, 320, 1), (40, 330, 1), (230, 250, 1), (330, 280, 1)]:
    circle(sx, sy, sr, WHITE)
# nebula blobs
ellipse(150, 280, 90, 34, (90, 60, 140))
ellipse(210, 250, 70, 26, (160, 80, 120))
ellipse(110, 300, 60, 22, (60, 110, 160))
circle(180, 265, 12, (240, 200, 120))
circle(140, 290, 8, (255, 220, 150))
# telescope: gold tube diagonal + hexagonal mirror
poly([(300, 330), (360, 210), (392, 228), (332, 348)], GOLD)
poly([(360, 210), (392, 228), (404, 200), (376, 184)], (240, 200, 90))
poly([(300, 330), (332, 348), (318, 372), (288, 352)], (120, 90, 20))
# sunshield panels
poly([(330, 300), (400, 250), (410, 262), (340, 312)], (200, 200, 210))
# hero text
TX = 440
draw_text(TX, HY + 18, "NASA UNVEILS FIRST", 3, WHITE)
draw_text(TX, HY + 48, "ROMAN SPACE", 3, WHITE)
draw_text(TX, HY + 78, "TELESCOPE IMAGES", 3, WHITE)
draw_text(TX, HY + 116, "FIRST WIDE-FIELD INFRARED VIEWS", 2, (200, 210, 230))
draw_text(TX, HY + 138, "SHOWN AT AGU26 IN SAN FRANCISCO", 2, (200, 210, 230))
rect(TX, HY + 164, 92, 20, GOLD)
draw_text(TX + 8, HY + 167, "SOURCE: NASA", 1, INK)

# ---- story grid: stories 2-7, 2 cols x 3 rows
GW, GH, GAP = (W - 2 * M - 12) // 2, 108, 12
GY = 366
ICONS = {2: icon_bank, 3: icon_un, 4: icon_tanker,
         5: icon_bitcoin, 6: icon_ballot, 7: icon_health}
for i, num in enumerate(range(2, 8)):
    row, col = divmod(i, 2)
    px0 = M + col * (GW + GAP)
    py0 = GY + row * (GH + GAP)
    rect(px0, py0, GW, GH, PANEL)
    outline(px0, py0, GW, GH, BORDER)
    # number badge
    rect(px0, py0, 30, 30, RED)
    draw_text(px0 + 15, py0 + 8, str(num), 2, WHITE, align="center")
    # icon
    ICONS[num](px0 + 44, py0 + 22, 6)
    # headline + source
    _, head, src, tag = STORIES[num - 1]
    lines = wrap(head, GW - 166, 2)
    ly = py0 + 14
    for ln in lines[:2]:
        draw_text(px0 + 158, ly, ln, 2, INK)
        ly += 25
    draw_text(px0 + 158, py0 + GH - 18, "SOURCE: " + src + "  -  " + tag, 1,
              MUTED)

# ---- world map strip with 12 numbered pins
MX, MY, MW, MH = M, 724, W - 2 * M, 140
rect(MX, MY, MW, MH, OCEAN)
outline(MX, MY, MW, MH, BORDER)
draw_text(MX + 10, MY + 6, "AROUND THE WORLD TODAY", 2, NAVY)


def ll(lon, lat):
    return (MX + 30 + int((lon + 180) / 360.0 * (MW - 60)),
            MY + 28 + int((75 - lat) / 130.0 * (MH - 40)))


CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-75, 62), (-60, 55), (-55, 47), (-65, 45), (-75, 35), (-80, 25),
     (-90, 20), (-97, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 49),
     (-140, 60), (-155, 58), (-165, 60)],
    [(-80, 10), (-75, 5), (-70, 0), (-60, -5), (-50, -5), (-40, -10),
     (-35, -15), (-40, -25), (-48, -28), (-55, -35), (-65, -45), (-70, -55),
     (-73, -40), (-73, -25), (-80, -15), (-81, -5), (-80, 5)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 20), (43, 12), (48, 11), (51, 10), (44, 0), (40, -10), (35, -20),
     (30, -30), (20, -35), (15, -30), (12, -18), (9, -5), (9, 4), (-8, 4),
     (-13, 8), (-17, 12)],
    [(-10, 36), (-9, 43), (-2, 44), (0, 46), (-2, 49), (2, 51), (5, 53),
     (8, 57), (10, 59), (18, 56), (21, 55), (24, 58), (28, 60), (30, 62),
     (30, 70), (25, 71), (18, 69), (12, 65), (5, 60), (5, 58), (-5, 50),
     (-10, 48), (-10, 43)],
    [(30, 70), (40, 68), (55, 68), (70, 72), (90, 75), (110, 76), (130, 72),
     (150, 70), (170, 66), (178, 65), (170, 60), (162, 55), (158, 50),
     (150, 45), (142, 40), (135, 35), (127, 33), (122, 30), (120, 25),
     (110, 20), (105, 10), (100, 8), (95, 15), (90, 22), (85, 20), (80, 15),
     (75, 8), (72, 20), (66, 25), (60, 25), (55, 27), (50, 29), (48, 30),
     (42, 35), (36, 36), (30, 40), (28, 45), (30, 50), (30, 60)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -22), (146, -19), (142, -15), (142, -11),
     (137, -12), (135, -15), (132, -12), (130, -13), (126, -14), (122, -17),
     (118, -20)],
]
for cont in CONTINENTS:
    poly([ll(lon, lat) for lon, lat in cont], LAND)

PINS = {1: (-122, 37), 2: (8, 50), 3: (-74, 40), 4: (56, 26),
        5: (104, 1), 6: (-16, 12), 7: (37, -1), 8: (139, 35),
        9: (151, -34), 10: (-74, 4), 11: (-112, 30), 12: (-157, 21)}
for n, (lon, lat) in PINS.items():
    x, y = ll(lon, lat)
    circle(x, y, 9, RED)
    circle(x, y, 9, WHITE, fill=False)
    draw_text(x, y - 6, str(n), 1, WHITE, align="center")

# ---- also today strip: stories 8-12
AY = 872
draw_text(M, AY, "ALSO TODAY", 2, RED)
rect(M, AY + 20, W - 2 * M, 2, INK)
ay = AY + 30
for n, line_txt in ALSO:
    draw_text(M, ay, str(n), 2, RED)
    draw_text(M + 34, ay, line_txt, 2, INK)
    ay += 19

# ---- footer
rect(M, 1000, W - 2 * M, 1, BORDER)
draw_text(W // 2, 1008,
          "SOURCES: REUTERS - AP - BBC - AFP - AL JAZEERA - NASA - UN - WHO",
          1, MUTED, align="center")


# ---------------------------------------------------------------- PNG encode
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


def encode_png():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(encode_png())


if __name__ == "__main__":
    main()
