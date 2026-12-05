#!/usr/bin/env python3
"""The World Today -- Saturday 5 December 2026 in one image.

make.fun competition news-image-20261205: "Sum up 5 December's world
news in one image".

The program draws a 1024x1024 newspaper front page with four verified
stories from 5 December 2026 and writes it to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output).

Pure Python 3 standard library only: no network, no fonts on disk, no
third-party packages.  Text is rendered with a 5x7 bitmap font defined
below, and the PNG is encoded by hand (zlib + struct).  The output is
fully deterministic: the same input always produces the same bytes.

Stories (each verified against at least two independent sources; see
README.md and HANDOFF.md):
  1. PAKISTAN -- militants seize hostages at Barrick's Reko Diq
     copper-gold camp; a rescue operation is under way.
  2. MIDDLE EAST -- a US F-16 goes down near the Strait of Hormuz;
     the pilot is rescued by a drone boat; the cause is unclear.
  3. UNITED STATES -- the US military's first execution since 1961:
     Nidal Hasan faces a firing squad at Fort Hood, set for 1 p.m.
  4. SPACE -- SpaceX is set to launch the NROL-132 spy satellites
     on a Falcon 9 from Vandenberg, California.
"""

import binascii
import math
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------------------
# Colours
# ---------------------------------------------------------------------------
PAPER = (246, 241, 231)     # newsprint
INK = (20, 20, 20)          # near-black text
NAVY = (20, 36, 61)         # header band / panel borders
GOLD = (232, 201, 106)      # header accent
WHITE = (255, 255, 255)
GREY = (68, 68, 68)         # sub-headline text
SKY = (188, 216, 232)
SEA = (46, 111, 158)
SAND = (201, 160, 107)
ROCK = (138, 90, 51)
NIGHT = (16, 28, 51)

KICKERS = {
    "pakistan": (179, 84, 30),    # burnt orange
    "mideast": (31, 111, 107),    # teal
    "us": (29, 78, 137),          # blue
    "space": (74, 45, 107),       # purple
}

# ---------------------------------------------------------------------------
# 5x7 bitmap font, drawn for this entry.  Each glyph is 7 rows of 5 cells;
# '#' is ink, '.' is empty.  Upper case, digits and a small set of marks.
# ---------------------------------------------------------------------------
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".....", "..#.."),
    ",": (".....", ".....", ".....", ".....", ".....", "..#..", ".#..."),
    ":": (".....", "..#..", ".....", ".....", ".....", "..#..", "....."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
}

ADVANCE = 6   # glyph cell width (5) + 1 pixel tracking, in font units
GLYPH_H = 7


def text_width(text, scale):
    """Pixel width of text at the given scale."""
    if not text:
        return 0
    return (len(text) * ADVANCE - 1) * scale


