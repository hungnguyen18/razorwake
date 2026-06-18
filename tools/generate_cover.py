#!/usr/bin/env python3
"""Generate the itch.io cover for Razorwake — zero dependency (struct + zlib).

Draws the game's own visual language at 630x500 (itch cover size): dark arena
with a faint grid, the green player mid-slash (yellow crescent), the three enemy
shapes, yellow mark rings, a dash trail, and a chunky pixel-font title.

    python3 tools/generate_cover.py   # writes export/razorwake-cover.png
"""
import math
import struct
import zlib
from pathlib import Path

W, H = 630, 500

# Pico-8 palette (matches the in-game atlas) + two dark tones for the backdrop.
C = {
    "bg": (8, 10, 22, 255),
    "grid": (20, 28, 56, 255),
    "panel": (16, 18, 38, 255),
    "black": (0, 0, 0, 255),
    "dark_gray": (95, 87, 79, 255),
    "light_gray": (194, 195, 199, 255),
    "white": (255, 241, 232, 255),
    "true_white": (255, 255, 255, 255),
    "red": (255, 0, 77, 255),
    "orange": (255, 163, 0, 255),
    "yellow": (255, 236, 39, 255),
    "green": (0, 228, 54, 255),
    "blue": (41, 173, 255, 255),
    "pink": (255, 119, 168, 255),
    "peach": (255, 204, 170, 255),
}

px = [[C["bg"] for _ in range(W)] for _ in range(H)]


def col(c):
    return C[c] if isinstance(c, str) else c


def put(x, y, c):
    x, y = int(x), int(y)
    if 0 <= x < W and 0 <= y < H:
        px[y][x] = col(c)


def rect_fill(x, y, w, h, c):
    for yy in range(int(y), int(y + h)):
        for xx in range(int(x), int(x + w)):
            put(xx, yy, c)


def rect(x, y, w, h, c, t=1):
    for i in range(t):
        for xx in range(int(x), int(x + w)):
            put(xx, y + i, c); put(xx, y + h - 1 - i, c)
        for yy in range(int(y), int(y + h)):
            put(x + i, yy, c); put(x + w - 1 - i, yy, c)


def disc(cx, cy, r, c):
    for yy in range(int(cy - r), int(cy + r + 1)):
        for xx in range(int(cx - r), int(cx + r + 1)):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                put(xx, yy, c)


def ring(cx, cy, r, c, t=2):
    for yy in range(int(cy - r - t), int(cy + r + t + 1)):
        for xx in range(int(cx - r - t), int(cx + r + t + 1)):
            d = math.hypot(xx - cx, yy - cy)
            if r - t <= d <= r + t:
                put(xx, yy, c)


def line(x0, y0, x1, y1, c, t=1):
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        for ox in range(-(t // 2), t // 2 + 1):
            for oy in range(-(t // 2), t // 2 + 1):
                put(x0 + ox, y0 + oy, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy; x0 += sx
        if e2 < dx:
            err += dx; y0 += sy


def tri_fill(p1, p2, p3, c):
    xs = [p1[0], p2[0], p3[0]]; ys = [p1[1], p2[1], p3[1]]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        for x in range(int(min(xs)), int(max(xs)) + 1):
            d1 = (x - p2[0]) * (p1[1] - p2[1]) - (p1[0] - p2[0]) * (y - p2[1])
            d2 = (x - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (y - p3[1])
            d3 = (x - p1[0]) * (p3[1] - p1[1]) - (p3[0] - p1[0]) * (y - p1[1])
            if not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0)):
                put(x, y, c)


def crescent(cx, cy, base_ang, half, r_out, r_in, c_fill, c_edge):
    """A swept blade arc, like the in-game slash."""
    steps = 60
    for i in range(steps):
        a = base_ang - half + (2 * half) * (i / steps)
        ox, oy = cx + math.cos(a) * r_out, cy + math.sin(a) * r_out
        ix, iy = cx + math.cos(a) * r_in, cy + math.sin(a) * r_in
        line(ix, iy, ox, oy, c_fill, 2)
    # bright leading edge
    a = base_ang + half
    line(cx + math.cos(a) * r_in, cy + math.sin(a) * r_in,
         cx + math.cos(a) * (r_out + 4), cy + math.sin(a) * (r_out + 4), c_edge, 3)


# 5x7 chunky pixel font (only the glyphs the cover needs).
FONT = {
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "W": ["10001", "10001", "10001", "10001", "10101", "11011", "10001"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "·": ["000", "000", "000", "010", "000", "000", "000"],
    " ": ["00", "00", "00", "00", "00", "00", "00"],
}


def text(s, x, y, scale, c, shadow=None):
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[" "])
        gw = len(g[0])
        if shadow:
            _glyph(g, cx + scale, y + scale, scale, shadow)
        _glyph(g, cx, y, scale, c)
        cx += (gw + 1) * scale
    return cx


def _glyph(g, x, y, scale, c):
    for r, rowbits in enumerate(g):
        for col_i, bit in enumerate(rowbits):
            if bit == "1":
                rect_fill(x + col_i * scale, y + r * scale, scale, scale, c)


def text_width(s, scale):
    w = 0
    for ch in s:
        w += (len(FONT.get(ch, FONT[" "])[0]) + 1) * scale
    return w


# ---- compose -------------------------------------------------------------

# Clean dark background — no grid. A single subtle vignette frame.
rect(14, 14, W - 28, H - 28, "panel", 2)

# --- title ---
title = "RAZORWAKE"
ts = 9
text(title, (W - text_width(title, ts)) // 2, 70, ts, "yellow", shadow="black")

# tagline
tag = "DASH · MARK · CASH OUT"
tgs = 4
text(tag, (W - text_width(tag, tgs)) // 2, 164, tgs, "light_gray")

# --- single focal: the player mid-slash, centered ---
pcx, pcy = W // 2, 330

# one big crescent blade behind the player (the hero shape)
crescent(pcx, pcy, base_ang=-0.30, half=1.05, r_out=140, r_in=70,
         c_fill="peach", c_edge="yellow")

# player: green disc, clean white outline
ring(pcx, pcy, 26, "true_white", 2)
disc(pcx, pcy, 24, "green")
disc(pcx, pcy, 13, "white")
# facing nub in the slash direction
line(pcx, pcy, pcx + 30, pcy - 10, "white", 3)


def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


raw = b"".join(b"\x00" + b"".join(bytes(px[y][x]) for x in range(W)) for y in range(H))
png = (
    b"\x89PNG\r\n\x1a\n"
    + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 6, 0, 0, 0))
    + chunk(b"IDAT", zlib.compress(raw, 9))
    + chunk(b"IEND", b"")
)
out = Path(__file__).resolve().parents[1] / "export" / "razorwake-cover.png"
out.parent.mkdir(exist_ok=True)
out.write_bytes(png)
print(f"wrote {out} {W}x{H} ({len(png)} bytes)")
