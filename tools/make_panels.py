# The win screen's panel and the boss HP bar (pixel art, 27.11) -> assets/img/combat/objects.
# (27.11, Filip) a dark frame in the biome's colour, stretchable. Drawn in GREYS: the game multiplies the picture by
# a colour (the biome's for the win panel / the song's for its result, the boss's for its bar), so the frame comes
# out as dark shades of that colour and the middle as the colour itself. Light from the top left: the rims are lit
# on their top / left sides and shaded on the bottom / right, the middle gets a soft shadow under the frame and a
# faint woven texture (never flat); the darkest grey is the outline (never black).
#   win_panel.png (32 x 32): a 9-slice - corners PANEL_CORNER px (ornamented: a bracket with a little diamond stud),
#       the edges and the middle are 8 px tiles (repeated, not stretched, so the pixels stay square)
#   boss_bar.png (24 x 11): a 3-slice - caps BAR_CAP px with a diamond stud, the middle an 8 px tile; the inside
#       (where the fill goes) is rows BAR_INNER
#   boss_bar_fill.png / boss_bar_lost.png (8 x 5): tiles for the inside - the HP (red, rounded) and the HP just lost
#       (pale, it falls after a hit); NOT tinted
#   boss_bar_mark.png (3 x 11): a notch where the next phase starts
# Run: py tools/make_panels.py <folder>
import math
import sys
from PIL import Image

PANEL_CORNER = 12
TILE = 8
BAR_CAP = 8
BAR_INNER = (3, 8)               # rows of boss_bar.png the fill covers (from, to)

# greys (multiplied by the tint in the game): outline, deep, dark, mid, light, highlight, the middle
OUT, DEEP, DARK, MID, LIGHT, HIGH = 46, 70, 96, 124, 156, 190
FILL_HI, FILL = 255, 246


def grey(v, a=255):
    return (v, v, v, a)


def weave(x, y):
    """The middle: a faint diagonal weave, seamless on an 8 px tile."""
    k = (x + y) % 8
    j = (x - y) % 8
    v = FILL
    if k in (0, 1):
        v += 5
    if j == 4:
        v -= 6
    return min(255, v)


def frame_value(d, side):
    """The rim's grey at depth d (0 = the outer pixel) on a side ("top", "left" = lit; "bottom", "right" = shaded)."""
    lit = side in ("top", "left")
    rim = [OUT, HIGH if lit else DARK, LIGHT if lit else MID, MID if lit else DEEP, DEEP, OUT]
    return rim[d] if d < len(rim) else None


def panel():
    size = PANEL_CORNER * 2 + TILE
    im = Image.new("RGBA", (size, size))
    rim = 6
    for y in range(size):
        for x in range(size):
            d_left, d_top, d_right, d_bottom = x, y, size - 1 - x, size - 1 - y
            d = min(d_left, d_top, d_right, d_bottom)
            side = {d_left: "left", d_top: "top", d_right: "right", d_bottom: "bottom"}[d]
            # rounded outer corners (2 px)
            cx = min(d_left, d_right)
            cy = min(d_top, d_bottom)
            if cx < 2 and cy < 2 and (cx + cy) < 2:
                continue
            if d < rim:
                v = frame_value(d, side)
                if (cx + cy) == 2 and cx < 3 and cy < 3:
                    v = OUT
                im.putpixel((x, y), grey(v))
            else:
                v = weave(x, y)
                inner = d - rim                         # a soft shadow under the frame (top / left more)
                if inner == 0:
                    v -= 34 if side in ("top", "left") else 18
                elif inner == 1:
                    v -= 16 if side in ("top", "left") else 8
                im.putpixel((x, y), grey(max(0, min(255, v))))
    for corner in ((0, 0), (1, 0), (0, 1), (1, 1)):
        ornament(im, corner, size)
    return im


