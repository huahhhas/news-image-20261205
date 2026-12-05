#!/usr/bin/env python3
"""news-image-20261205: summarise the world news of Saturday 5 December 2026
in one 1024x1024 PNG, drawn entirely with the Python standard library.

No network access at run time. Deterministic: running it twice produces a
byte-identical file (fixed palette, fixed layout, zlib level 9).

Usage: python3 main.py [output_path]   (default: entry.png)
"""

import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette ---
PAPER = (247, 243, 234)
INK = (26, 26, 26)
WHITE = (255, 255, 255)
NAVY = (15, 27, 45)
RED = (178, 34, 34)
GREY = (110, 110, 105)
LIGHT = (232, 228, 218)
ORANGE = (247, 147, 26)
BLUE = (43, 108, 196)
GREEN = (34, 120, 60)
GOLD = (212, 175, 55)
DARKGREY = (70, 70, 70)

# ------------------------------------------------------------- 5x7 bitmap ---
# Each glyph: 7 rows of 5 bits, "1" = pixel on.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
}

# ------------------------------------------------------------------- canvas --
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * w * h)  # RGB rows, flat

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, length, color, thick=1):
        for t in range(thick):
            for xx in range(x, x + length):
                self.set(xx, y + t, color)

    def vline(self, x, y, length, color, thick=1):
        for t in range(thick):
            for yy in range(y, y + length):
                self.set(x + t, yy, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            for a in range(thick):
                for b in range(thick):
                    self.set(x0 + a, y0 + b, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def ring(self, cx, cy, r, color, thick=3):
        for yy in range(cy - r - thick, cy + r + thick + 1):
            for xx in range(cx - r - thick, cx + r + thick + 1):
                d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
                if r - thick <= d <= r:
                    self.set(xx, yy, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        # fill via scanline on bounding box with barycentric test
        minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
        miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if d == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / d
                b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / d
                c = 1 - a - b
                if a >= 0 and b >= 0 and c >= 0:
                    self.set(xx, yy, color)

    # ------------------------------------------------------------ text -----
    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def draw_text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch)
            if glyph is None:
                raise ValueError("no glyph for %r" % ch)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def draw_text_centered(self, cx, y, s, scale, color):
        self.draw_text(cx - self.text_width(s, scale) // 2, y, s, scale, color)

    def wrap(self, s, scale, max_w):
        """Greedy word wrap; returns list of lines fitting max_w pixels."""
        lines, cur = [], ""
        for word in s.split(" "):
            trial = (cur + " " + word).strip()
            if self.text_width(trial, scale) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


# -------------------------------------------------------------- pictograms ---
def pic_bitcoin(c, x, y, s):
    # orange coin with a white B
    c.circle(x + 62, y + 62, 58, ORANGE)
    c.ring(x + 62, y + 62, 58, (210, 110, 10), 3)
    c.draw_text_centered(x + 62, y + 22, "B", 11, WHITE)


def pic_court(c, x, y, s):
    # courthouse: pediment + columns + steps
    c.triangle(x + 8, y + 58, x + 62, y + 8, x + 116, y + 58, NAVY)
    c.rect(x + 8, y + 58, 108, 6, NAVY)
    for i in range(4):
        c.rect(x + 14 + i * 26, y + 64, 10, 42, NAVY)
    c.rect(x + 8, y + 106, 108, 6, NAVY)
    c.rect(x + 4, y + 112, 116, 6, NAVY)


def pic_bars(c, x, y, s):
    # prison bars
    c.rect(x + 8, y + 8, 108, 8, DARKGREY)
    c.rect(x + 8, y + 110, 108, 8, DARKGREY)
    for i in range(5):
        c.rect(x + 16 + i * 20, y + 8, 8, 110, DARKGREY)
    c.draw_text_centered(x + 62, y + 46, "6", 7, RED)


def pic_blast(c, x, y, s):
    # starburst explosion
    cx, cy = x + 62, y + 62
    for k in range(12):
        import math
        ang = k * 30.0 * math.pi / 180.0
        r1, r2 = 18, 58
        c.line(cx + int(r1 * math.cos(ang)), cy + int(r1 * math.sin(ang)),
               cx + int(r2 * math.cos(ang)), cy + int(r2 * math.sin(ang)),
               RED if k % 2 == 0 else GOLD, 5)
    c.circle(cx, cy, 20, GOLD)
    c.circle(cx, cy, 10, RED)


def pic_skyline(c, x, y, s):
    # city skyline under a smoky sky
    c.rect(x + 8, y + 40, 108, 78, LIGHT)
    c.rect(x + 8, y + 118, 108, 4, INK)
    heights = [58, 88, 70, 96, 62]
    bx = x + 12
    for hgt in heights:
        c.rect(bx, y + 118 - hgt, 16, hgt, BLUE)
        bx += 20
    # smoke columns rising
    c.rect(x + 30, y + 12, 8, 34, GREY)
    c.rect(x + 74, y + 4, 8, 40, GREY)
    c.circle(x + 34, y + 10, 8, GREY)
    c.circle(x + 78, y + 4, 8, GREY)


def pic_chess(c, x, y, s):
    # 8x8 chessboard with two pieces
    sq = 14
    ox, oy = x + 6, y + 6
    for r in range(8):
        for col in range(8):
            if (r + col) % 2 == 0:
                c.rect(ox + col * sq, oy + r * sq, sq, sq, INK)
    # white king (circle + cross) on a light square
    c.circle(ox + 3 * sq + 7, oy + 6 * sq + 7, 9, WHITE)
    c.rect(ox + 3 * sq + 5, oy + 6 * sq - 2, 4, 18, WHITE)
    c.rect(ox + 3 * sq - 2, oy + 6 * sq + 5, 18, 4, WHITE)
    # black queen (circle) on a dark square
    c.circle(ox + 5 * sq + 7, oy + 1 * sq + 7, 9, RED)
    c.circle(ox + 5 * sq + 7, oy + 1 * sq + 7, 4, WHITE)


# ------------------------------------------------------------------- stories -
# All six stories were reported on 5 December 2026 (Reuters/BBC/WSJ/
# Al Jazeera/The Hindu, as indexed 5 Dec 2026).
STORIES = [
    dict(tag="MARKETS", color=ORANGE, pic=pic_bitcoin,
         title="BITCOIN SLIDES BELOW $50,000",
         caption="Crypto fear hits a record low as the coin falls under $50k."),
    dict(tag="USA", color=NAVY, pic=pic_court,
         title="FORT HOOD EXECUTION GOES AHEAD",
         caption="Top court clears the first US Army execution in 65 years."),
    dict(tag="USA", color=RED, pic=pic_bars,
         title="BOLTON JAILED FOR SIX MONTHS",
         caption="Ex-Trump adviser sentenced over classified material."),
    dict(tag="LEBANON", color=GREEN, pic=pic_blast,
         title="BLAST HITS TROOPS IN LEBANON",
         caption="Grenade attack wounds soldiers amid Hezbollah protests."),
    dict(tag="UKRAINE", color=BLUE, pic=pic_skyline,
         title="KYIV HIT AS 25 KILLED IN STRIKES",
         caption="Russian attacks damage the German embassy in Kyiv."),
    dict(tag="SPORT", color=DARKGREY, pic=pic_chess,
         title="CHESS: GAME 9 ENDS IN A DRAW",
         caption="Sindarov still leads Gukesh 5.5-3.5 in Geneva."),
]


def draw():
    c = Canvas(W, H, PAPER)

    # ---- masthead ----
    c.rect(0, 0, W, 168, NAVY)
    c.draw_text_centered(W // 2, 26, "THE WORLD IN ONE IMAGE", 5, WHITE)
    c.hline(232, 96, 560, RED, 4)
    c.draw_text_centered(W // 2, 116, "SATURDAY 5 DECEMBER 2026", 3, (255, 205, 80))
    c.draw_text_centered(W // 2, 152, "SIX STORIES THAT SHAPED THE DAY",
                         2, (200, 205, 215))

    # ---- story grid: 2 columns x 3 rows ----
    margin, gap = 16, 16
    pw, ph = (W - 2 * margin - gap) // 2, 246
    for i, st in enumerate(STORIES):
        col, row = i % 2, i // 2
        x = margin + col * (pw + gap)
        y = 184 + row * (ph + gap)
        c.rect(x, y, pw, ph, WHITE)
        # border
        c.rect(x, y, pw, 2, INK)
        c.rect(x, y + ph - 2, pw, 2, INK)
        c.rect(x, y, 2, ph, INK)
        c.rect(x + pw - 2, y, 2, ph, INK)
        # colour band + tag
        c.rect(x + 2, y + 2, pw - 4, 8, st["color"])
        c.draw_text(x + 14, y + 22, st["tag"], 2, st["color"])
        # pictogram (left) and title (right)
        st["pic"](c, x + 14, y + 52, 1)
        tx = x + 158
        tw = pw - 158 - 14
        lines = c.wrap(st["title"].upper(), 3, tw)
        ly = y + 56
        for ln in lines[:3]:
            c.draw_text(tx, ly, ln, 3, INK)
            ly += 26
        # caption, full width under the pictogram
        cap_lines = c.wrap(st["caption"].upper(), 2, pw - 28)
        cy = y + 190
        for ln in cap_lines[:2]:
            c.draw_text(x + 14, cy, ln, 2, (60, 60, 60))
            cy += 18

    # ---- footer ----
    c.hline(16, 962, W - 32, INK, 2)
    c.draw_text_centered(
        W // 2, 976,
        "SOURCES: BBC, REUTERS, WSJ, AL JAZEERA, THE HINDU - 5 DEC 2026",
        2, GREY)

    return c


# ------------------------------------------------------------------ PNG out --
def png_bytes(c):
    raw = bytearray()
    for y in range(c.h):
        raw.append(0)  # filter: none
        raw += c.px[y * c.w * 3:(y + 1) * c.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main():
    if len(sys.argv) > 1:
        out = sys.argv[1]
    else:
        out = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "."), "entry.png")
    data = png_bytes(draw())
    with open(out, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (out, len(data)))


if __name__ == "__main__":
    main()
