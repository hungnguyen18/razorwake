"""Razorwake atlas generator — pure-Python (struct + zlib), zero deps.

Produces <project>/sprites.png and is the source of truth for
data/razorwake_sprites.json (name -> 1-based sprite index).

Technique mirrors tools/generate_lathe_atlas.py: a PICO-8 palette dict +
put/rect/outline/line primitives painting into a pixel grid, then a hand-rolled
PNG (IHDR/IDAT/IEND chunks, zlib-compressed RGBA8) written at the end.

Layout: 16x16 cells, 16 columns. Index is 1-based, row-major:
  index 1 = cell (col 0, row 0), index 17 = cell (col 0, row 1), etc.

Razorwake entities are drawn CENTERED in code (gfx.spr draws the cell top-left,
so draw_* offsets by -8). Sprites are designed as compact 12-14px silhouettes
inside the 16x16 cell with a 1px dark outline, readable at native 320x180.
"""

import struct
import zlib
from pathlib import Path


W, H = 256, 128          # 16 cols x 8 rows of 16px cells
CELL = 16

# PICO-8 16-color palette (identical to the LATHE tool) + a clear/alpha entry.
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


def disc(cx, cy, r, color):
    """Filled circle (simple radius test)."""
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                put(xx, yy, color)


def ring(cx, cy, r, color):
    """1px circle outline."""
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d = (xx - cx) ** 2 + (yy - cy) ** 2
            if (r - 0.5) ** 2 <= d <= (r + 0.5) ** 2:
                put(xx, yy, color)


def tri_fill(p0, p1, p2, color):
    """Filled triangle via scanline barycentric test."""
    xs = [p0[0], p1[0], p2[0]]
    ys = [p0[1], p1[1], p2[1]]
    minx, maxx = min(xs), max(xs)
    miny, maxy = min(ys), max(ys)

    def sign(ax, ay, bx, by, cx, cy):
        return (ax - cx) * (by - cy) - (bx - cx) * (ay - cy)

    for yy in range(miny, maxy + 1):
        for xx in range(minx, maxx + 1):
            d1 = sign(xx, yy, p0[0], p0[1], p1[0], p1[1])
            d2 = sign(xx, yy, p1[0], p1[1], p2[0], p2[1])
            d3 = sign(xx, yy, p2[0], p2[1], p0[0], p0[1])
            neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
            pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
            if not (neg and pos):
                put(xx, yy, color)


def plus(cx, cy, r, color):
    line(cx - r, cy, cx + r, cy, color)
    line(cx, cy - r, cx, cy + r, color)


def diamond(cx, cy, r, color):
    line(cx, cy - r, cx + r, cy, color)
    line(cx + r, cy, cx, cy + r, color)
    line(cx, cy + r, cx - r, cy, color)
    line(cx - r, cy, cx, cy - r, color)


