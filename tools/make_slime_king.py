# Slime King, the Village's boss (pixel art 1:4, 24.11) -> assets/img/combat/bosses. Drawn like Filip's slimes
# (slime_big: a round dome, a 1 px bright rim inside the outline, a lighter top, a darker bottom, a shine at the top
# left, eyes as short black bars, a black outline, a soft shadow) - bigger than his hitbox for more detail - and
# royal: a gold crown with gems on a red ermine-trimmed mantle draped over his top.
#   slime_king.png (60 x 60) + _walk1.._walk3 (hops: squash, up, stretch) + _windup (crouching before a dash, eyes
#   shut tight) + _dash (stretched forward, leaning)
#   _f2 (phase 2): darker green, the crown slips crooked;  _f3 (phase 3): darkest, angry brows, the crown cracked
#   (every pose again for each phase: slime_king_f2_walk1 ...)
# Run: py tools/make_slime_king.py <folder>
import sys
from PIL import Image

SIZE = 60
OUTLINE = (0, 0, 0, 255)
SHADOW = (0, 0, 0, 78)
GREENS = {                       # (bottom rim, rim light, top, bottom) - Filip's slime_big colours, darker per phase
    1: ((140, 224, 62), (149, 242, 67), (127, 206, 57), (84, 137, 38)),
    2: ((112, 196, 70), (122, 214, 76), (100, 178, 62), (62, 112, 40)),
    3: ((82, 160, 66), (92, 178, 72), (72, 142, 58), (40, 84, 34)),
}
GOLD = {"L": (255, 240, 140), "G": (255, 206, 60), "g": (196, 136, 30)}
GEMS = {"R": (226, 44, 64), "B": (70, 130, 236)}
MANTLE, MANTLE_DARK = (196, 34, 46), (130, 18, 30)
FUR, FUR_SHADE, FUR_SPOT = (246, 242, 234), (206, 200, 192), (20, 20, 24)

# the body: a round dome (an ellipse) whose widest row is near the bottom, the bottom corners rounded
CENTRE_X, BOTTOM = 29.5, 52      # the middle column, the row it stands on
HALF_W, DOME_H, FOOT_H = 26, 38, 6   # half width; dome height above the widest row; the rounded part below it
POSES = {                        # (width x, height x, lean px at the top, eyes)
    "": (1.00, 1.00, 0, "open"),
    "_walk1": (1.06, 0.88, 0, "open"),    # squashed as it lands
    "_walk2": (0.97, 1.04, 0, "open"),    # up
    "_walk3": (0.93, 1.10, 0, "open"),    # stretched as it jumps
    "_windup": (1.10, 0.80, 0, "shut"),   # crouching before the dash
    "_dash": (1.04, 0.88, 6, "open"),     # stretched forward, leaning into it
}

def inside(x, y, sx, sy, lean):
    half, dome, foot = HALF_W * sx, DOME_H * sy, FOOT_H
    widest = BOTTOM - foot
    if y > BOTTOM or y < widest - dome:
        return False
    shift = lean * max(0.0, (widest - y) / dome)          # leaning: the higher, the further forward
    dx = abs(x + 0.5 - (CENTRE_X + 0.5 + shift)) / half
    if y <= widest:
        dy = (widest - y) / dome
        return dx * dx + dy * dy <= 1.0
    dy = (y - widest) / (foot + 0.5)
    return dx ** 4 + dy ** 4 <= 1.0

def neighbours(x, y):
    return ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))

def put(im, x, y, colour):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < SIZE and 0 <= y < SIZE:
        im.putpixel((x, y), colour + (255,) if len(colour) == 3 else colour)

class Body:
    def __init__(self, sx, sy, lean):
        self.mask = {(x, y) for y in range(SIZE) for x in range(SIZE) if inside(x, y, sx, sy, lean)}
        self.top = min(y for _, y in self.mask)
        self.bottom = max(y for _, y in self.mask)
        self.lean = lean

    def row(self, y):
        xs = [x for x, yy in self.mask if yy == y]
        return (min(xs), max(xs)) if xs else None

    def middle(self, y):
        left, right = self.row(y)
        return (left + right) / 2

    def edge(self, x, y):
        return any(n not in self.mask for n in neighbours(x, y))

def draw_body(im, body, greens):
    """Like Filip's slime: top colour / bottom colour split at 60 %, a 1 px rim light inside the outline (the bottom
    rim colour along the bottom), a shine near the top left."""
    bottom_rim, rim, top_c, bottom_c = greens
    split = body.top + (body.bottom - body.top) * 0.6
    for x, y in body.mask:
        colour = top_c if y < split else bottom_c
        if body.edge(x, y):
            colour = rim if y < body.bottom - 4 else bottom_rim
        put(im, x, y, colour)
    for y in range(body.bottom - 4, body.bottom + 1):          # the bottom: a rim-coloured band, like Filip's
        row = body.row(y)
        if row:
            for x in range(row[0] + 1, row[1]):
                if body.edge(x, y + 1) or y == body.bottom - 1:
                    put(im, x, y, bottom_rim)
    cx = body.middle(body.top + 14)                            # the shine: a short arc at the left, under the mantle
    for dx, dy in ((-19, 13), (-20, 14), (-20, 15), (-21, 16), (-21, 17), (-21, 18)):
        if (int(cx + dx), body.top + dy) in body.mask and not body.edge(int(cx + dx), body.top + dy):
            put(im, cx + dx, body.top + dy, rim)

