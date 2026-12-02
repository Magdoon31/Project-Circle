# Slime King's phases from Filip's phase-1 pictures (25.11): Filip redrew slime_king(.png, _walk1.._walk3, _windup,
# _dash) by hand (a rounder shadow, thicker outlines, a curved colour split, a new face for the windup) - his files are
# the final ones. This makes _f2 / _f3 of each from them, keeping all of his drawing:
#   _f2: the greens darker, the crown slips crooked (its right side sinks)
#   _f3: the greens darkest, the crown crooked AND cracked (a crack down the middle, the right point broken off),
#        angry brows over the eyes
# Run: py tools/make_slime_king_phases.py <bosses folder>   (reads slime_king*.png there, writes the _f2 / _f3 ones)
import sys
from PIL import Image

POSES = ("", "_walk1", "_walk2", "_walk3", "_windup", "_dash")
GREENS = {                       # Filip's slime_big colours (rim, rim light, top, bottom) and the same darker
    1: ((140, 224, 62), (149, 242, 67), (127, 206, 57), (84, 137, 38)),
    2: ((112, 196, 70), (122, 214, 76), (100, 178, 62), (62, 112, 40)),
    3: ((82, 160, 66), (92, 178, 72), (72, 142, 58), (40, 84, 34)),
}
CROWN_COLOURS = {(255, 206, 60), (255, 240, 140), (196, 136, 30), (226, 44, 64), (70, 130, 236)}
GOLD = (255, 206, 60)
BLACK = (0, 0, 0, 255)
MANTLE = (196, 34, 46)
CROWN_TILT = 0.2                 # rows down per px to the right of the crown's left edge
BROKEN_POINT_W = 5               # px: the right point broken off (from the crown's right edge)
BROW_LENGTH = 4

def recoloured(im, phase):
    swap = {old: new for old, new in zip(GREENS[1], GREENS[phase])}
    out = im.copy()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = im.getpixel((x, y))
            if a == 255 and (r, g, b) in swap:
                out.putpixel((x, y), swap[(r, g, b)] + (255,))
    return out

def crown_cells(im):
    """The crown: its gold / gem pixels and the black outline round them, above the mantle."""
    mantle_top = min(y for y in range(im.height) for x in range(im.width)
                     if im.getpixel((x, y))[:3] == MANTLE and im.getpixel((x, y))[3] == 255)
    gold = {(x, y) for y in range(mantle_top) for x in range(im.width)
            if im.getpixel((x, y))[3] == 255 and im.getpixel((x, y))[:3] in CROWN_COLOURS}
    rim = {(x + dx, y + dy) for x, y in gold for dx in (-1, 0, 1) for dy in (-1, 0, 1)
           if 0 <= x + dx < im.width and 0 <= y + dy < mantle_top
           and im.getpixel((x + dx, y + dy)) == BLACK}
    return gold, rim, mantle_top

def outline_gaps(im, top, bottom):
    """Every empty pixel touching the crown's gold (rows top..bottom) gets black."""
    for y in range(top, bottom):
        for x in range(im.width):
            if im.getpixel((x, y))[3]:
                continue
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx < im.width and 0 <= ny < im.height and im.getpixel((nx, ny))[:3] in CROWN_COLOURS \
                        and im.getpixel((nx, ny))[3] == 255:
                    im.putpixel((x, y), BLACK)
                    break

def crack_crown(im):
    gold, rim, mantle_top = crown_cells(im)
    left = min(x for x, _ in gold); right = max(x for x, _ in gold)
    top = min(y for _, y in gold)
    middle = (left + right) // 2
    for k, y in enumerate(range(top + 3, mantle_top - 1)):     # a zigzag crack down the middle
        x = middle + (k // 2) % 2                              # a gentle zigzag
        if (x, y) in gold:
            im.putpixel((x, y), BLACK)
    full = min(y for y in range(top, mantle_top) if sum((x, y) in gold for x in range(left, right + 1))
               >= (right - left + 1) - 2)                      # the first row the crown is (almost) full wide
    for x, y in gold | rim:                                    # the right point: gone
        if x > right - BROKEN_POINT_W and y < full:
            im.putpixel((x, y), (0, 0, 0, 0))
    outline_gaps(im, max(0, top - 1), mantle_top)

def tilt_crown(im):
    gold, rim, mantle_top = crown_cells(im)
    cells = gold | rim
    left = min(x for x, _ in cells)
    picked = {(x, y): im.getpixel((x, y)) for x, y in cells}
    for x, y in cells:
        im.putpixel((x, y), (0, 0, 0, 0))
    for (x, y), colour in sorted(picked.items(), key=lambda c: c[0][1]):
        im.putpixel((x, y + int((x - left) * CROWN_TILT)), colour)
    # what the crown left above the mantle on the right stays empty; under it the mantle shows as before

def eye_shapes(im):
    """The face's black shapes (eyes) inside the body: small black groups not joined to the outline."""
    black = {(x, y) for y in range(im.height) for x in range(im.width) if im.getpixel((x, y)) == BLACK}
    seen, groups = set(), []
    for start in black:
        if start in seen:
            continue
        group, todo = [], [start]
        seen.add(start)
        while todo:
            x, y = todo.pop()
            group.append((x, y))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    n = (x + dx, y + dy)
                    if n in black and n not in seen:
                        seen.add(n); todo.append(n)
        if len(group) < 40:
            groups.append(group)
    groups = [g for g in groups if im.height * 0.35 < min(y for _, y in g) < im.height * 0.75]   # the face
    return sorted(groups, key=lambda g: min(x for x, _ in g))[:2]

def angry_brows(im):
    eyes = eye_shapes(im)
    for i, eye in enumerate(eyes):
        x0, x1 = min(x for x, _ in eye), max(x for x, _ in eye)
        y0 = min(y for _, y in eye)
        for k in range(BROW_LENGTH):                           # straight down towards the middle, 2 px thick
            x = x0 - 2 + k if i == 0 else x1 + 2 - k
            y = y0 - 7 + k
            im.putpixel((x, y), BLACK); im.putpixel((x, y + 1), BLACK)

def phase_picture(im, phase):
    out = recoloured(im, phase)
    if phase >= 3:
        crack_crown(out)
        angry_brows(out)
    tilt_crown(out)
    return out

if __name__ == "__main__":
    folder = sys.argv[1]
    for pose in POSES:
        base = Image.open(f"{folder}/slime_king{pose}.png").convert('RGBA')
        for phase in (2, 3):
            phase_picture(base, phase).save(f"{folder}/slime_king_f{phase}{pose}.png")
            print(f"slime_king_f{phase}{pose}")
