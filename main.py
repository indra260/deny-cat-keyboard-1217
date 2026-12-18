"""Deny Everything: the cat on the keyboard.

One-frame picture entry: a huge orange cat sits on the keyboard with
a crooked innocent halo, one paw raised in denial and the other still
planted on a glowing ENTER key, while the monitor behind it shows
gibberish already SENT TO: BOSS. Pure standard library: the scene is
rasterised by hand at double size, box-downsampled, and written as a
1024x1024 PNG with a hand-rolled encoder. No network, no randomness,
byte-identical on every run.
"""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2  # supersample factor for smooth edges
CW, CH = W * SS, H * SS
canvas = bytearray(CW * CH * 3)


def put(x, y, rgb):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        canvas[i:i + 3] = bytes(rgb)


def span(x0, x1, y, rgb):
    if y < 0 or y >= CH:
        return
    x0 = max(0, x0)
    x1 = min(CW - 1, x1)
    if x1 < x0:
        return
    i = (y * CW + x0) * 3
    canvas[i:i + (x1 - x0 + 1) * 3] = bytes(rgb) * (x1 - x0 + 1)


def rect(x, y, w, h, rgb):
    x, y, w, h = x * SS, y * SS, w * SS, h * SS
    for yy in range(y, y + h):
        span(x, x + w - 1, yy, rgb)


def rrect(x, y, w, h, r, rgb):
    rect(x + r, y, w - 2 * r, h, rgb)
    rect(x, y + r, w, h - 2 * r, rgb)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)):
        ellipse(cx, cy, r, r, rgb)


def ellipse(cx, cy, rx, ry, rgb):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for yy in range(cy - ry, cy + ry + 1):
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = int(rx * math.sqrt(1 - t * t))
        span(cx - dx, cx + dx, yy, rgb)


def ring(cx, cy, rx, ry, thick, rgb, tilt=0.0):
    steps = 220
    for i in range(steps):
        a = 2 * math.pi * i / steps
        px = cx + rx * math.cos(a)
        py = cy + ry * math.sin(a) + tilt * math.cos(a)
        ellipse(round(px), round(py), thick, thick, rgb)


def poly(points, rgb):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for yy in range(min(ys), max(ys) + 1):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                nodes.append(int(x1 + (yy - y1) * (x2 - x1) / (y2 - y1)))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(nodes[i], nodes[i + 1], yy, rgb)


def line(x1, y1, x2, y2, thick, rgb):
    steps = max(abs(x2 - x1), abs(y2 - y1), 1) * 2
    for i in range(steps + 1):
        t = i / steps
        ellipse(round(x1 + (x2 - x1) * t), round(y1 + (y2 - y1) * t),
                thick, thick, rgb)


def arc(cx, cy, rx, ry, a0, a1, thick, rgb):
    steps = 90
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        ellipse(round(cx + rx * math.cos(a)), round(cy + ry * math.sin(a)),
                thick, thick, rgb)


# 5x7 bitmap font, uppercase only: rows of bits, MSB left.
FONT = {
    "A": (14, 17, 17, 31, 17, 17, 17), "B": (30, 17, 17, 30, 17, 17, 30),
    "C": (14, 17, 16, 16, 16, 17, 14), "D": (30, 17, 17, 17, 17, 17, 30),
    "E": (31, 16, 16, 30, 16, 16, 31), "F": (31, 16, 16, 30, 16, 16, 16),
    "G": (14, 17, 16, 23, 17, 17, 15), "H": (17, 17, 17, 31, 17, 17, 17),
    "I": (14, 4, 4, 4, 4, 4, 14), "J": (7, 2, 2, 2, 2, 18, 12),
    "K": (17, 18, 20, 24, 20, 18, 17), "L": (16, 16, 16, 16, 16, 16, 31),
    "M": (17, 27, 21, 21, 17, 17, 17), "N": (17, 25, 21, 19, 17, 17, 17),
    "O": (14, 17, 17, 17, 17, 17, 14), "P": (30, 17, 17, 30, 16, 16, 16),
    "Q": (14, 17, 17, 17, 21, 18, 13), "R": (30, 17, 17, 30, 20, 18, 17),
    "S": (15, 16, 16, 14, 1, 1, 30), "T": (31, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 14), "V": (17, 17, 17, 17, 17, 10, 4),
    "W": (17, 17, 17, 21, 21, 27, 17), "X": (17, 10, 4, 4, 4, 10, 17),
    "Y": (17, 17, 10, 4, 4, 4, 4), "Z": (31, 1, 2, 4, 8, 16, 31),
    "0": (14, 17, 19, 21, 25, 17, 14), "1": (4, 12, 4, 4, 4, 4, 14),
    "3": (30, 1, 1, 14, 1, 1, 30), "4": (2, 6, 10, 18, 31, 2, 2),
    "7": (31, 1, 2, 4, 8, 8, 8), ":": (0, 12, 12, 0, 12, 12, 0),
    ";": (0, 12, 12, 0, 12, 12, 8), "!": (4, 4, 4, 4, 4, 0, 4),
    ".": (0, 0, 0, 0, 0, 12, 12), "-": (0, 0, 0, 31, 0, 0, 0),
    " ": (0, 0, 0, 0, 0, 0, 0),
}