def cell(index):
    index -= 1
    return (index % 16) * CELL, (index // 16) * CELL


# ---------------------------------------------------------------------------
# Entities
# ---------------------------------------------------------------------------

def sprite_player(index, body="green", trim="white"):
    """Pawn: green body, white helmet/visor + outline. Faces right by default;
    code draws a directional line on top, so the sprite is a neutral torso."""
    x, y = cell(index)
    cx, cy = x + 8, y + 8
    # dark drop shadow ring for separation from arena
    disc(cx, cy, 6, "black")
    disc(cx, cy, 5, body)
    # lighter inner core
    disc(cx, cy, 3, trim)
    # green re-centred over core so trim reads as a visor band, not a fill
    disc(cx, cy - 1, 2, body)
    # forward visor notch (right side) — subtle facing hint baked in
    rect(cx + 3, cy - 1, 2, 3, trim)
    # crisp outline
    ring(cx, cy, 6, "black")
    ring(cx, cy, 5, body)


def sprite_chaser(index, tint="red", outline_c="dark_purple"):
    """Aggressive round blob with two fang notches — pure menace silhouette."""
    x, y = cell(index)
    cx, cy = x + 8, y + 8
    disc(cx, cy, 6, outline_c)
    disc(cx, cy, 5, tint)
    # angry brow shading top
    disc(cx, cy - 2, 3, "white" if tint == "red" else tint)
    disc(cx, cy - 2, 2, tint)
    # two dark eyes
    put(cx - 2, cy - 1, "black")
    put(cx - 1, cy - 1, "black")
    put(cx + 1, cy - 1, "black")
    put(cx + 2, cy - 1, "black")
    # jagged lower fang line
    line(cx - 4, cy + 3, cx - 2, cy + 5, "black")
    line(cx - 2, cy + 5, cx, cy + 3, "black")
    line(cx, cy + 3, cx + 2, cy + 5, "black")
    line(cx + 2, cy + 5, cx + 4, cy + 3, "black")
    ring(cx, cy, 6, outline_c)


def sprite_charger(index, tint="orange", outline_c="brown"):
    """Orange arrowhead/dart pointing right — reads as 'will lunge'."""
    x, y = cell(index)
    cx, cy = x + 8, y + 8
    # dark base triangle (outline), then fill inset
    tri_fill((x + 2, y + 2), (x + 2, y + 13), (x + 14, y + 8), outline_c)
    tri_fill((x + 3, y + 4), (x + 3, y + 11), (x + 12, y + 8), tint)
    # bright leading tip + spine highlight
    line(x + 12, y + 8, x + 14, y + 8, "yellow")
    line(x + 4, y + 8, x + 11, y + 8, "yellow")
    # eye
    put(x + 5, y + 6, "black")
    put(x + 5, y + 9, "black")


def sprite_shooter(index, tint="pink", outline_c="dark_purple"):
    """Pink boxy turret with a dark barrel slit — reads as 'ranged'."""
    x, y = cell(index)
    rect(x + 3, y + 3, 10, 10, outline_c)
    rect(x + 4, y + 4, 8, 8, tint)
    # inner core
    rect(x + 6, y + 6, 4, 4, "white")
    rect(x + 7, y + 7, 2, 2, tint)
    # barrel slit pointing right
    rect(x + 9, y + 7, 5, 2, "black")
    rect(x + 12, y + 6, 2, 4, outline_c)
    rect(x + 13, y + 7, 1, 2, "red")
    outline(x + 3, y + 3, 10, 10, outline_c)


def sprite_bullet(index, core="white", edge="pink"):
    x, y = cell(index)
    cx, cy = x + 8, y + 8
    disc(cx, cy, 3, "red")
    disc(cx, cy, 2, edge)
    put(cx, cy, core)
    put(cx - 1, cy, core)


def sprite_mark_ring(index, color="yellow"):
    x, y = cell(index)
    cx, cy = x + 8, y + 8
    ring(cx, cy, 7, color)
    ring(cx, cy, 6, color)
    # four cardinal ticks
    for ang in ((0, -7), (0, 7), (-7, 0), (7, 0)):
        put(cx + ang[0], cy + ang[1], "white")


def sprite_pickup(index):
    """Momentum pickup: green core, yellow halo, diamond glint."""
    x, y = cell(index)
    cx, cy = x + 8, y + 8
    ring(cx, cy, 6, "yellow")
    disc(cx, cy, 4, "green")
    disc(cx, cy, 2, "white")
    diamond(cx, cy, 5, "yellow")


# ---------------------------------------------------------------------------
# Upgrade / method icons (reward UI). Color language:
#   dash = green, slash = white, mark = yellow, hp = red.
# Each icon: dark panel bg + light_gray frame so it reads on any UI background.
# ---------------------------------------------------------------------------

def icon_frame(index, bg="black"):
    x, y = cell(index)
    rect(x + 1, y + 1, 14, 14, bg)
    outline(x + 1, y + 1, 14, 14, "dark_gray")
    return x, y


def icon_blood_zip(index):
    """Dash refund on marked kills: green dash chevrons + yellow mark drop."""
    x, y = icon_frame(index)
    for off in (0, 4):
        line(x + 4 + off, y + 4, x + 8 + off, y + 8, "green")
        line(x + 8 + off, y + 8, x + 4 + off, y + 12, "green")
    diamond(x + 11, y + 8, 2, "yellow")
    put(x + 11, y + 8, "red")


def icon_wide_arc(index):
    """+slash range: a wide white crescent sweep."""
    x, y = icon_frame(index)
    cx, cy = x + 5, y + 8
    for r in (8, 9, 10):
        for yy in range(y + 2, y + 14):
            for xx in range(x + 2, x + 14):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - 0.5) ** 2 <= d <= (r + 0.5) ** 2 and xx > cx + 1:
                    put(xx, yy, "white")
    line(x + 13, y + 4, x + 12, y + 8, "yellow")
    line(x + 12, y + 8, x + 13, y + 12, "yellow")


def icon_quick_sheath(index):
    """slash cooldown down: white blade + a small clock/speed arrow."""
    x, y = icon_frame(index)
    line(x + 12, y + 3, x + 4, y + 12, "white")
    line(x + 13, y + 3, x + 5, y + 12, "light_gray")
    rect(x + 9, y + 9, 4, 2, "light_gray")
    # green speed chevrons
    line(x + 3, y + 4, x + 6, y + 6, "green")
    line(x + 6, y + 6, x + 3, y + 8, "green")


