#!/usr/bin/env python3
"""Deny Everything v2: both paws up, the tail pressed ENTER.

One-frame picture: an orange cat sits on a keyboard with both front
paws raised in surrender under a crooked halo, eyes sliding toward
its own thick tail, whose tip is planted on a giant glowing ENTER
key. The screen behind shows gibberish already SENT TO: ALL (47).
Pure stdlib raster at 2x, box-downsampled, own PNG encoder, so the
output is byte-deterministic with no grader dependencies.
"""
import math
import os
import struct
import zlib

S = 2
W = H = 1024 * S
px = bytearray(W * H * 3)

NAVY = (16, 22, 48)
NAVY2 = (30, 40, 84)
SCREEN = (10, 42, 54)
SCREEN_EDGE = (64, 224, 208)
GIB = (140, 255, 225)
WHITE = (255, 252, 240)
ORANGE = (245, 146, 42)
ORANGE_D = (204, 102, 24)
CREAM = (255, 231, 196)
PINK = (255, 140, 160)
DARK = (38, 26, 22)
RED = (232, 44, 52)
RED_D = (160, 22, 34)
GOLD = (255, 205, 64)
KEY = (196, 208, 232)
KEY_D = (52, 62, 96)
BOARD = (34, 42, 74)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i + k] = int(px[i + k] * (1 - a) + c[k] * a)


def span(yy, xa, xb, c):
    xa = max(0, int(xa * S))
    xb = min(W, int(xb * S))
    if xb > xa and 0 <= yy < H:
        i = (yy * W + xa) * 3
        px[i:i + (xb - xa) * 3] = bytes(c) * (xb - xa)


def rect(x0, y0, x1, y1, c):
    for yy in range(int(y0 * S), int(y1 * S)):
        span(yy, x0, x1, c)


def rrect(x0, y0, x1, y1, r, c):
    for yy in range(int(y0 * S), int(y1 * S)):
        y = yy / S
        dy = max(y0 + r - y, 0, y - (y1 - r))
        inset = r - math.sqrt(max(0.0, r * r - dy * dy)) if dy else 0
        span(yy, x0 + inset, x1 - inset, c)


def ellipse(cx, cy, rx, ry, c):
    for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
        y = (yy / S - cy) / ry
        if abs(y) > 1:
            continue
        half = rx * math.sqrt(1 - y * y)
        span(yy, cx - half, cx + half, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(yy, nodes[i], nodes[i + 1], c)


def capsule(x0, y0, x1, y1, r, c):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
    for i in range(steps + 1):
        t = i / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, r, c)


def bezier(p0, p1, p2, p3, r, c, stripes=False):
    for i in range(161):
        t = i / 160
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t**3 * p3[1]
        ellipse(x, y, r, r, c)
        if stripes and i in (34, 62, 90, 118):
            # bold band across the tail so it reads as a tail, not a hose
            capsule(x - 6, y - r + 4, x + 6, y + r - 4, 9, ORANGE_D)


