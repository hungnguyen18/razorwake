import math
import struct
import zlib
from pathlib import Path


W, H = 256, 128
CELL = 16

PAL = {
    "clear": (0, 0, 0, 0),
    "true_white": (255, 255, 255, 255),
    "black": (0, 0, 0, 255),
    "dark_blue": (29, 43, 83, 255),
    "dark_purple": (126, 37, 83, 255),
    "dark_green": (0, 135, 81, 255),
    "brown": (171, 82, 54, 255),
    "dark_gray": (95, 87, 79, 255),
    "light_gray": (194, 195, 199, 255),
    "white": (255, 241, 232, 255),
    "red": (255, 0, 77, 255),
    "orange": (255, 163, 0, 255),
    "yellow": (255, 236, 39, 255),
    "green": (0, 228, 54, 255),
    "blue": (41, 173, 255, 255),
    "indigo": (131, 118, 156, 255),
    "pink": (255, 119, 168, 255),
    "peach": (255, 204, 170, 255),
}

pixels = [[PAL["clear"] for _ in range(W)] for _ in range(H)]


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        pixels[y][x] = PAL[color] if isinstance(color, str) else color


def rect(x, y, w, h, color):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            put(xx, yy, color)


def outline(x, y, w, h, color):
    for xx in range(x, x + w):
        put(xx, y, color)
        put(xx, y + h - 1, color)
    for yy in range(y, y + h):
        put(x, yy, color)
        put(x + w - 1, yy, color)


