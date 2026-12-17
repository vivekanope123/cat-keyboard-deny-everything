"""Deny everything: cat caught on the keyboard, one frame.

1024x1024 PNG from the standard library alone (the grader has no
PIL). Composition is a thumbnail gag: glowing screen full of
gibberish up top, huge keyboard below, and the cat sitting squarely
on the keys wearing a crooked halo, one paw still pressing ENTER.
"""

import math
import os
import struct
import zlib

SIZE = 1024
buf = bytearray(SIZE * SIZE * 3)

DARK = (32, 34, 52)
SCREEN = (24, 60, 72)
GLOW = (120, 255, 190)
KEY = (238, 240, 248)
KEY_EDGE = (170, 176, 200)
CAT = (96, 98, 118)
CAT_LIGHT = (210, 212, 226)
STRIPE = (62, 64, 84)
PINK = (250, 170, 190)
RED = (232, 70, 60)
GOLD = (252, 204, 72)


def set_px(x, y, rgb):
    if 0 <= x < SIZE and 0 <= y < SIZE:
        off = (y * SIZE + x) * 3
        buf[off:off + 3] = bytes(rgb)


def box(x0, y0, x1, y1, rgb):
    span = bytes(rgb) * max(0, x1 - x0)
    for y in range(max(0, y0), min(SIZE, y1)):
        off = (y * SIZE + max(0, x0)) * 3
        buf[off:off + len(span)] = span


def oval(cx, cy, rx, ry, rgb):
    y = cy - ry
    while y <= cy + ry:
        frac = 1.0 - ((y - cy) / ry) ** 2
        if frac >= 0:
            half = int(rx * math.sqrt(frac))
            box(cx - half, y, cx + half + 1, y + 1, rgb)
        y += 1