# ---------------------------------------------------------------------------
# Canvas: an RGB pixel buffer with small drawing helpers.
# ---------------------------------------------------------------------------
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = colour[0]
            self.px[i + 1] = colour[1]
            self.px[i + 2] = colour[2]

    def fill_rect(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        r, g, b = colour
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = r
                self.px[i + 1] = g
                self.px[i + 2] = b

    def border(self, x, y, w, h, colour, t=2):
        self.fill_rect(x, y, w, t, colour)
        self.fill_rect(x, y + h - t, w, t, colour)
        self.fill_rect(x, y, t, h, colour)
        self.fill_rect(x + w - t, y, t, h, colour)

    def hline(self, x, y, length, colour, t=1):
        self.fill_rect(x, y, length, t, colour)

    def vline(self, x, y, length, colour, t=1):
        self.fill_rect(x, y, t, length, colour)

    def line(self, x0, y0, x1, y1, colour):
        """Bresenham line."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, colour)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, colour, filled=True):
        """Midpoint circle; filled or outline."""
        x = 0
        y = r
        d = 1 - r
        while x <= y:
            if filled:
                self.fill_rect(cx - x, cy - y, 2 * x + 1, 1, colour)
                self.fill_rect(cx - x, cy + y, 2 * x + 1, 1, colour)
                self.fill_rect(cx - y, cy - x, 2 * y + 1, 1, colour)
                self.fill_rect(cx - y, cy + x, 2 * y + 1, 1, colour)
            else:
                for px, py in ((cx + x, cy + y), (cx - x, cy + y),
                               (cx + x, cy - y), (cx - x, cy - y),
                               (cx + y, cy + x), (cx - y, cy + x),
                               (cx + y, cy - x), (cx - y, cy - x)):
                    self.set(px, py, colour)
            if d < 0:
                d += 2 * x + 3
            else:
                d += 2 * (x - y) + 5
                y -= 1
            x += 1

    def ellipse(self, cx, cy, rx, ry, colour, filled=True):
        """Filled ellipse via horizontal scanlines (or outline)."""
        for dy in range(-ry, ry + 1):
            half = int(rx * (1 - (dy / ry) ** 2) ** 0.5) if ry else 0
            if filled:
                self.fill_rect(cx - half, cy + dy, 2 * half + 1, 1, colour)
            else:
                self.set(cx - half, cy + dy, colour)
                self.set(cx + half, cy + dy, colour)

    def polygon(self, points, colour):
        """Scanline fill for a simple polygon."""
        if len(points) < 3:
            return
        ys = [p[1] for p in points]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[j]), y, int(xs[j + 1]) - int(xs[j]) + 1, 1, colour)

    def text(self, x, y, s, scale, colour, align="left"):
        """Draw text with the bitmap font.  y is the top row."""
        s = s.upper()
        if align == "center":
            x -= text_width(s, scale) // 2
        elif align == "right":
            x -= text_width(s, scale)
        cx = x
        for ch in s:
            glyph = FONT.get(ch)
            if glyph is None:
                cx += ADVANCE * scale
                continue
            for row in range(GLYPH_H):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "#":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, colour)
            cx += ADVANCE * scale


# ---------------------------------------------------------------------------
# PNG encoder (RGB, 8-bit, no ancillary chunks -- fully deterministic).
# ---------------------------------------------------------------------------
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.px[y * stride:(y + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h,
                                       8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------------------
# The four picture scenes.  Each draws into (x, y, w, h).
# ---------------------------------------------------------------------------
def scene_mine(c, x, y, w, h):
    """Reko Diq: an open-pit copper mine in the desert hills."""
    c.fill_rect(x, y, w, h, (232, 220, 195))            # pale sky
    c.circle(x + w - 52, y + 34, 22, (240, 214, 130))   # sun
    # distant hills
    c.polygon([(x, y + 118), (x + 90, y + 52), (x + 180, y + 118)], (176, 138, 92))
    c.polygon([(x + 130, y + 118), (x + 250, y + 44), (x + 380, y + 118)], (158, 122, 80))
    c.polygon([(x + 330, y + 118), (x + 430, y + 60), (x + w, y + 118)], (176, 138, 92))
    # ground
    c.fill_rect(x, y + 118, w, h - 118, SAND)
    # terraced open pit, dug down from the right
    pit_x, pit_y, pit_w = x + w - 250, y + 118, 250
    steps = [(ROCK, 0), ((160, 106, 60), 16), ((181, 126, 72), 32),
             ((202, 143, 85), 48), ((222, 160, 96), 64)]
    for colour, dy in steps:
        c.polygon([(pit_x, pit_y + dy), (pit_x + pit_w, pit_y + dy),
                   (pit_x + pit_w - 26, pit_y + dy + 30),
                   (pit_x + 26, pit_y + dy + 30)], colour)
    # haul truck on the pit road
    tx, ty = x + 62, y + 168
    c.fill_rect(tx, ty, 74, 26, (232, 177, 60))         # truck body
    c.fill_rect(tx + 74, ty + 8, 26, 18, (240, 200, 90))  # cab
    c.fill_rect(tx + 80, ty + 12, 14, 8, (120, 170, 210))  # cab window
    c.circle(tx + 16, ty + 28, 8, (40, 40, 40))
    c.circle(tx + 58, ty + 28, 8, (40, 40, 40))
    c.circle(tx + 88, ty + 28, 6, (40, 40, 40))
    # warning sign
    sx, sy = x + 30, y + 196
    c.polygon([(sx, sy), (sx + 22, sy), (sx + 11, sy - 20)], (200, 60, 40))
    c.polygon([(sx + 3, sy - 2), (sx + 19, sy - 2), (sx + 11, sy - 16)], WHITE)
    c.fill_rect(sx + 10, sy - 13, 3, 8, (200, 60, 40))
    c.fill_rect(sx + 10, sy - 3, 3, 3, (200, 60, 40))


def scene_jet(c, x, y, w, h):
    """Strait of Hormuz: an F-16 over the sea, a parachute and a boat."""
    c.fill_rect(x, y, w, h, SKY)
    c.circle(x + 56, y + 30, 20, (255, 244, 200))       # sun
    c.fill_rect(x, y + 132, w, h - 132, SEA)            # sea
    # clouds
    for cx, cy in ((x + 300, y + 26), (x + 330, y + 34), (x + 360, y + 26),
                   (x + 120, y + 60), (x + 146, y + 66)):
        c.ellipse(cx, cy, 30, 9, WHITE)
    # F-16 silhouette, nose to the right, banking down
    jx, jy = x + 90, y + 78
    jet = (46, 46, 46)
    c.polygon([(jx, jy + 6), (jx + 150, jy), (jx + 168, jy + 6),
               (jx + 150, jy + 12), (jx, jy + 14)], jet)          # fuselage
    c.polygon([(jx + 62, jy + 8), (jx + 96, jy + 52), (jx + 112, jy + 52),
               (jx + 96, jy + 10)], jet)                           # near wing
    c.polygon([(jx + 66, jy + 6), (jx + 88, jy - 26), (jx + 100, jy - 26),
               (jx + 92, jy + 6)], jet)                            # far wing
    c.polygon([(jx + 6, jy + 8), (jx + 26, jy - 18), (jx + 38, jy - 18),
               (jx + 30, jy + 10)], jet)                           # tail fin
    c.polygon([(jx + 150, jy + 2), (jx + 168, jy + 6), (jx + 150, jy + 10)],
              (200, 90, 40))                                       # flame at tail
    # parachute canopy above the water
    px, py = x + 330, y + 118
    c.polygon([(px - 42, py), (px + 42, py), (px + 30, py - 26),
               (px - 30, py - 26)], (232, 120, 40))
    c.line(px - 42, py, px, py + 34, INK)
    c.line(px + 42, py, px, py + 34, INK)
    c.line(px - 30, py - 26, px, py + 34, INK)
    c.line(px + 30, py - 26, px, py + 34, INK)
    c.circle(px, py + 40, 5, INK)                                  # pilot
    # drone boat on the sea
    bx, by = x + 300, y + 196
    c.polygon([(bx, by), (bx + 84, by), (bx + 70, by + 14),
               (bx + 12, by + 14)], (90, 90, 90))                  # hull
    c.fill_rect(bx + 34, by - 16, 16, 16, (120, 120, 120))         # cabin
    c.line(bx + 42, by - 16, bx + 42, by - 34, INK)                # mast
    c.circle(bx + 42, by - 36, 3, (200, 60, 40))                   # beacon
    # waves
    for wx in (x + 20, x + 150, x + 400, x + 240):
        c.hline(wx, y + 158, 46, (255, 255, 255), 3)
        c.hline(wx + 12, y + 204, 46, (255, 255, 255), 3)


def scene_flag(c, x, y, w, h):
    """Fort Hood: the US flag over a clock set at 1 o'clock."""
    c.fill_rect(x, y, w, h, (214, 226, 236))            # pale sky
    c.fill_rect(x, y + 196, w, h - 196, (120, 128, 118))  # ground
    # flagpole
    c.fill_rect(x + 46, y + 18, 6, 190, (70, 70, 70))
    c.circle(x + 49, y + 16, 5, (232, 201, 106))
    # flag: 13 stripes, blue canton with star dots
    fx, fy, fw, fh = x + 52, y + 22, 240, 126
    stripe = fh // 13
    for i in range(13):
        colour = (178, 34, 52) if i % 2 == 0 else WHITE
        c.fill_rect(fx, fy + i * stripe, fw, stripe + 1, colour)
    canton_w, canton_h = fw * 2 // 5, stripe * 7
    c.fill_rect(fx, fy, canton_w, canton_h, (28, 48, 96))
    for row in range(4):
        for col in range(5):
            c.circle(fx + 12 + col * 18, fy + 10 + row * 12, 2, WHITE)
    # courthouse steps
    c.fill_rect(x + 52, y + 160, 240, 10, (160, 160, 156))
    c.fill_rect(x + 40, y + 170, 264, 10, (140, 140, 136))
    c.fill_rect(x + 28, y + 180, 288, 10, (120, 120, 116))
    # clock showing 1 o'clock, on the right
    cx, cy, r = x + 396, y + 92, 52
    c.circle(cx, cy, r, WHITE)
    c.circle(cx, cy, r, INK, filled=False)
    c.circle(cx, cy, r - 6, NAVY, filled=False)
    for k in range(12):
        a = math.pi * 2 * k / 12
        c.set(int(cx + (r - 12) * math.sin(a)), int(cy - (r - 12) * math.cos(a)), INK)
    c.line(cx, cy, cx + 20, cy - 30, INK)               # hour hand to 1
    c.line(cx, cy, cx, cy - 38, INK)                    # minute hand to 12
    c.circle(cx, cy, 4, (178, 34, 52))


def scene_rocket(c, x, y, w, h):
    """Vandenberg: a Falcon 9 lifting off into a starry sky."""
    c.fill_rect(x, y, w, h, NIGHT)
    # stars (fixed positions -- deterministic)
    stars = [(28, 24), (90, 60), (150, 18), (210, 44), (300, 20), (360, 70),
             (420, 26), (440, 110), (380, 140), (60, 120), (120, 150),
             (250, 90), (330, 120), (40, 180), (450, 180)]
    for sx, sy in stars:
        c.set(x + sx, y + sy, WHITE)
        c.set(x + sx + 1, y + sy, WHITE)
    # moon
    c.circle(x + 420, y + 44, 18, (240, 238, 220))
    c.circle(x + 414, y + 40, 4, (210, 208, 190))
    c.circle(x + 426, y + 50, 3, (210, 208, 190))
    # ground
    c.fill_rect(x, y + 196, w, h - 196, (30, 34, 40))
    # launch tower
    c.fill_rect(x + 150, y + 84, 10, 112, (90, 90, 90))
    c.fill_rect(x + 150, y + 96, 34, 6, (90, 90, 90))
    c.fill_rect(x + 150, y + 130, 34, 6, (90, 90, 90))
    # rocket body
    rx = x + 220
    c.polygon([(rx + 12, y + 30), (rx + 30, y + 30), (rx + 30, y + 150),
               (rx + 12, y + 150)], WHITE)              # body
    c.polygon([(rx + 12, y + 30), (rx + 30, y + 30), (rx + 21, y + 6)],
              (178, 34, 52))                            # nose cone
    c.polygon([(rx + 12, y + 150), (rx, y + 178), (rx + 12, y + 158)],
              (178, 34, 52))                            # left fin
    c.polygon([(rx + 30, y + 150), (rx + 42, y + 178), (rx + 30, y + 158)],
              (178, 34, 52))                            # right fin
    c.circle(rx + 21, y + 58, 7, (120, 170, 210))       # window
    c.fill_rect(rx + 12, y + 118, 18, 6, (28, 48, 96))  # band
    # flame
    c.polygon([(rx + 12, y + 152), (rx + 30, y + 152), (rx + 21, y + 196)],
              (240, 140, 40))
    c.polygon([(rx + 15, y + 152), (rx + 27, y + 152), (rx + 21, y + 182)],
              (255, 220, 80))
    # smoke clouds
    for sx, sy, sr in ((x + 150, y + 196, 16), (x + 200, y + 202, 16),
                       (x + 260, y + 200, 18), (x + 310, y + 204, 14),
                       (x + 110, y + 202, 14)):
        c.circle(sx, sy, sr, (200, 200, 200))


# ---------------------------------------------------------------------------
# Page layout.
# ---------------------------------------------------------------------------
PANELS = [
    {
        "key": "pakistan",
        "kicker": "PAKISTAN",
        "scene": scene_mine,
        "head": ["HOSTAGES SEIZED", "AT COPPER MINE"],
        "sub": ["Militants storm Barrick camp",
                "at Reko Diq; rescue under way"],
    },
    {
        "key": "mideast",
        "kicker": "MIDDLE EAST",
        "scene": scene_jet,
        "head": ["US F-16 DOWN", "OFF IRAN"],
        "sub": ["Pilot rescued by drone boat",
                "in Strait of Hormuz; cause unclear"],
    },
    {
        "key": "us",
        "kicker": "UNITED STATES",
        "scene": scene_flag,
        "head": ["FIRING SQUAD", "AT FORT HOOD"],
        "sub": ["First Army execution since 1961",
                "set for 1 PM today"],
    },
    {
        "key": "space",
        "kicker": "SPACE",
        "scene": scene_rocket,
        "head": ["SPY SATELLITES", "SET TO LAUNCH"],
        "sub": ["SpaceX Falcon 9 to lift NROL-132",
                "from Vandenberg, California"],
    },
]


def draw_panel(c, px, py, panel):
    pw, ph = 496, 400
    c.fill_rect(px, py, pw, ph, WHITE)
    c.border(px, py, pw, ph, NAVY, 2)
    # kicker bar
    colour = KICKERS[panel["key"]]
    c.fill_rect(px + 2, py + 2, pw - 4, 36, colour)
    c.text(px + 16, py + 13, panel["kicker"], 2, WHITE)
    # scene
    sx, sy, sw, sh = px + 2, py + 38, pw - 4, 220
    panel["scene"](c, sx, sy, sw, sh)
    c.hline(sx, sy + sh, sw, NAVY, 2)
    # headlines
    hy = sy + sh + 14
    for i, line in enumerate(panel["head"]):
        c.text(px + 16, hy + i * 36, line, 4, INK)
    # sub-headlines
    sy2 = hy + len(panel["head"]) * 36 + 8
    for i, line in enumerate(panel["sub"]):
        c.text(px + 16, sy2 + i * 20, line, 2, GREY)


def draw_header(c):
    c.fill_rect(0, 0, W, 146, NAVY)
    # small globe, left of the title
    gx, gy, gr = 62, 73, 40
    c.circle(gx, gy, gr, PAPER, filled=False)
    c.ellipse(gx, gy, gr, gr // 2, PAPER, filled=False)
    c.ellipse(gx, gy, gr // 2, gr, PAPER, filled=False)
    c.vline(gx, gy - gr, 2 * gr, PAPER, 2)
    # title and date
    c.text(W // 2, 24, "THE WORLD TODAY", 6, WHITE, align="center")
    c.text(W // 2, 92, "SATURDAY 5 DECEMBER 2026", 3, GOLD, align="center")
    c.fill_rect(0, 146, W, 6, GOLD)


def draw_footer(c):
    c.text(W // 2, 994, "SOURCES: REUTERS - CNN - AP - USA TODAY - VC STAR - SPACE LAUNCH NOW",
           2, GREY, align="center")


def build():
    c = Canvas(W, H, PAPER)
    draw_header(c)
    positions = [(8, 164), (520, 164), (8, 580), (520, 580)]
    for pos, panel in zip(positions, PANELS):
        draw_panel(c, pos[0], pos[1], panel)
    draw_footer(c)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(build(), path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