def line(x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = err * 2
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def cell(index):
    index -= 1
    return (index % 16) * CELL, (index // 16) * CELL


def plus(cx, cy, color):
    line(cx - 4, cy, cx + 4, cy, color)
    line(cx, cy - 4, cx, cy + 4, color)


def diamond(cx, cy, r, color):
    line(cx, cy - r, cx + r, cy, color)
    line(cx + r, cy, cx, cy + r, color)
    line(cx, cy + r, cx - r, cy, color)
    line(cx - r, cy, cx, cy - r, color)


def sprite_player(index, accent="blue"):
    x, y = cell(index)
    rect(x + 5, y + 2, 6, 2, "white")
    rect(x + 4, y + 4, 8, 9, accent)
    rect(x + 6, y + 6, 4, 5, "blue")
    rect(x + 3, y + 12, 10, 2, "true_white")
    outline(x + 3, y + 3, 10, 11, "true_white")
    put(x + 6, y + 7, "white")
    put(x + 9, y + 7, "white")
    line(x + 5, y + 10, x + 10, y + 10, "white")


def sprite_grunt(index, wounded=False):
    x, y = cell(index)
    body = "red" if wounded else "orange"
    horn = "red" if wounded else "yellow"
    rect(x + 3, y + 5, 10, 7, body)
    rect(x + 4, y + 10, 8, 3, "brown")
    outline(x + 2, y + 4, 12, 9, horn)
    line(x + 3, y + 5, x + 1, y + 1, horn)
    line(x + 12, y + 5, x + 15, y + 1, horn)
    rect(x + 5, y + 7, 2, 2, "black")
    rect(x + 10, y + 7, 2, 2, "black")
    line(x + 5, y + 12, x + 11, y + 12, "red")
    if wounded:
        line(x + 4, y + 3, x + 12, y + 13, "red")


def sprite_pyro(index):
    x, y = cell(index)
    rect(x + 5, y + 7, 6, 6, "dark_purple")
    outline(x + 4, y + 6, 8, 8, "orange")
    line(x + 8, y + 1, x + 4, y + 7, "yellow")
    line(x + 8, y + 1, x + 12, y + 7, "orange")
    rect(x + 6, y + 5, 5, 4, "red")
    put(x + 6, y + 10, "black")
    put(x + 10, y + 10, "black")
    line(x + 12, y + 8, x + 15, y + 5, "yellow")
    put(x + 15, y + 5, "red")


def sprite_floor(index, alt=False):
    x, y = cell(index)
    rect(x, y, 16, 16, "dark_blue" if not alt else "black")
    rect(x + 1, y + 1, 14, 14, "dark_purple" if alt else "dark_blue")
    put(x + 3, y + 4, "dark_gray")
    put(x + 11, y + 10, "dark_gray")


def sprite_wall(index, cracked=False):
    x, y = cell(index)
    rect(x, y, 16, 16, "brown")
    outline(x, y, 16, 16, "dark_gray")
    line(x + 2, y + 4, x + 13, y + 4, "peach")
    line(x + 2, y + 9, x + 13, y + 9, "dark_purple")
    line(x + 7, y + 1, x + 7, y + 14, "dark_gray")
    if cracked:
        line(x + 9, y + 2, x + 6, y + 7, "black")
        line(x + 6, y + 7, x + 11, y + 12, "black")


def method_strike(index):
    x, y = cell(index)
    line(x + 13, y + 1, x + 3, y + 13, "true_white")
    line(x + 12, y + 1, x + 2, y + 13, "red")
    rect(x + 8, y + 9, 5, 2, "light_gray")
    line(x + 5, y + 11, x + 10, y + 15, "dark_gray")


def method_burn(index):
    x, y = cell(index)
    line(x + 8, y + 2, x + 4, y + 10, "yellow")
    line(x + 8, y + 2, x + 12, y + 10, "orange")
    rect(x + 5, y + 9, 7, 5, "red")
    rect(x + 7, y + 8, 3, 5, "yellow")


def method_freeze(index):
    x, y = cell(index)
    diamond(x + 8, y + 8, 7, "blue")
    diamond(x + 8, y + 8, 4, "white")
    plus(x + 8, y + 8, "blue")


def method_shove(index):
    x, y = cell(index)
    rect(x + 1, y + 9, 7, 4, "brown")
    rect(x + 2, y + 7, 5, 3, "orange")
    line(x + 5, y + 6, x + 14, y + 6, "green")
    line(x + 14, y + 6, x + 10, y + 2, "yellow")
    line(x + 14, y + 6, x + 10, y + 10, "yellow")


def method_drain(index):
    x, y = cell(index)
    line(x + 8, y + 2, x + 4, y + 9, "pink")
    line(x + 8, y + 2, x + 12, y + 9, "red")
    rect(x + 5, y + 9, 7, 4, "dark_purple")
    put(x + 8, y + 12, "pink")


def method_crush(index):
    x, y = cell(index)
    rect(x + 4, y + 3, 8, 6, "dark_gray")
    outline(x + 3, y + 2, 10, 8, "light_gray")
    rect(x + 7, y + 9, 2, 5, "brown")
    line(x + 3, y + 14, x + 13, y + 14, "white")


def fx_slash(index):
    x, y = cell(index)
    line(x + 14, y + 1, x + 2, y + 14, "white")
    line(x + 13, y + 1, x + 1, y + 14, "red")
    line(x + 10, y + 2, x + 15, y + 6, "pink")


def fx_telegraph(index):
    x, y = cell(index)
    outline(x + 1, y + 1, 14, 14, "red")
    line(x + 3, y + 3, x + 12, y + 12, "red")
    line(x + 12, y + 3, x + 3, y + 12, "red")
    plus(x + 8, y + 8, "yellow")


def fx_impact(index, color="yellow"):
    x, y = cell(index)
    plus(x + 8, y + 8, color)
    line(x + 2, y + 2, x + 5, y + 5, "white")
    line(x + 14, y + 2, x + 11, y + 5, "white")
    line(x + 2, y + 14, x + 5, y + 11, "white")
    line(x + 14, y + 14, x + 11, y + 11, "white")


def target(index, color):
    x, y = cell(index)
    outline(x + 1, y + 1, 14, 14, color)
    line(x + 5, y + 8, x + 11, y + 8, color)
    line(x + 8, y + 5, x + 8, y + 11, color)


def card_icon(index, method_fn):
    x, y = cell(index)
    rect(x + 2, y + 1, 12, 14, "black")
    outline(x + 2, y + 1, 12, 14, "light_gray")
    method_fn(index)


sprite_player(1)
sprite_grunt(2)
sprite_pyro(3)
fx_impact(4, "green")
sprite_floor(5)
sprite_wall(6)
target(7, "red")
target(8, "yellow")
method_strike(9)
method_burn(10)
method_freeze(11)
method_shove(12)
method_drain(13)
method_crush(14)
fx_impact(15, "yellow")
fx_impact(16, "red")
rect(*cell(17), 16, 16, "clear"); x, y = cell(17); rect(x + 3, y + 1, 10, 14, "dark_purple"); outline(x + 3, y + 1, 10, 14, "light_gray")
x, y = cell(18); plus(x + 8, y + 8, "green"); line(x + 4, y + 4, x + 12, y + 12, "yellow"); line(x + 12, y + 4, x + 4, y + 12, "white")
x, y = cell(19); rect(x + 3, y + 2, 10, 12, "dark_gray"); outline(x + 3, y + 2, 10, 12, "indigo"); rect(x + 7, y + 5, 3, 2, "white"); rect(x + 9, y + 7, 2, 2, "white"); put(x + 8, y + 11, "white")
target(20, "green")
sprite_player(21, "indigo")
sprite_grunt(22, True)
sprite_wall(23, True)
sprite_floor(24, True)
fx_slash(25)
fx_impact(26, "green")
x, y = cell(27); line(x + 2, y + 8, x + 14, y + 8, "green"); line(x + 10, y + 4, x + 14, y + 8, "yellow"); line(x + 10, y + 12, x + 14, y + 8, "yellow")
x, y = cell(28); diamond(x + 8, y + 8, 7, "yellow"); plus(x + 8, y + 8, "white")
card_icon(29, method_strike)
card_icon(30, method_shove)
card_icon(31, method_burn)
card_icon(32, method_freeze)
x, y = cell(33); rect(x + 5, y + 4, 6, 8, "blue"); outline(x + 4, y + 3, 8, 10, "true_white"); rect(x + 7, y + 1, 2, 3, "white")
x, y = cell(34); rect(x + 5, y + 5, 8, 6, "orange"); outline(x + 4, y + 4, 10, 8, "yellow"); rect(x + 6, y + 10, 6, 3, "red")
x, y = cell(35); rect(x + 4, y + 4, 8, 8, "dark_gray"); outline(x + 3, y + 3, 10, 10, "light_gray"); plus(x + 8, y + 8, "green")
x, y = cell(36); rect(x + 6, y + 2, 4, 12, "yellow"); line(x + 9, y + 2, x + 5, y + 8, "white"); line(x + 5, y + 8, x + 10, y + 8, "orange"); line(x + 10, y + 8, x + 6, y + 14, "white")
x, y = cell(37); rect(x + 4, y + 5, 3, 3, "red"); rect(x + 9, y + 5, 3, 3, "red"); rect(x + 3, y + 7, 10, 4, "red"); line(x + 4, y + 11, x + 8, y + 15, "pink"); line(x + 12, y + 11, x + 8, y + 15, "pink")
fx_telegraph(38)


def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


raw = b"".join(b"\x00" + b"".join(bytes(pixels[y][x]) for x in range(W)) for y in range(H))
png = (
    b"\x89PNG\r\n\x1a\n"
    + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 6, 0, 0, 0))
    + chunk(b"IDAT", zlib.compress(raw, 9))
    + chunk(b"IEND", b"")
)

Path(__file__).resolve().parents[1].joinpath("sprites.png").write_bytes(png)
print(f"wrote sprites.png {W}x{H} ({len(png)} bytes)")