def text(x, y, s, scale, rgb, bold=False):
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[" "])
        for row, bits in enumerate(glyph):
            for col in range(5):
                if bits & (16 >> col):
                    rect(cx + col * scale, y + row * scale, scale, scale, rgb)
                    if bold:
                        rect(cx + col * scale + 1, y + row * scale,
                             scale, scale, rgb)
        cx += 6 * scale
    return cx


def text_w(s, scale):
    return len(s) * 6 * scale - scale


# Palette
NAVY_T, NAVY_B = (24, 38, 68), (11, 18, 36)
GLOW = (255, 214, 130)
SCREEN_T, SCREEN_B = (232, 250, 255), (178, 226, 242)
INK = (28, 44, 66)
RED = (214, 40, 57)
ORANGE, ORANGE_D, CREAM = (244, 147, 49), (203, 105, 27), (255, 238, 214)
PINK = (244, 130, 150)
GOLD = (255, 205, 64)
SLATE, SLATE_L = (38, 46, 64), (86, 99, 128)
WHITE, BLACK = (255, 255, 255), (24, 22, 30)


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def scene():
    # Room: night gradient + warm spotlight behind the culprit.
    for y in range(H):
        rect(0, y, W, 1, lerp(NAVY_T, NAVY_B, y / H))
    ellipse(512, 500, 470, 430, (44, 58, 94))
    ellipse(512, 500, 380, 350, (58, 72, 108))

    # Monitor with the evidence glowing on it.
    rrect(84, 52, 856, 424, 26, (16, 22, 38))
    for y in range(84, 444):
        rect(114, y, 796, 1, lerp(SCREEN_T, SCREEN_B, (y - 84) / 360))
    rect(114, 84, 796, 44, (196, 228, 240))
    ellipse(146, 106, 11, 11, RED)
    ellipse(182, 106, 11, 11, GOLD)
    ellipse(218, 106, 11, 11, (74, 190, 120))
    # Evidence text lives in the zones the cat cannot cover: the
    # addressee top-left, the stamp top-right, gibberish down both
    # sides of the head, so the twist reads at thumbnail size.
    text(134, 144, "TO:BOSS", 6, RED, bold=True)
    text(134, 212, "ASDFJKL;", 6, INK)
    text(134, 268, "ZXCVBNM", 6, INK)
    text(134, 324, "QWERTY", 6, INK)
    text(134, 380, "MEOW!!", 6, (90, 110, 140))
    text(706, 232, "ASDF", 6, INK)
    text(706, 286, "JKL;", 6, INK)
    text(706, 340, "QWER", 6, INK)
    text(706, 394, "!!!!", 6, RED)
    # SENT stamp, the point of no return.
    rrect(640, 132, 258, 80, 12, RED)
    rrect(650, 142, 238, 60, 8, (255, 240, 238))
    text(668, 150, "SENT!", 7, RED, bold=True)
    rect(452, 476, 120, 40, (16, 22, 38))  # monitor neck

    # Desk + keyboard the cat is sitting on.
    rect(0, 700, W, 324, (74, 48, 40))
    rect(0, 700, W, 14, (96, 64, 52))
    poly([(52, 1024), (168, 724), (856, 724), (972, 1024)], SLATE)
    for row in range(4):
        y = 752 + row * 66
        inset = 150 - row * 26
        for col in range(11):
            x = inset + col * 66
            if 300 < x < 700 and row < 3:
                continue  # keys hidden under the cat
            # A few keys glow where the loaf's weight is pressing.
            pressed = (row, col) in ((2, 0), (3, 1), (1, 10))
            rrect(x, y, 54, 48, 8, GOLD if pressed else SLATE_L)
            rrect(x + 5, y + 5, 44, 16, 6,
                  (255, 232, 150) if pressed else (118, 132, 162))

    # Tail curling out from behind, tip twitching clear of ENTER.
    arc(884, 826, 96, 158, -1.3, 1.9, 28, ORANGE)
    arc(884, 826, 96, 158, -1.3, -0.5, 28, ORANGE_D)

    # Body: one big loaf planted on the keys.
    ellipse(512, 812, 292, 238, ORANGE)
    ellipse(512, 862, 186, 168, CREAM)

    # Raised denying paw, toe beans out: "who, me?"
    line(316, 716, 238, 560, 52, ORANGE)
    ellipse(232, 528, 66, 76, ORANGE)
    ellipse(232, 548, 34, 30, PINK)
    for tx, ty in ((192, 492), (232, 478), (272, 492)):
        ellipse(tx, ty, 15, 19, PINK)

    # Head: caught mid-crime, looking straight at the viewer.
    poly([(336, 356), (368, 196), (472, 292)], ORANGE)
    poly([(688, 356), (656, 196), (552, 292)], ORANGE)
    poly([(362, 330), (382, 240), (442, 296)], PINK)
    poly([(662, 330), (642, 240), (582, 296)], PINK)
    ellipse(512, 472, 224, 196, ORANGE)
    ellipse(512, 556, 128, 92, CREAM)  # muzzle
    for sx in (452, 512, 572):  # forehead stripes
        line(sx, 292, sx, 348, 11, ORANGE_D)
    for sx, sy in ((322, 470), (702, 470)):  # cheek stripes
        line(sx, sy, sx + (46 if sx < 512 else -46), sy + 12, 10, ORANGE_D)

    # Eyes: huge, innocent, pupils flicked up at the viewer.
    for ex in (424, 600):
        ellipse(ex, 452, 56, 66, WHITE)
        ellipse(ex - 10, 430, 30, 38, BLACK)
        ellipse(ex - 20, 414, 11, 14, WHITE)
        ellipse(ex + 6, 448, 6, 8, WHITE)
    arc(424, 392, 62, 34, 3.5, 5.9, 9, ORANGE_D)   # raised brows
    arc(600, 392, 62, 34, 3.5, 5.9, 9, ORANGE_D)
    poly([(488, 532), (536, 532), (512, 558)], PINK)  # nose
    ellipse(512, 592, 20, 24, (120, 52, 52))           # small "o" mouth
    ellipse(512, 600, 12, 12, PINK)
    for wy, tilt in ((528, -18), (556, 0), (584, 18)):  # whiskers
        line(396, wy, 268, wy + tilt, 5, WHITE)
        line(628, wy, 756, wy + tilt, 5, WHITE)
    ellipse(392, 540, 34, 20, (250, 170, 140))  # blush
    ellipse(632, 540, 34, 20, (250, 170, 140))

    # Crooked halo: innocence, slightly slipped, clear of the text.
    ring(512, 202, 118, 32, 13, GOLD, tilt=24)
    ring(512, 202, 118, 32, 6, (255, 232, 150), tilt=24)
    for sx, sy in ((392, 116), (668, 250)):  # halo sparkles
        line(sx - 16, sy, sx + 16, sy, 5, GOLD)
        line(sx, sy - 16, sx, sy + 16, 5, GOLD)

    # Sweat drop of the truly innocent.
    poly([(806, 414), (784, 470), (828, 470)], (120, 205, 245))
    ellipse(806, 472, 23, 20, (120, 205, 245))
    ellipse(798, 462, 7, 10, WHITE)

    # The other paw, still planted on ENTER: key tall enough that
    # its label survives under the paw, gold glow behind the press.
    rrect(680, 848, 220, 144, 16, GOLD)
    rrect(688, 856, 204, 128, 14, RED)
    rrect(700, 866, 180, 34, 10, (240, 96, 110))
    line(664, 736, 772, 862, 56, ORANGE)
    ellipse(790, 884, 80, 52, ORANGE)
    for tx in (746, 790, 834):
        line(tx, 846, tx, 876, 6, ORANGE_D)
    ellipse(790, 902, 40, 23, PINK)
    text(712, 942, "ENTER", 6, WHITE, bold=True)


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            i = (y * W + x) * 3
            base = ((2 * y) * CW + 2 * x) * 3
            for c in range(3):
                out[i + c] = (canvas[base + c] + canvas[base + 3 + c]
                              + canvas[base + CW * 3 + c]
                              + canvas[base + CW * 3 + 3 + c] + 2) // 4
    return bytes(out)


def png(rgb):
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3]
                   for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    scene()
    data = png(downsample())
    assert len(data) <= 1024 * 1024, len(data)
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "wb") as f:
        f.write(data)
    print(f"wrote {out} {len(data)} bytes {W}x{H}")


if __name__ == "__main__":
    main()
