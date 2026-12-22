# The map's buttons (Inventory, Shop, Bestiary, Menu) as pixel art (22.12) -> assets/img/menu.
# (22.12, Filip) in the style of the win screen's panel (make_panels.py) but white or black: the white one is used in
# dark biomes, the black one in bright ones (map_ui.BRIGHT_BIOMES).
#   map_button_white.png / map_button_black.png (24 x 24): a 9-slice - corners CORNER px with a diamond stud, the
#       edges and the middle are 8 px tiles (repeated, not stretched). NOT tinted. The game shows them x3.
# Light from the top left, like the panel: a thinner frame (RIM px), so the word fits in a low button.
# Run: py tools/make_map_buttons.py <folder>
import sys
from PIL import Image

CORNER = 8
TILE = 8
RIM = 4
STUD_AT = 3                      # the stud's middle, px from both edges
SIZE = CORNER * 2 + TILE

WHITE = {"out": (46, 46, 52), "high": (214, 214, 222), "light": (176, 176, 186), "mid": (138, 138, 148),
         "dark": (104, 104, 114), "fill": (244, 244, 248), "weave": 5, "shadow": (30, 14)}
BLACK = {"out": (10, 10, 14), "high": (178, 178, 190), "light": (128, 128, 140), "mid": (92, 92, 104),
         "dark": (64, 64, 74), "fill": (34, 34, 41), "weave": 4, "shadow": (14, 7)}


def shifted(colour, by):
    return tuple(max(0, min(255, v + by)) for v in colour)


def rim_colour(look, depth, lit):
    """The frame at `depth` px from the edge; lit = its top / left sides."""
    return look[("out", "high" if lit else "dark", "light" if lit else "mid", "out")[depth]]


def fill_colour(look, x, y, depth, lit):
    """The middle: a faint diagonal weave (seamless on an 8 px tile), a soft shadow under the frame."""
    colour = look["fill"]
    if (x + y) % 8 in (0, 1):
        colour = shifted(colour, look["weave"])
    if (x - y) % 8 == 4:
        colour = shifted(colour, -look["weave"])
    if depth < 2 and lit:
        colour = shifted(colour, -look["shadow"][depth])
    return colour


def button(look):
    im = Image.new("RGBA", (SIZE, SIZE))
    for y in range(SIZE):
        for x in range(SIZE):
            right, bottom = SIZE - 1 - x, SIZE - 1 - y
            near_x, near_y = min(x, right), min(y, bottom)
            if near_x + near_y < 2:                              # rounded corners
                continue
            depth = min(near_x, near_y)
            lit = depth in (x, y)
            if near_x + near_y == 2:
                colour = look["out"]
            elif depth < RIM:
                colour = rim_colour(look, depth, lit)
            else:
                colour = fill_colour(look, x, y, depth - RIM, lit)
            im.putpixel((x, y), colour + (255,))
    for cx in (STUD_AT, SIZE - 1 - STUD_AT):
        for cy in (STUD_AT, SIZE - 1 - STUD_AT):
            stud(im, look, cx, cy)
    return im


def stud(im, look, cx, cy):
    """A little diamond (5 x 5) on a corner of the frame."""
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            reach = abs(dx) + abs(dy)
            if reach > 2:
                continue
            tone = "out" if reach == 2 else "high" if dx + dy < 0 else "light" if dx + dy == 0 else "mid"
            im.putpixel((cx + dx, cy + dy), look[tone] + (255,))


if __name__ == "__main__":
    for name, look in (("map_button_white", WHITE), ("map_button_black", BLACK)):
        button(look).save(f"{sys.argv[1]}/{name}.png")
        print(name)