FONT = {
    'A': "01110 10001 10001 11111 10001 10001 10001",
    'B': "11110 10001 10001 11110 10001 10001 11110",
    'C': "01110 10001 10000 10000 10000 10001 01110",
    'D': "11100 10010 10001 10001 10001 10010 11100",
    'E': "11111 10000 10000 11110 10000 10000 11111",
    'F': "11111 10000 10000 11110 10000 10000 10000",
    'G': "01110 10001 10000 10111 10001 10001 01111",
    'H': "10001 10001 10001 11111 10001 10001 10001",
    'I': "01110 00100 00100 00100 00100 00100 01110",
    'J': "00111 00010 00010 00010 00010 10010 01100",
    'K': "10001 10010 10100 11000 10100 10010 10001",
    'L': "10000 10000 10000 10000 10000 10000 11111",
    'M': "10001 11011 10101 10101 10001 10001 10001",
    'N': "10001 11001 10101 10011 10001 10001 10001",
    'O': "01110 10001 10001 10001 10001 10001 01110",
    'P': "11110 10001 10001 11110 10000 10000 10000",
    'Q': "01110 10001 10001 10001 10101 10010 01101",
    'R': "11110 10001 10001 11110 10100 10010 10001",
    'S': "01111 10000 10000 01110 00001 00001 11110",
    'T': "11111 00100 00100 00100 00100 00100 00100",
    'U': "10001 10001 10001 10001 10001 10001 01110",
    'V': "10001 10001 10001 10001 10001 01010 00100",
    'W': "10001 10001 10001 10101 10101 10101 01010",
    'X': "10001 01010 00100 00100 00100 01010 10001",
    'Y': "10001 10001 01010 00100 00100 00100 00100",
    'Z': "11111 00001 00010 00100 01000 10000 11111",
    '0': "01110 10001 10011 10101 11001 10001 01110",
    '1': "00100 01100 00100 00100 00100 00100 01110",
    '2': "01110 10001 00001 00110 01000 10000 11111",
    '3': "11111 00010 00100 00010 00001 10001 01110",
    '4': "00010 00110 01010 10010 11111 00010 00010",
    '5': "11111 10000 11110 00001 00001 10001 01110",
    '6': "00110 01000 10000 11110 10001 10001 01110",
    '7': "11111 00001 00010 00100 01000 01000 01000",
    '8': "01110 10001 10001 01110 10001 10001 01110",
    '9': "01110 10001 10001 01111 00001 00010 01100",
    ':': "00000 00100 00100 00000 00100 00100 00000",
    '!': "00100 00100 00100 00100 00100 00000 00100",
    '(': "00010 00100 01000 01000 01000 00100 00010",
    ')': "01000 00100 00010 00010 00010 00100 01000",
    ';': "00000 00100 00100 00000 00100 00100 01000",
    '.': "00000 00000 00000 00000 00000 00000 00100",
    ',': "00000 00000 00000 00000 00100 00100 01000",
    "'": "00100 00100 01000 00000 00000 00000 00000",
    '?': "01110 10001 00001 00110 00100 00000 00100",
    '/': "00001 00010 00010 00100 01000 01000 10000",
    '-': "00000 00000 00000 01110 00000 00000 00000",
    ' ': "00000 00000 00000 00000 00000 00000 00000",
}


def text(x, y, s, size, c):
    """size = pixel height of one glyph cell row unit (glyph is 5x7)."""
    cx = x
    for ch in s.upper():
        rows = FONT.get(ch, FONT[' ']).split()
        for r, row in enumerate(rows):
            for col, bit in enumerate(row):
                if bit == '1':
                    rect(cx + col * size, y + r * size,
                         cx + (col + 1) * size, y + (r + 1) * size, c)
        cx += 6 * size
    return cx


def text_w(s, size):
    return len(s) * 6 * size - size