def icon_crosscut(index):
    """+return-dash damage: two crossing yellow blades (the X cashout)."""
    x, y = icon_frame(index)
    line(x + 3, y + 3, x + 12, y + 12, "yellow")
    line(x + 4, y + 3, x + 13, y + 12, "white")
    line(x + 12, y + 3, x + 3, y + 12, "yellow")
    line(x + 13, y + 3, x + 4, y + 12, "white")
    put(x + 8, y + 8, "red")


def icon_long_wake(index):
    """marks last longer: yellow ring + an hourglass/elongated trail."""
    x, y = icon_frame(index)
    ring(x + 8, y + 7, 5, "yellow")
    ring(x + 8, y + 7, 4, "yellow")
    put(x + 8, y + 7, "white")
    # downward stretch tail (longer duration)
    line(x + 8, y + 11, x + 8, y + 14, "yellow")
    line(x + 6, y + 13, x + 10, y + 13, "orange")


def icon_split_wake(index):
    """dash-through deals damage: green dash arrow splitting into two streaks."""
    x, y = icon_frame(index)
    line(x + 2, y + 8, x + 9, y + 8, "green")
    line(x + 9, y + 8, x + 13, y + 4, "green")
    line(x + 9, y + 8, x + 13, y + 12, "green")
    # damage spark at the fork
    plus(x + 9, y + 8, 2, "white")
    put(x + 13, y + 4, "yellow")
    put(x + 13, y + 12, "yellow")


def icon_momentum_hook(index):
    """pickups refund more dash: green orb pulled by a hook arrow."""
    x, y = icon_frame(index)
    disc(x + 5, y + 8, 3, "green")
    ring(x + 5, y + 8, 4, "yellow")
    put(x + 5, y + 8, "white")
    # hook arrow pulling right->left
    line(x + 13, y + 8, x + 9, y + 8, "yellow")
    line(x + 9, y + 8, x + 11, y + 5, "yellow")
    line(x + 9, y + 8, x + 11, y + 11, "yellow")


def icon_guard_spark(index):
    """+1 max HP (shorter reach): red heart/shield with a guard spark."""
    x, y = icon_frame(index)
    # red shield body
    tri_fill((x + 4, y + 4), (x + 12, y + 4), (x + 8, y + 13), "red")
    rect(x + 4, y + 4, 9, 4, "red")
    outline(x + 4, y + 4, 9, 5, "dark_purple")
    put(x + 8, y + 7, "white")
    # white guard spark
    plus(x + 11, y + 4, 2, "white")


# ---------------------------------------------------------------------------
# Paint the atlas. Indices are STABLE — mirrored in razorwake_sprites.json.
# ---------------------------------------------------------------------------

# Row 0 (1-16): entities
sprite_player(1)                       # 1  player (green pawn)
sprite_chaser(2)                       # 2  chaser  (red round)
sprite_charger(3)                      # 3  charger (orange dart)
sprite_shooter(4)                      # 4  shooter (pink turret)
sprite_chaser(5, "peach", "brown")     # 5  chaser elite  (peach)
sprite_charger(6, "peach", "brown")    # 6  charger elite (peach)
sprite_shooter(7, "peach", "brown")    # 7  shooter elite (peach)
sprite_bullet(8)                       # 8  bullet
sprite_pickup(9)                       # 9  momentum pickup
sprite_mark_ring(10)                   # 10 mark ring
sprite_player(11, "indigo", "white")   # 11 player_alt (spare tint)

# Row 1 (17-32): upgrade / method icons (order matches UPGRADE_POOL)
icon_blood_zip(17)                     # 17 blood_zip
icon_wide_arc(18)                      # 18 wide_arc
icon_quick_sheath(19)                  # 19 quick_sheath
icon_crosscut(20)                      # 20 crosscut
icon_long_wake(21)                     # 21 long_wake
icon_split_wake(22)                    # 22 split_wake
icon_momentum_hook(23)                 # 23 momentum_hook
icon_guard_spark(24)                   # 24 guard_spark


def chunk(tag, data):
    return (
        struct.pack(">I", len(data))
        + tag
        + data
        + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    )


raw = b"".join(
    b"\x00" + b"".join(bytes(pixels[y][x]) for x in range(W)) for y in range(H)
)
png = (
    b"\x89PNG\r\n\x1a\n"
    + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 6, 0, 0, 0))
    + chunk(b"IDAT", zlib.compress(raw, 9))
    + chunk(b"IEND", b"")
)

out = Path(__file__).resolve().parents[1].joinpath("sprites.png")
out.write_bytes(png)
print(f"wrote sprites.png {W}x{H} ({len(png)} bytes) -> {out}")