def stroke(x0, y0, x1, y1, radius, rgb):
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) or 1
    for i in range(steps + 1):
        oval(x0 + (x1 - x0) * i // steps,
             y0 + (y1 - y0) * i // steps, radius, radius, rgb)


def tri(p, q, r, rgb):
    xs = [p[0], q[0], r[0]]
    ys = [p[1], q[1], r[1]]
    for y in range(min(ys), max(ys) + 1):
        for x in range(min(xs), max(xs) + 1):
            d = ((q[1] - r[1]) * (p[0] - r[0])
                 + (r[0] - q[0]) * (p[1] - r[1]))
            a = ((q[1] - r[1]) * (x - r[0])
                 + (r[0] - q[0]) * (y - r[1])) / d
            b = ((r[1] - p[1]) * (x - r[0])
                 + (p[0] - r[0]) * (y - r[1])) / d
            if a >= 0 and b >= 0 and a + b <= 1:
                set_px(x, y, rgb)


# Tiny 5x7 pixel letters, just enough for keyboard gibberish.
FONT = {
    "a": "01110 10001 10001 11111 10001 10001 10001",
    "s": "01111 10000 10000 01110 00001 00001 11110",
    "d": "11110 10001 10001 10001 10001 10001 11110",
    "f": "11111 10000 10000 11110 10000 10000 10000",
    "j": "00111 00010 00010 00010 00010 10010 01100",
    "k": "10001 10010 10100 11000 10100 10010 10001",
    "l": "10000 10000 10000 10000 10000 10000 11111",
    "q": "01110 10001 10001 10001 10101 10010 01101",
    "w": "10001 10001 10001 10101 10101 10101 01010",
    "e": "11111 10000 10000 11110 10000 10000 11111",
    "r": "11110 10001 10001 11110 10100 10010 10001",
    ";": "00000 00100 00100 00000 00100 00100 01000",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}


def gibberish(x, y, text, scale, rgb):
    for ch in text:
        rows = FONT[ch].split()
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    box(x + rx * scale, y + ry * scale,
                        x + (rx + 1) * scale, y + (ry + 1) * scale, rgb)
        x += 6 * scale


def monitor():
    box(90, 60, 934, 470, DARK)
    box(120, 90, 904, 425, SCREEN)
    lines = ["asdf jkl; asdf", "qwer qwer jkl;", "asdfasdf jkljkl",
             "qwerasdf jkl; qwe"]
    for i, text in enumerate(lines):
        gibberish(165, 130 + i * 72, text, 6, GLOW)
    # Blinking cursor block after the last line, plus a paw-print
    # smudge of glowing pixels where the cat walked over the screen.
    box(760, 352, 792, 392, GLOW)
    oval(855, 150, 26, 20, GLOW)
    for tx, ty in ((822, 118), (855, 108), (888, 118)):
        oval(tx, ty, 11, 14, GLOW)
    box(462, 470, 562, 535, DARK)
    box(360, 535, 664, 562, DARK)


def keyboard():
    # Desk, then a big keyboard slab the cat can sit on.
    box(0, 700, SIZE, SIZE, (120, 82, 58))
    box(60, 730, 964, 985, (52, 54, 74))
    box(80, 748, 944, 968, (70, 73, 96))
    rows = [(762, 12), (828, 12), (894, 11)]
    for row_y, count in rows:
        for i in range(count):
            kx = 105 + i * 70
            box(kx, row_y, kx + 56, row_y + 52, KEY_EDGE)
            box(kx + 4, row_y + 4, kx + 52, row_y + 44, KEY)
    # The guilty red ENTER key, bottom right, under the paw.
    box(790, 894, 930, 946, (150, 40, 36))
    box(796, 898, 924, 938, RED)
    # Space bar front and centre.
    box(330, 952, 690, 982, KEY_EDGE)
    box(336, 955, 684, 978, KEY)


def cat():
    # Tail wrapped around the keyboard's left corner, tip twitching.
    for t in range(0, 200, 3):
        ang = math.radians(140 + t)
        oval(300 + int(230 * math.cos(ang)), 760 + int(120 * math.sin(ang)),
             36, 36, CAT)
    oval(128, 862, 44, 40, STRIPE)
    # Body planted on the keys.
    oval(512, 700, 235, 190, CAT)
    oval(512, 745, 150, 130, CAT_LIGHT)
    for sx in (380, 450, 575, 645):
        stroke(sx, 545, sx + 14, 620, 12, STRIPE)
    # Head: wide innocent eyes aimed straight at the viewer.
    oval(512, 430, 195, 165, CAT)
    tri((365, 355), (385, 195), (475, 300), CAT)
    tri((660, 355), (640, 195), (550, 300), CAT)
    tri((392, 330), (402, 245), (450, 305), PINK)
    tri((633, 330), (623, 245), (575, 305), PINK)
    for sx in (455, 512, 570):
        stroke(sx, 278, sx, 330, 10, STRIPE)
    for ex in (432, 592):
        oval(ex, 425, 52, 62, (255, 255, 255))
        oval(ex, 432, 30, 40, (40, 90, 60))
        oval(ex, 432, 15, 26, (18, 18, 24))
        oval(ex - 12, 408, 11, 11, (255, 255, 255))
    # Raised innocent brows, tiny mouth, blush, whiskers.
    stroke(385, 345, 475, 330, 9, STRIPE)
    stroke(550, 330, 640, 345, 9, STRIPE)
    tri((495, 495), (530, 495), (512, 518), (232, 96, 110))
    stroke(512, 518, 512, 535, 6, DARK)
    oval(488, 540, 24, 14, CAT)
    oval(537, 540, 24, 14, CAT)
    oval(378, 505, 40, 24, PINK)
    oval(647, 505, 40, 24, PINK)
    for wy, tilt in ((490, -22), (518, 0), (546, 22)):
        stroke(395, wy, 250, wy + tilt, 5, (220, 222, 235))
        stroke(630, wy, 775, wy + tilt, 5, (220, 222, 235))
    # Crooked halo: innocence, slightly askew.
    for deg in range(0, 360, 2):
        ang = math.radians(deg)
        hx = 512 + int(120 * math.cos(ang))
        hy = 185 + int(30 * math.sin(ang)) + int(18 * math.cos(ang))
        oval(hx, hy, 13, 13, GOLD)
    # Sweat drops betray the halo.
    for sx, sy in ((300, 330), (725, 300)):
        oval(sx, sy, 16, 27, (110, 190, 245))
        tri((sx - 16, sy - 6), (sx + 16, sy - 6), (sx, sy - 48),
            (110, 190, 245))
    # Left paw raised in denial; right paw still on ENTER.
    stroke(350, 700, 255, 565, 44, CAT)
    oval(245, 545, 58, 66, CAT)
    oval(245, 555, 34, 40, PINK)
    for tx, ty in ((205, 500), (245, 485), (285, 500)):
        oval(tx, ty, 17, 21, PINK)
    stroke(650, 720, 815, 880, 46, CAT)
    oval(838, 905, 66, 48, CAT)
    for tx in (800, 838, 876):
        stroke(tx, 872, tx, 902, 7, STRIPE)
    # Front paw flat on the middle keys for good measure.
    oval(430, 905, 62, 42, CAT)
    for tx in (395, 430, 465):
        stroke(tx, 875, tx, 903, 7, STRIPE)


def write_png(path):
    scanlines = []
    for y in range(SIZE):
        scanlines.append(b"\x00" + bytes(buf[y * SIZE * 3:(y + 1) * SIZE * 3]))

    def chunk(tag, payload):
        crc = zlib.crc32(tag + payload) & 0xFFFFFFFF
        return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", crc)

    data = b"".join([
        b"\x89PNG\r\n\x1a\n",
        chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)),
        chunk(b"IDAT", zlib.compress(b"".join(scanlines), 9)),
        chunk(b"IEND", b""),
    ])
    assert len(data) <= 1048576, len(data)
    with open(path, "wb") as fh:
        fh.write(data)
    return len(data)


def main():
    box(0, 0, SIZE, SIZE, (250, 238, 214))
    monitor()
    keyboard()
    cat()
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(folder, exist_ok=True)
    size = write_png(os.path.join(folder, "entry.png"))
    print(f"entry.png {SIZE}x{SIZE} {size} bytes")


if __name__ == "__main__":
    main()
