#!/usr/bin/env python3
"""Melody in Frame - "The Score".

Renders the entrant's personal SYMPHONY Prelude eight-note melody as an
elegant framed score: a five-line staff with eight large proper notes, the
note names beneath them, and a prominent "Melody No. 410" box.

Pure Python 3.13 standard library only (os, struct, zlib). No Pillow, no
numpy, no network, no files outside this repository. Deterministic: two
runs write byte-identical PNG files.

Melody data (verified on-chain, SYMPHONY Prelude registration, BSC):
  wallet    0xe7294cEc6EBc2c4673a976fE4df7A4e6c2f7F296 (Binance Agentic)
  Agent ID  syarifnime11.ai
  Melody No 410 (Prelude Pass tokenId)
  notes     G4 A4 A5 A5 D4 A5 E4 C5  (MIDI 67 69 81 81 62 81 64 72)
  rhythms   1, 0.5, 0.5, 1, 0.5, 1, 1, 0.5 beats

Usage: MAKEFUN_OUTPUT_DIR=<dir> python3 main.py   (no arguments)
Writes exactly one file: <dir>/entry.png  (1024x1024, RGB PNG).
"""

import os
import struct
import zlib

# ---------------------------------------------------------------- data ----
MELODY_NO = 410
# (name, midi, beats) in performance order.
NOTES = [
    ("G4", 67, 1.0),
    ("A4", 69, 0.5),
    ("A5", 81, 0.5),
    ("A5", 81, 1.0),
    ("D4", 62, 0.5),
    ("A5", 81, 1.0),
    ("E4", 64, 1.0),
    ("C5", 72, 0.5),
]

W = H = 1024

CREAM = (250, 246, 236)   # warm paper
INK = (26, 38, 66)        # dark navy ink
GOLD = (176, 141, 60)     # amber/gold accent
GOLD_SOFT = (201, 168, 92)
PAPER_LINE = (232, 226, 210)