MANTLE_DEPTH = 9                 # rows of the mantle down from the top of his head
def draw_mantle(im, body):
    """A red mantle over his top, its hem trimmed with ermine (white, black spots), a little wavy."""
    for x, y in body.mask:
        hem = body.top + MANTLE_DEPTH + (1 if (x // 3) % 2 else 0)
        if y < hem - 1:
            put(im, x, y, MANTLE_DARK if body.edge(x, y) or y < body.top + 2 else MANTLE)
        elif y <= hem + 1:
            spot = (x % 5 == 2 and y == hem)
            put(im, x, y, FUR_SPOT if spot else (FUR_SHADE if y == hem + 1 else FUR))

def outline(im):
    filled = {(x, y) for y in range(SIZE) for x in range(SIZE) if im.getpixel((x, y))[3] == 255}
    for x, y in filled:
        for nx, ny in neighbours(x, y):
            if (nx, ny) not in filled and 0 <= nx < SIZE and 0 <= ny < SIZE:
                put(im, nx, ny, OUTLINE)

EYES_AT, EYE_LENGTH = 0.5, 7      # eyes: from half his height down, crossing the colour split like Filip's

def draw_face(im, body, eyes, angry):
    ey = int(body.top + (body.bottom - body.top) * EYES_AT)
    cx = body.middle(ey) + 3                                   # looking right (the game mirrors)
    for ex in (int(cx - 5), int(cx + 3)):
        if eyes == "shut":                                     # squeezed shut: a little ^ each
            for dx, dy in ((-1, 2), (0, 1), (1, 0), (2, 0), (3, 1), (4, 2)):
                put(im, ex + dx - 1, ey + dy + 1, OUTLINE)
        else:
            for dy in range(EYE_LENGTH):
                put(im, ex, ey + dy, OUTLINE); put(im, ex + 1, ey + dy, OUTLINE)
        if angry:                                              # brows slanting down to the middle
            inward = 1 if ex < cx else -1
            for k in range(4):
                bx = ex - 1 + k if inward > 0 else ex + 2 - k
                put(im, bx, ey - 4 + k // 2 + (1 if k == 3 else 0), OUTLINE)

CROWN = [                        # 19 x 10, standing on the mantle
    "...G......G......G.",
    "..GLG....GLG....GLG",
    "..GGG...GGRGG...GGG",
    ".GGLGG.GGGGGGG.GGLG",
    "GGGLGGGGGGGGGGGGGLG",
    "GLGGGGGGGGGGGGGGGGG",
    "GGGRGGGGBGGGGGRGGGG",
    "GGGGGGGGGGGGGGGGGGg",
    "ggggggggggggggggggg",
    "...................",
]
CRACK = [(10, 2), (10, 3), (11, 4), (10, 5), (11, 6), (12, 7)]   # (phase 3) a crack down the crown
BROKEN_POINT = (15, 3)           # (phase 3) the right point is broken off: these columns from the top, rows above
CROWN_TILT = 0.2                 # (phase 2+) rows down per px to the right: the crown slips crooked

def draw_crown(im, body, phase):
    cx = body.middle(body.top + 1)
    left = int(cx) - 9 + (2 if phase >= 2 else 0)
    tilt = CROWN_TILT if phase >= 2 else 0.0
    for y, row in enumerate(CROWN):
        for x, ch in enumerate(row):
            if ch == "." or (phase >= 3 and x >= BROKEN_POINT[0] and y < BROKEN_POINT[1]):
                continue
            colour = OUTLINE[:3] if phase >= 3 and (x, y) in CRACK else (GOLD.get(ch) or GEMS[ch])
            put(im, left + x, body.top - 6 + y + int((x - 9) * tilt), colour)

def draw_shadow(im, body):
    row = body.row(body.bottom)
    for x in range(row[0] + 3, row[1] + 4):
        for y in (body.bottom + 2, body.bottom + 3):
            if 0 <= x < SIZE and 0 <= y < SIZE and not im.getpixel((x, y))[3]:
                im.putpixel((x, y), SHADOW)

def slime_king(phase=1, pose=""):
    sx, sy, lean, eyes = POSES[pose]
    body = Body(sx, sy, lean)
    im = Image.new('RGBA', (SIZE, SIZE))
    draw_body(im, body, GREENS[phase])
    draw_mantle(im, body)
    draw_crown(im, body, phase)
    outline(im)
    draw_face(im, body, eyes, angry=phase >= 3)
    draw_shadow(im, body)
    return im

SPRITES = {}
for phase in (1, 2, 3):
    for pose in POSES:
        tag = "" if phase == 1 else f"_f{phase}"
        SPRITES[f"slime_king{tag}{pose}"] = (lambda p, q: lambda: slime_king(p, q))(phase, pose)

if __name__ == "__main__":
    for name, make in SPRITES.items():
        im = make(); im.save(f"{sys.argv[1]}/{name}.png"); print(name, im.size)