def ornament(im, corner, size):
    """A bracket round the corner and a little diamond stud on it (lit from the top left)."""
    fx, fy = corner
    def put(x, y, v):
        X = x if fx == 0 else size - 1 - x
        Y = y if fy == 0 else size - 1 - y
        im.putpixel((X, Y), grey(v))
    # the bracket: an L inside the rim, 2 px thick, 9 px long arms
    for t in range(3, 11):
        for w, base in ((6, OUT), (7, None)):
            pass
    for t in range(6, 12):
        put(t, 6, OUT); put(6, t, OUT)
        put(t, 7, LIGHT if fy == 0 else MID); put(7, t, LIGHT if fx == 0 else MID)
        put(t, 8, OUT); put(8, t, OUT)
    put(11, 7, OUT); put(7, 11, OUT)
    # the diamond stud over the rim's corner (5 x 5)
    cxp, cyp = 4, 4
    lit_x, lit_y = (fx == 0), (fy == 0)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) > 2:
                continue
            if abs(dx) + abs(dy) == 2:
                v = OUT
            else:
                sx = dx if lit_x else -dx
                sy = dy if lit_y else -dy
                v = HIGH if sx + sy < 0 else LIGHT if sx + sy == 0 else MID
                if dx == 0 and dy == 0:
                    v = LIGHT
                if (sx, sy) in ((-1, 0), (0, -1)) and sx + sy == -1:
                    v = 230
            put(cxp + dx, cyp + dy, v)


def boss_bar():
    w, h = BAR_CAP * 2 + TILE, 11
    im = Image.new("RGBA", (w, h))
    for y in range(h):
        for x in range(w):
            d_left, d_right, d_top, d_bottom = x, w - 1 - x, y, h - 1 - y
            cx, cy = min(d_left, d_right), min(d_top, d_bottom)
            if cx < 2 and cy < 2 and cx + cy < 2:
                continue
            dv = min(d_top, d_bottom)
            side = "top" if d_top <= d_bottom else "bottom"
            dh = min(d_left, d_right)
            hside = "left" if d_left <= d_right else "right"
            if BAR_INNER[0] <= y < BAR_INNER[1] and BAR_CAP <= x < w - BAR_CAP:
                v = 40 + (8 if y == BAR_INNER[0] else 0)      # the empty inside: deep
                im.putpixel((x, y), (v, v, v, 255))
                continue
            if dv < 3 and not (dh < 3 and dh < dv):
                v = frame_value(dv, side)
            elif dh < 3:
                v = frame_value(dh, hside)
            else:
                v = MID if y < h // 2 else DARK              # the caps' face
            if cx + cy == 2 and cx < 3 and cy < 3:
                v = OUT
            im.putpixel((x, y), grey(v))
    # inner lip round the hole (shaded on top - it is sunk in)
    for x in range(BAR_CAP - 1, w - BAR_CAP + 1):
        im.putpixel((x, BAR_INNER[0] - 1), grey(OUT))
        im.putpixel((x, BAR_INNER[1]), grey(LIGHT))
    for y in range(BAR_INNER[0] - 1, BAR_INNER[1] + 1):
        im.putpixel((BAR_CAP - 1, y), grey(OUT))
        im.putpixel((w - BAR_CAP, y), grey(LIGHT if y > BAR_INNER[0] else OUT))
    # diamond studs on the caps
    for cxp in (4, w - 5):
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) > 2:
                    continue
                if abs(dx) + abs(dy) == 2:
                    v = OUT
                else:
                    v = HIGH if dx + dy < 0 else LIGHT if dx + dy == 0 else MID
                    if (dx, dy) == (-1, 0) or (dx, dy) == (0, -1):
                        v = 230
                im.putpixel((cxp + dx, 5 + dy), grey(v))
    return im


def fill_tile(colours):
    """A 8 x 5 tile for the inside: rounded bands (light on top, dark at the bottom) and a faint sheen."""
    im = Image.new("RGBA", (TILE, BAR_INNER[1] - BAR_INNER[0]))
    for y in range(im.height):
        for x in range(TILE):
            c = colours[y]
            if y == 1 and (x % 8) in (2, 3):            # a sheen sliding along
                c = tuple(min(255, v + 18) for v in c)
            im.putpixel((x, y), c + (255,))
    return im


HP_RED = [(255, 150, 150), (238, 84, 84), (214, 52, 60), (176, 30, 44), (128, 20, 36)]
HP_LOST = [(255, 236, 236), (250, 214, 214), (236, 190, 194), (214, 160, 168), (184, 128, 140)]


def mark():
    im = Image.new("RGBA", (3, 11))
    for y in range(11):
        im.putpixel((0, y), grey(OUT))
        im.putpixel((1, y), grey(HIGH if y < 5 else LIGHT))
        im.putpixel((2, y), grey(OUT))
    return im


SPRITES = {"win_panel": panel, "boss_bar": boss_bar, "boss_bar_fill": lambda: fill_tile(HP_RED),
           "boss_bar_lost": lambda: fill_tile(HP_LOST), "boss_bar_mark": mark}

if __name__ == "__main__":
    for name, make in SPRITES.items():
        im = make(); im.save(f"{sys.argv[1]}/{name}.png"); print(name, im.size)