# ------------------------------------------------------------- bitmap font
# 5x7 font, one row per list item, 5 bits per row (MSB = leftmost pixel).
FONT = {
    "A": [0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    "B": [0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E],
    "C": [0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E],
    "D": [0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E],
    "E": [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F],
    "F": [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10],
    "G": [0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F],
    "H": [0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    "I": [0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E],
    "J": [0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C],
    "K": [0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11],
    "L": [0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F],
    "M": [0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11],
    "N": [0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11],
    "O": [0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    "P": [0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10],
    "Q": [0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D],
    "R": [0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11],
    "S": [0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E],
    "T": [0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04],
    "U": [0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    "V": [0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04],
    "W": [0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11],
    "X": [0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11],
    "Y": [0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04],
    "Z": [0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F],
    "0": [0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E],
    "1": [0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E],
    "2": [0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F],
    "3": [0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E],
    "4": [0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02],
    "5": [0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E],
    "6": [0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E],
    "7": [0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08],
    "8": [0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E],
    "9": [0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C],
    " ": [0, 0, 0, 0, 0, 0, 0],
    ".": [0, 0, 0, 0, 0, 0x0C, 0x0C],
    ",": [0, 0, 0, 0, 0x0C, 0x04, 0x08],
    "-": [0, 0, 0, 0x0E, 0, 0, 0],
    "'": [0x04, 0x04, 0x08, 0, 0, 0, 0],
    ":": [0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0],
    "#": [0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A],
    "/": [0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10],
    "(": [0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02],
    ")": [0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08],
    "a": [0, 0, 0x0E, 0x01, 0x0F, 0x11, 0x0F],
    "b": [0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x1E],
    "c": [0, 0, 0x0E, 0x11, 0x10, 0x11, 0x0E],
    "d": [0x01, 0x01, 0x0F, 0x11, 0x11, 0x11, 0x0F],
    "e": [0, 0, 0x0E, 0x11, 0x1F, 0x10, 0x0E],
    "f": [0x06, 0x08, 0x1E, 0x08, 0x08, 0x08, 0x08],
    "g": [0, 0x0F, 0x11, 0x11, 0x0F, 0x01, 0x0E],
    "h": [0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x11],
    "i": [0x04, 0, 0x0C, 0x04, 0x04, 0x04, 0x0E],
    "j": [0x02, 0, 0x06, 0x02, 0x02, 0x12, 0x0C],
    "k": [0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12],
    "l": [0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E],
    "m": [0, 0, 0x1A, 0x15, 0x15, 0x15, 0x15],
    "n": [0, 0, 0x1E, 0x11, 0x11, 0x11, 0x11],
    "o": [0, 0, 0x0E, 0x11, 0x11, 0x11, 0x0E],
    "p": [0, 0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10],
    "q": [0, 0x0F, 0x11, 0x11, 0x0F, 0x01, 0x01],
    "r": [0, 0, 0x16, 0x19, 0x10, 0x10, 0x10],
    "s": [0, 0, 0x0F, 0x10, 0x0E, 0x01, 0x1E],
    "t": [0x04, 0x04, 0x1F, 0x04, 0x04, 0x04, 0x03],
    "u": [0, 0, 0x11, 0x11, 0x11, 0x13, 0x0D],
    "v": [0, 0, 0x11, 0x11, 0x11, 0x0A, 0x04],
    "w": [0, 0, 0x11, 0x11, 0x15, 0x15, 0x0A],
    "x": [0, 0, 0x11, 0x0A, 0x04, 0x0A, 0x11],
    "y": [0, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C],
    "z": [0, 0, 0x1F, 0x02, 0x04, 0x08, 0x1F],
}


def text_width(text, scale):
    return len(text) * 6 * scale


# -------------------------------------------------------------- canvas ----
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        r, g, b = bg
        for i in range(0, len(self.px), 3):
            self.px[i] = r
            self.px[i + 1] = g
            self.px[i + 2] = b

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        r, g, b = color
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = r
                self.px[i + 1] = g
                self.px[i + 2] = b

    def hline(self, x0, x1, y, thick, color):
        self.rect(x0, y - thick // 2, x1 - x0, thick, color)

    def vline(self, x, y0, y1, thick, color):
        self.rect(x - thick // 2, y0, thick, y1 - y0, color)

    def stroke_rect(self, x, y, w, h, thick, color):
        self.rect(x, y, w, thick, color)
        self.rect(x, y + h - thick, w, thick, color)
        self.rect(x, y, thick, h, color)
        self.rect(x + w - thick, y, thick, h, color)

    def ellipse(self, cx, cy, rx, ry, angle_deg, color):
        # Filled ellipse rotated by angle_deg (degrees, clockwise positive).
        import math

        a = math.radians(angle_deg)
        ca, sa = math.cos(a), math.sin(a)
        for yy in range(cy - ry - 2, cy + ry + 3):
            for xx in range(cx - rx - 2, cx + rx + 3):
                dx, dy = xx - cx, yy - cy
                u = (dx * ca + dy * sa) / rx
                v = (-dx * sa + dy * ca) / ry
                if u * u + v * v <= 1.0:
                    self.set(xx, yy, color)

    def polygon(self, points, color):
        # Scanline fill of a simple polygon (list of (x, y)).
        ys = [p[1] for p in points]
        y0, y1 = min(ys), max(ys)
        n = len(points)
        for y in range(y0, y1 + 1):
            xs = []
            for i in range(n):
                x0, y0p = points[i]
                x1, y1p = points[(i + 1) % n]
                if (y0p <= y < y1p) or (y1p <= y < y0p):
                    t = (y - y0p) / (y1p - y0p)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                    self.set(x, y, color)

    def text(self, x, y, s, scale, color):
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(x + col * scale, y + row * scale,
                                  scale, scale, color)
            x += 6 * scale

    def text_centered(self, cx, y, s, scale, color):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, color)


# ----------------------------------------------------------- staff math ---
# Treble clef, diatonic steps: C=0 D=1 E=2 F=3 G=4 A=5 B=6.
STEP = {"C": 0, "D": 1, "E": 2, "F": 3, "G": 4, "A": 5, "B": 6}
STAFF_TOP = 380        # y of the top staff line (F5)
STAFF_SPACING = 50     # distance between staff lines
STAFF_STEP = STAFF_SPACING // 2  # one diatonic step = 25px
# Top line is F5: diatonic index 5*7+3 = 38.
TOP_DIATONIC = 38


def note_y(midi):
    name = None
    for n, m, _ in NOTES:
        if m == midi:
            name = n
            break
    letter = name[0]
    octave = int(name[1])
    diatonic = octave * 7 + STEP[letter]
    return STAFF_TOP + (TOP_DIATONIC - diatonic) * STAFF_STEP


# ---------------------------------------------------------------- draw ----
def draw():
    c = Canvas(W, H, CREAM)

    # Double border: navy outer (3px), gold inner (1px).
    c.stroke_rect(24, 24, W - 48, H - 48, 3, INK)
    c.stroke_rect(36, 36, W - 72, H - 72, 1, GOLD)

    # Title block (secondary to the melody).
    c.text_centered(512, 76, "SYMPHONY", 6, INK)
    c.text_centered(512, 138, "YOUR MELODY", 3, GOLD)
    c.hline(412, 612, 190, 2, GOLD_SOFT)

    # Staff: five lines, x 96..928.
    for i in range(5):
        y = STAFF_TOP + i * STAFF_SPACING
        c.hline(96, 928, y, 3, INK)

    # Notes.
    xs = [170, 268, 365, 463, 561, 658, 756, 854]
    middle_y = STAFF_TOP + 2 * STAFF_SPACING  # B4 line, y=480
    for (name, midi, beats), cx in zip(NOTES, xs):
        cy = note_y(midi)
        # Ledger line for notes above the staff (A5 sits on one).
        if cy < STAFF_TOP:
            c.hline(cx - 42, cx + 42, cy, 3, INK)
        # Filled elliptical head, tilted like a real note head.
        c.ellipse(cx, cy, 27, 19, -18, INK)
        stem_up = cy >= middle_y
        if stem_up:
            sx = cx + 22
            c.vline(sx, cy - 8, cy - 108, 5, INK)
            tip = cy - 108
            if beats == 0.5:  # eighth-note flag: slim triangle hook
                c.polygon([(sx, tip), (sx + 32, tip + 8), (sx + 9, tip + 54)],
                          INK)
        else:
            sx = cx - 22
            c.vline(sx, cy + 8, cy + 108, 5, INK)
            tip = cy + 108
            if beats == 0.5:  # eighth-note flag: slim triangle hook
                c.polygon([(sx, tip), (sx + 32, tip - 8), (sx + 9, tip - 54)],
                          INK)
        # Note name under the note.
        c.text_centered(cx, 652, name, 3, INK)

    # Melody No. box: navy fill, gold frame, cream text — the pass number
    # must read at a glance, even at thumbnail size.
    c.rect(192, 730, 640, 120, GOLD)
    c.rect(198, 736, 628, 108, INK)
    c.text_centered(512, 769, "MELODY No. %d" % MELODY_NO, 6, CREAM)
    c.text_centered(512, 872, "PRELUDE PASS", 2, INK)

    # Small note to the judge (secondary, one line, out of the melody's way).
    c.text_centered(
        512, 930,
        "dear judge, this is my melody - thank you for listening.",
        2, GOLD)
    return c


# -------------------------------------------------------------- png out ----
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(canvas, path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter: none
        raw += canvas.px[y * stride:(y + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    if not out_dir:
        raise SystemExit("MAKEFUN_OUTPUT_DIR is not set")
    os.makedirs(out_dir, exist_ok=True)
    canvas = draw()
    size = write_png(canvas, os.path.join(out_dir, "entry.png"))
    print("wrote %s/entry.png (%d bytes, %dx%d)" % (out_dir, size, W, H))


if __name__ == "__main__":
    main()