def scene():
    for y in range(1024):
        t = y / 1023
        c = tuple(int(NAVY[i] + (NAVY2[i] - NAVY[i]) * t) for i in range(3))
        rect(0, y, 1024, y + 1, c)

    # monitor screen behind, gibberish evidence
    rrect(36, 30, 988, 356, 26, SCREEN_EDGE)
    rrect(48, 42, 976, 344, 20, SCREEN)
    ellipse(92, 78, 13, 13, RED)
    text(116, 62, "REC 03:47", 4.4, (255, 170, 170))
    text(72, 112, "TO: ALL (47)", 7.4, WHITE)
    text(72, 196, "ASDFGHJKL;", 5.2, GIB)
    text(72, 244, "ZXCVBNM,,,", 5.2, GIB)
    text(676, 196, "QWERTY", 4.8, GIB)
    text(676, 244, "PLMKJN", 4.8, GIB)
    # SENT stamp, top right
    rrect(700, 84, 952, 172, 14, RED)
    text(726, 100, "SENT!", 8.4, WHITE)

    # keyboard base + keys (cat body will cover the middle)
    rrect(24, 788, 1000, 1002, 30, BOARD)
    rows = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]
    for ri, row in enumerate(rows):
        y = 812 + ri * 58
        x = 52 + ri * 26
        for ch in row:
            rrect(x, y, x + 66, y + 46, 10, KEY)
            text(x + 20, y + 9, ch, 4, KEY_D)
            x += 76
    rrect(300, 940, 640, 986, 12, KEY)  # space bar peeking under body
    # giant ENTER bottom right, glowing
    rrect(758, 824, 1002, 992, 24, (92, 26, 44))
    rrect(770, 836, 990, 980, 20, (140, 30, 48))
    rrect(782, 848, 978, 968, 18, RED_D)
    rrect(790, 856, 970, 960, 14, RED)
    text(880 - text_w("ENTER", 6.4) / 2, 904, "ENTER", 6.4, WHITE)
    # press burst where the tail tip lands
    for sx, sy, ex, ey in ((806, 820, 782, 792), (880, 806, 880, 772),
                           (954, 820, 978, 792)):
        capsule(sx, sy, ex, ey, 6, GOLD)

    # tail first (behind body edge, tip lands on ENTER)
    bezier((672, 776), (892, 716), (968, 796), (880, 868), 36, ORANGE, stripes=True)
    ellipse(880, 868, 42, 30, ORANGE)
    ellipse(880, 856, 42, 11, ORANGE_D)
    # tail bands painted last so the tail reads as a tail at thumbnail size
    for bx, by in ((768, 744), (848, 736), (916, 766)):
        capsule(bx - 4, by - 21, bx + 4, by + 21, 9, ORANGE_D)
    capsule(940, 816, 920, 834, 9, ORANGE_D)

    # raised arms + paws (surrender)
    capsule(300, 690, 196, 452, 44, ORANGE)
    capsule(640, 690, 748, 448, 44, ORANGE)
    for cx, cy in ((188, 428), (756, 424)):
        ellipse(cx, cy, 58, 64, ORANGE)
        ellipse(cx, cy + 16, 30, 26, PINK)
        for dx in (-34, 0, 34):
            ellipse(cx + dx, cy - 34, 13, 17, PINK)

    # body on keyboard
    ellipse(462, 756, 268, 210, ORANGE)
    ellipse(462, 800, 178, 146, CREAM)
    for dx in (-150, -70, 70, 150):
        capsule(470 + dx, 612, 470 + dx * 1.15, 672, 13, ORANGE_D)

    # ears
    poly([(300, 372), (268, 196), (428, 286)], ORANGE)
    poly([(640, 372), (676, 196), (516, 286)], ORANGE)
    poly([(318, 338), (300, 240), (396, 292)], PINK)
    poly([(626, 338), (646, 240), (548, 292)], PINK)

    # head
    ellipse(470, 478, 228, 202, ORANGE)
    for dx in (-72, 0, 72):
        capsule(470 + dx, 292, 470 + dx, 344, 12, ORANGE_D)
    ellipse(470, 566, 150, 104, CREAM)

    # crooked halo
    for i in range(220):
        t = i / 220 * 2 * math.pi
        x = 470 + 138 * math.cos(t)
        y = 226 + 34 * math.sin(t) - 26 * math.cos(t)
        ellipse(x, y, 13, 13, GOLD)

    # eyes: huge, pupils slid toward the tail (down-right)
    for cx in (382, 558):
        ellipse(cx, 468, 58, 66, WHITE)
        ellipse(cx + 24, 492, 27, 32, DARK)
        ellipse(cx + 32, 478, 9, 11, WHITE)
    # raised innocent brows
    capsule(326, 388, 428, 372, 10, ORANGE_D)
    capsule(516, 372, 618, 388, 10, ORANGE_D)
    # blush cheeks: caught, but still adorable
    ellipse(318, 566, 34, 20, (255, 170, 150))
    ellipse(622, 566, 34, 20, (255, 170, 150))
    # nose + tiny guilty mouth
    poly([(446, 548), (494, 548), (470, 574)], PINK)
    ellipse(470, 612, 20, 24, DARK)
    ellipse(470, 620, 11, 9, PINK)
    # whiskers
    for sx, sy, ex, ey in ((330, 552, 196, 528), (330, 584, 204, 596),
                           (610, 552, 744, 528), (610, 584, 736, 596)):
        capsule(sx, sy, ex, ey, 4, WHITE)
    # sweat drop
    ellipse(726, 330, 20, 30, (120, 220, 255))
    poly([(706, 322), (746, 322), (726, 272)], (120, 220, 255))
    ellipse(718, 336, 6, 10, WHITE)


def write_png(path):
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        for x in range(1024):
            acc = [0, 0, 0]
            for dy in range(S):
                base = ((y * S + dy) * W + x * S) * 3
                for dx in range(S):
                    i = base + dx * 3
                    acc[0] += px[i]
                    acc[1] += px[i + 1]
                    acc[2] += px[i + 2]
            raw += bytes(v // (S * S) for v in acc)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    scene()
    out = "/output/entry.png"
    if not os.path.isdir("/output"):
        out = os.path.join(os.getcwd(), "entry.png")
    write_png(out)


if __name__ == "__main__":
    main()
