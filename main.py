#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

One-frame picture entry: a giant orange cat caught on the keyboard,
one paw raised in an oath of innocence (crooked halo, lawyer tie),
the other paw still planted on glowing keycaps, while its striped
tail presses a giant red ENTER and the screen shows the gibberish
already SENT to ALL (47).

Stdlib only. Renders at 2x supersample, box-downsamples to
1024x1024, and writes a deterministic PNG with its own encoder.
"""
import math
import os
import struct
import sys
import zlib

W = H = 1024
SS = 2
SW, SH = W * SS, H * SS
buf = bytearray(SW * SH * 3)


def C(hexs):
    return bytes(int(hexs[i:i + 2], 16) for i in (0, 2, 4))


NAVY = C("141e33"); NAVY2 = C("0c1424"); SLATE = C("232a3a")
SCREEN = C("eaf6ff"); INK = C("16233f"); GRAY = C("7d8aa5")
ORANGE = C("f59a3c"); ORANGD = C("d97a24"); BROWN = C("7a3b12")
CREAM = C("fff1dc"); PINK = C("f49ac1"); PINKD = C("e56ba0")
RED = C("e23b3b"); REDD = C("b71f2e"); GOLD = C("ffd84d")
WHITE = C("ffffff"); BLACK = C("1a1a22"); BLUE = C("6fc7ff")
KEY = C("d7dee9"); KEYG = C("ffe066"); TEAL = C("2ec4b6")


def span(x0, x1, y, col):
    if y < 0 or y >= SH:
        return
    x0 = max(0, int(x0)); x1 = min(SW - 1, int(x1))
    if x1 < x0:
        return
    i = (y * SW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = col * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, col):
    for y in range(int(y0 * SS), int(y1 * SS) + 1):
        span(x0 * SS, x1 * SS, y, col)


def ellipse(cx, cy, rx, ry, col):
    for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        t = (yy / SS - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span((cx - dx) * SS, (cx + dx) * SS, yy, col)


def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def rrect(x0, y0, x1, y1, r, col):
    rect(x0 + r, y0, x1 - r, y1, col)
    rect(x0, y0 + r, x1, y1 - r, col)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, col)


def poly(pts, col):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(xs[i] * SS, xs[i + 1] * SS, yy, col)


def seg(x1, y1, x2, y2, w, col):
    n = max(2, int(math.hypot(x2 - x1, y2 - y1) * 2))
    for i in range(n + 1):
        t = i / n
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, col)


def path(pts, w, col):
    for i in range(len(pts) - 1):
        seg(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], w, col)


FONT = {
    'A': [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    'D': ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    'E': ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    'F': ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    'G': [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    'H': ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    'J': ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    'K': ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    'L': ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    'N': ["#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"],
    'O': [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    'R': ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    'S': [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    'T': ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    ';': [".....", "..#..", "..#..", ".....", "..#..", "..#..", ".#..."],
    ':': [".....", "..#..", "..#..", ".....", "..#..", "..#..", "....."],
    '!': ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    '(': ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ')': [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
    '4': ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    '7': ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    ' ': ["....."] * 7,
}


def text(s, x, y, scale, col, slope=0.0):
    cx = x
    for ch in s:
        glyph = FONT[ch]
        dy = slope * (cx - x)
        for r, row in enumerate(glyph):
            for c, px in enumerate(row):
                if px == '#':
                    rect(cx + c * scale, y + dy + r * scale,
                         cx + (c + 1.18) * scale,
                         y + dy + (r + 1.18) * scale, col)
        cx += 6.2 * scale
    return cx


def text_w(s, scale):
    return len(s) * 6.2 * scale - 1.2 * scale


def scene():
    # background: deep navy gradient
    for i in range(64):
        rect(0, i * 16, W, i * 16 + 16,
             bytes(int(NAVY[j] + (NAVY2[j] - NAVY[j]) * i / 63)
                   for j in range(3)))

    # email window on the screen behind the cat
    rrect(30, 26, 994, 322, 26, SLATE)
    rrect(52, 48, 972, 300, 18, SCREEN)
    rect(52, 48, 972, 92, C("cfe8fa"))
    circle(88, 70, 11, RED)
    circle(126, 70, 11, GOLD)
    circle(164, 70, 11, TEAL)
    text("TO: ALL (47)", 80, 110, 9.5, INK)
    text("ASDFGHJK;", 72, 198, 8.6, GRAY)

    # tilted SENT! stamp
    cx, cy, hw, hh = 820, 240, 150, 52
    ang = math.radians(-7)
    pts = []
    for dx, dy in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)):
        pts.append((cx + dx * math.cos(ang) - dy * math.sin(ang),
                    cy + dx * math.sin(ang) + dy * math.cos(ang)))
    for i in range(4):
        seg(pts[i][0], pts[i][1],
            pts[(i + 1) % 4][0], pts[(i + 1) % 4][1], 9, RED)
    text("SENT!", cx - text_w("SENT!", 10.0) / 2, cy - 35, 10.0, RED,
         slope=math.tan(ang))

    # crooked halo, behind the ears
    for wdt, col in ((30, BROWN), (19, GOLD)):
        pts = []
        for i in range(121):
            t = i / 120 * 2 * math.pi
            ex, ey = 165 * math.cos(t), 35 * math.sin(t)
            a = math.radians(-11)
            pts.append((492 + ex * math.cos(a) - ey * math.sin(a),
                        292 + ex * math.sin(a) + ey * math.cos(a)))
        path(pts, wdt, col)

    # two small halo sparkles
    for sx, sy, r in ((298, 246, 26), (652, 212, 18)):
        poly([(sx, sy - r), (sx + r * 0.28, sy - r * 0.28),
              (sx + r, sy), (sx + r * 0.28, sy + r * 0.28),
              (sx, sy + r), (sx - r * 0.28, sy + r * 0.28),
              (sx - r, sy), (sx - r * 0.28, sy - r * 0.28)], GOLD)
        circle(sx, sy, r * 0.22, WHITE)

    # body behind the keyboard
    ellipse(512, 855, 345, 152, ORANGD)
    ellipse(512, 855, 330, 140, ORANGE)

    # ears
    for sgn in (-1, 1):
        bx = 512 + sgn * 205
        poly([(bx - sgn * 95, 445), (bx + sgn * 18, 258),
              (bx + sgn * 118, 415)], BROWN)
        poly([(bx - sgn * 78, 430), (bx + sgn * 16, 282),
              (bx + sgn * 98, 405)], ORANGE)
        poly([(bx - sgn * 38, 408), (bx + sgn * 14, 312),
              (bx + sgn * 62, 392)], PINK)

    # giant head
    ellipse(512, 582, 288, 256, BROWN)
    ellipse(512, 582, 275, 243, ORANGE)
    ellipse(512, 652, 292, 192, BROWN)
    ellipse(512, 648, 280, 182, ORANGE)
    for dx in (-95, 0, 95):  # forehead stripes
        seg(512 + dx, 372, 512 + dx * 0.82, 438, 26, ORANGD)
    for sgn in (-1, 1):  # cheek stripes
        seg(512 + sgn * 262, 620, 512 + sgn * 196, 640, 20, ORANGD)
        seg(512 + sgn * 258, 685, 512 + sgn * 198, 692, 20, ORANGD)

    # muzzle
    ellipse(512, 702, 158, 100, CREAM)

    # huge eyes glancing right, toward the guilty tail
    for sgn in (-1, 1):
        ex = 512 + sgn * 112
        ellipse(ex, 548, 70, 88, BROWN)
        ellipse(ex, 548, 62, 80, WHITE)
        ellipse(ex + 27, 552, 31, 50, BLACK)
        circle(ex + 38, 528, 11, WHITE)
        # worried innocent brow, inner end raised
        path([(ex - sgn * 58, 436), (ex, 422), (ex + sgn * 56, 450)],
             16, BROWN)

    # nose and small innocent mouth
    poly([(482, 668), (542, 668), (512, 698)], PINKD)
    path([(512, 698), (512, 716)], 8, BROWN)
    path([(512, 716), (486, 736), (458, 724)], 9, BROWN)
    path([(512, 716), (538, 736), (566, 724)], 9, BROWN)

    # blush and whiskers
    ellipse(330, 688, 42, 24, PINK)
    ellipse(694, 688, 42, 24, PINK)
    for sgn in (-1, 1):
        for dy, tilt in ((-26, -14), (0, 0), (26, 14)):
            seg(512 + sgn * 150, 688 + dy,
                512 + sgn * 300, 688 + dy + tilt, 6, C("c98a4b"))

    # sweat drops
    for sx, sy, s in ((272, 408, 0.9), (800, 428, 0.8)):
        poly([(sx, sy - 42 * s), (sx - 24 * s, sy + 18 * s),
              (sx + 24 * s, sy + 18 * s)], BLUE)
        circle(sx, sy + 16 * s, 24 * s, BLUE)
        circle(sx - 8 * s, sy + 8 * s, 7 * s, WHITE)

    # raised paw: swearing an oath of innocence, beans to camera
    seg(308, 782, 192, 578, 112, BROWN)
    seg(308, 782, 192, 578, 96, ORANGE)
    ellipse(172, 488, 80, 104, BROWN)
    ellipse(172, 488, 70, 94, ORANGE)
    ellipse(172, 522, 37, 29, PINK)
    for dx, dy in ((-46, 448), (-16, 428), (16, 428), (46, 448)):
        ellipse(172 + dx, dy, 15, 20, PINK)

    # keyboard slab and keycaps
    rrect(24, 830, 1000, 1012, 24, SLATE)
    labels = ["ASDF", "GHJK"]
    for row in range(2):
        ky = 852 + row * 66
        for col in range(8):
            kx = 52 + col * 88
            glow = (row == 1 and 2 <= col <= 4)
            rrect(kx, ky, kx + 72, ky + 50, 10, KEYG if glow else KEY)
            if col < 4:
                ch = labels[row][col]
                text(ch, kx + 36 - text_w(ch, 5.2) / 2, ky + 7, 5.2, INK)

    # giant red ENTER key
    rrect(752, 846, 984, 974, 16, REDD)
    rrect(752, 838, 984, 966, 16, RED)
    text("ENTER", 868 - text_w("ENTER", 7.4) / 2, 892, 7.4, WHITE)

    # striped tail pressing ENTER
    tpts = [(696, 850), (792, 756), (856, 772), (868, 836)]
    path(tpts, 66, BROWN)
    d = 0.0
    for i in range(len(tpts) - 1):
        x1, y1 = tpts[i]
        x2, y2 = tpts[i + 1]
        seglen = math.hypot(x2 - x1, y2 - y1)
        n = int(seglen)
        for j in range(n + 1):
            t = j / max(n, 1)
            band = int((d + seglen * t) // 44) % 2
            circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, 27,
                   ORANGD if band else ORANGE)
        d += seglen
    ellipse(868, 842, 54, 34, BROWN)
    ellipse(868, 840, 46, 27, ORANGE)
    seg(844, 824, 844, 854, 13, ORANGD)
    seg(880, 822, 880, 852, 13, ORANGD)

    # lawyer shirt collar and tie over the keyboard
    poly([(428, 792), (496, 812), (488, 866), (446, 852)], WHITE)
    poly([(596, 792), (528, 812), (536, 866), (578, 852)], WHITE)
    poly([(478, 796), (546, 796), (536, 852), (488, 852)], REDD)
    poly([(488, 852), (536, 852), (552, 938), (512, 986),
          (472, 938)], RED)
    poly([(488, 852), (512, 852), (512, 986), (472, 938)], C("c92a38"))
    circle(512, 824, 9, GOLD)

    # other paw planted flat on the glowing keycaps
    seg(356, 812, 384, 900, 104, BROWN)
    seg(356, 812, 384, 900, 88, ORANGE)
    ellipse(392, 914, 124, 62, BROWN)
    ellipse(392, 908, 114, 53, ORANGE)
    for dx in (-74, -25, 25, 74):
        ellipse(392 + dx, 950, 27, 21, BROWN)
        ellipse(392 + dx, 948, 21, 16, ORANGE)
    for dx in (-50, 0, 50):
        seg(392 + dx, 888, 392 + dx, 940, 10, ORANGD)


def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        r0 = (2 * y) * SW * 3
        r1 = (2 * y + 1) * SW * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            for ch in range(3):
                raw.append((buf[i0 + ch] + buf[i0 + 3 + ch] +
                            buf[i1 + ch] + buf[i1 + 3 + ch] + 2) // 4)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def main():
    scene()
    data = png_bytes()
    if len(sys.argv) > 1:
        out = sys.argv[1]
    elif os.path.isdir("/output"):
        out = "/output/entry.png"
    else:
        out = "entry.png"
    with open(out, "wb") as f:
        f.write(data)
    print(out, len(data))


if __name__ == "__main__":
    main()
