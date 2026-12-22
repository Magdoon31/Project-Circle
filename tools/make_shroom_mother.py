# Shroom Mother, the Sugarwood Grove's boss (pixel art 1:4, 26.11) -> assets/img/combat/bosses. Like the Candy Shroom
# but a queen: a huge red-to-pink cap with soft white spots, a frill of gills under it, a cream stem with a gentle face
# (soft eyes, blush, a little smile), three little mushrooms growing on top of her cap like a crown.
# Shaded by hand rules, never flat: every part is lit from the top left on its own round shape (the cap an ellipsoid,
# the stem a cylinder, each spot a little dome) and painted with its own colour ramp; the gills get lines running in
# to the stem; the stem is darker right under the cap; outlines are each part's darkest shade (never black);
# a soft plum shadow under her.
#   shroom_mother.png (56 x 64) + _walk1/_walk2 (rocking, the stem's foot swinging) + _leap (squashed, a grimace:
#   crouching before the leap and as she lands) + _fly (stretched up in the air)
#   _f2 (her guards' phase): as phase 1, + _f2_shield: hidden under her cap while the guards stand;
#   _f3: a little cross - darker, short brows, a pout, spores drifting round her (every pose again per phase)
#   + every picture again as <name>_left: facing left but lit from the same side (26.11, Filip; sprites.py uses it)
# Run: py tools/make_shroom_mother.py <folder>
import math
import sys
from PIL import Image

W, H = 56, 64                    # the picture; she stands near its bottom
Y0 = 8                           # px every shape is moved down (room for the leap and the little mushrooms)
LIGHT = (-0.55, -0.62, 0.56)     # from the top left, towards you (x right, y down, z out)
_l = math.sqrt(sum(c * c for c in LIGHT)); LIGHT = tuple(c / _l for c in LIGHT)

# colour ramps, darkest first (the first one is that part's outline)
CAP = [(74, 14, 36), (128, 22, 46), (176, 34, 56), (214, 58, 76), (238, 96, 110), (250, 142, 150), (255, 192, 194)]
CAP_ANGRY = [(56, 10, 34), (104, 16, 44), (148, 26, 54), (186, 40, 66), (214, 70, 90), (232, 110, 124), (246, 160, 168)]
SPOT = [(206, 150, 160), (232, 196, 200), (248, 230, 228), (255, 250, 246)]
GILL = [(126, 72, 78), (176, 112, 112), (214, 160, 150), (236, 196, 180), (248, 222, 204)]
STEM = [(92, 58, 54), (150, 108, 96), (196, 156, 136), (228, 196, 170), (246, 224, 200), (255, 242, 222)]
SMALL_CAP = [(96, 22, 52), (190, 52, 92), (236, 104, 140), (252, 166, 186)]
EYE, EYE_SHINE = (58, 26, 44), (255, 246, 240)
BLUSH = (246, 140, 150)
MOUTH = (110, 44, 56)
SHADOW = (64, 22, 52, 92)
SPORE = [(255, 244, 226, 235), (252, 214, 222, 205), (240, 186, 214, 170)]

# the shape (art px); poses change these
BASE = {"cx": 27.5, "cap_y": 21.0, "cap_rx": 25.0, "cap_ry": 16.0, "brim": 4.0, "gill": 3.5,
        "stem_top": 0.0, "stem_bottom": 50.0, "stem_w_top": 9.5, "stem_w_bottom": 12.0, "lean": 0.0, "foot": 0.0}
POSES = {
    "": {},
    "_walk1": {"lean": 1.2, "foot": -1.5, "cx": 28.0},
    "_walk2": {"lean": -1.2, "foot": 1.5, "cx": 27.0},
    # (26.11, Filip) the leap: squashed with a grimace as she crouches (and lands), stretched up in the air
    "_leap": {"cap_y": 27.0, "cap_rx": 26.6, "cap_ry": 14.0, "stem_w_top": 11.0, "stem_w_bottom": 14.0},
    "_fly": {"cap_y": 15.0, "cap_rx": 22.5, "cap_ry": 16.5, "stem_w_top": 8.5, "stem_w_bottom": 9.5, "stem_bottom": 49.0},
    # (26.11, Filip) shielded by her guards: the whole of her hidden under her cap, down on the ground
    "_shield": {"cap_y": 47.0, "cap_rx": 26.0, "cap_ry": 22.0, "brim": 3.0},
}
MOODS = {"_leap": "grimace", "_fly": "wide"}

def mirrored_light(left):
    """(26.11, Filip) Facing left she is drawn mirrored but lit from the same side: lit from the right, then flipped."""
    global LIGHT
    LIGHT = (abs(LIGHT[0]) if left else -abs(LIGHT[0]), LIGHT[1], LIGHT[2])

def lit(nx, ny, nz):
    return max(0.0, nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2])

def ramp(colours, t, lowest=1):
    """A shade from a ramp (t 0..1), never its outline colour."""
    i = lowest + int(round(max(0.0, min(1.0, t)) * (len(colours) - 1 - lowest)))
    return colours[i]

class Picture:
    def __init__(self):
        self.px = {}         # (x, y) -> (rgb, part)

    def put(self, x, y, colour, part):
        if 0 <= x < W and 0 <= y < H:
            self.px[(x, y)] = (colour, part)

    def part(self, x, y):
        v = self.px.get((x, y))
        return v[1] if v else None

def stem(pic, s, phase):
    top = int(s["cap_y"] + s["brim"])
    bottom = int(s["stem_bottom"])
    for y in range(top, bottom + 1):
        t = (y - top) / max(1, bottom - top)
        half = s["stem_w_top"] + (s["stem_w_bottom"] - s["stem_w_top"]) * t ** 1.4
        if y > bottom - 2:                                     # rounded foot
            half -= (y - (bottom - 2)) * 1.2
        mid = s["cx"] + s["lean"] * (1 - t) + s["foot"] * t ** 3
        for x in range(int(mid - half - 1), int(mid + half + 2)):
            u = (x + 0.5 - mid) / half
            if abs(u) > 1:
                continue
            nz = math.sqrt(max(0.0, 1 - u * u))
            shade = lit(u, 0.15, nz) * 0.95 + 0.12
            shade -= max(0.0, 0.45 - (y - top) * 0.07)          # dark right under the cap
            pic.put(x, y, ramp(STEM, shade), "stem")

def cap_bottom(s, x):
    """The cap's lower edge (its brim) at column x, or None outside it."""
    u = (x + 0.5 - s["cx"]) / s["cap_rx"]
    if abs(u) > 1:
        return None
    return s["cap_y"] + s["brim"] * math.sqrt(1 - u * u)

GILL_SPACING = 3.0               # px between the gill lines at the brim

def gills(pic, s):
    rx = s["cap_rx"] * 0.86
    for x in range(int(s["cx"] - rx), int(s["cx"] + rx) + 1):
        u = (x + 0.5 - s["cx"]) / rx
        if abs(u) > 1:
            continue
        top = cap_bottom(s, x)
        depth = s["gill"] * math.sqrt(1 - u * u)
        for y in range(int(top), int(top + depth) + 1):
            v = (y + 0.5 - top) / max(1.0, depth)
            shade = 0.9 - v * 0.6 - abs(u) * 0.3               # lit at the brim, into shadow towards the stem
            # (26.11) the gills: thin lines, 3 px apart at the brim, running in towards the stem as they go up under
            # the cap - so they slant (no blocks); between them the light softens
            along = (x + 0.5 - s["cx"]) / (1 - 0.45 * v)
            gap = abs((along / GILL_SPACING) - round(along / GILL_SPACING))
            if gap < 0.17 and v > 0.2:
                shade -= 0.32
            elif gap < 0.34:
                shade -= 0.1
            pic.put(x, y, ramp(GILL, shade), "gill")

def cap(pic, s, colours):
    for y in range(int(s["cap_y"] - s["cap_ry"]) - 1, int(s["cap_y"] + s["brim"]) + 2):
        for x in range(int(s["cx"] - s["cap_rx"]) - 1, int(s["cx"] + s["cap_rx"]) + 2):
            u = (x + 0.5 - s["cx"]) / s["cap_rx"]
            bottom = cap_bottom(s, x)
            if bottom is None or y + 0.5 > bottom:
                continue
            v = (y + 0.5 - s["cap_y"]) / s["cap_ry"]
            if y + 0.5 < s["cap_y"] and u * u + v * v > 1:
                continue
            vv = min(v, 0.0)
            nz = math.sqrt(max(0.0, 1 - u * u - vv * vv))
            shade = lit(u, vv, nz) * 1.05
            if y + 0.5 >= s["cap_y"]:                          # (26.11) the brim curls under: darker the further
                t = (y + 0.5 - s["cap_y"]) / max(0.5, bottom - s["cap_y"])   # down it goes, following its own curve
                shade = shade * (1 - 0.55 * t) - 0.08 * t      # (no straight band: t runs along the brim's edge)
                if int(bottom) == y and abs(u) < 0.9:          # a thin rim of light bounced back at its very edge
                    shade += 0.12
            pic.put(x, y, ramp(colours, shade), "cap")
    side = -1 if LIGHT[0] < 0 else 1                           # the shine on the side the light comes from
    spec_x, spec_y = s["cx"] + side * s["cap_rx"] * 0.42, s["cap_y"] - s["cap_ry"] * 0.62
    for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (1, -1), (2, -1), (-1, 1)):   # a soft shine
        x, y = int(spec_x + dx), int(spec_y + dy)
        if pic.part(x, y) == "cap":
            pic.put(x, y, colours[-1], "cap")

SPOTS = [(-0.62, -0.30, 3.2), (-0.18, -0.70, 2.6), (0.30, -0.42, 3.6), (0.70, -0.10, 2.4), (-0.38, 0.05, 2.0),
         (0.06, -0.08, 2.2), (0.52, -0.80, 1.8), (-0.82, 0.12, 1.6), (0.88, 0.25, 1.4)]   # (u, v on the cap, size)

def spots(pic, s):
    for su, sv, size in SPOTS:
        cx, cy = s["cx"] + su * s["cap_rx"], s["cap_y"] + sv * s["cap_ry"]
        squash = math.sqrt(max(0.15, 1 - su * su))             # seen at a slant near the edges
        rx, ry = size * squash, size * 0.8
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                du, dv = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
                d = du * du + dv * dv
                if d > 1 or pic.part(x, y) != "cap" or y + 0.5 >= s["cap_y"]:
                    continue
                nz = math.sqrt(max(0.0, 1 - d))
                pic.put(x, y, ramp(SPOT, lit(du, dv, nz) * 1.2 + 0.1, lowest=0), "spot")

def little_mushrooms(pic, s):
    """Three little mushrooms growing on top of her cap, like a crown."""
    top = s["cap_y"] - s["cap_ry"]
    for dx, height, size in ((-6.5, 3, 3.0), (0.0, 5, 3.8), (6.5, 3, 2.8)):
        bx = s["cx"] + dx
        base = top + s["cap_ry"] * (1 - math.sqrt(max(0.0, 1 - (dx / s["cap_rx"]) ** 2))) + 1
        for y in range(int(base - height), int(base) + 1):     # its little stem (2 px: lit and shaded side)
            pic.put(int(bx), y, ramp(STEM, 0.85), "small")
            pic.put(int(bx) + 1, y, ramp(STEM, 0.4), "small")
        ccx, ccy = bx + 1.0, base - height - 0.5
        for y in range(int(ccy - size * 0.8), int(ccy) + 1):   # its little cap
            for x in range(int(ccx - size) - 1, int(ccx + size) + 2):
                u, v = (x + 0.5 - ccx) / size, (y + 0.5 - ccy) / (size * 0.85)
                if u * u + v * v > 1:
                    continue
                nz = math.sqrt(max(0.0, 1 - u * u - v * v))
                pic.put(x, y, ramp(SMALL_CAP, lit(u, v, nz) * 1.1 + 0.1), "small")
        pic.put(int(ccx - size * 0.35), int(ccy - size * 0.45), SPOT[-1], "small")   # one white spot

def face(pic, s, mood):
    top = s["cap_y"] + s["brim"] + s["gill"]
    ey = int(top + (s["stem_bottom"] - top) * 0.32)
    mid = s["cx"] + s["lean"] * 0.6 + 1.5                       # looking a little to the right (the game mirrors)
    left, right = int(mid - 5), int(mid + 3)
    if mood == "grimace":                                       # squeezed shut with effort: > <
        for ex, way in ((left, 1), (right, -1)):
            for dx, dy in ((0, 0), (1, 1), (0, 2)):
                pic.put(ex + (dx if way > 0 else 1 - dx), ey + dy, EYE, "face")
    else:
        for ex in (left, right):                                # soft eyes: 2 x 3, a shine
            for dy in range(3):
                pic.put(ex, ey + dy, EYE, "face"); pic.put(ex + 1, ey + dy, EYE, "face")
            pic.put(ex, ey, EYE_SHINE, "face")
            if mood == "angry":                                 # (26.11) a little cross: short brows, a slight slant
                inward = 1 if ex == left else -1
                for k in range(2):
                    bx = ex + k if inward > 0 else ex + 1 - k
                    pic.put(bx, ey - 2 + k, STEM[1], "face")
            elif mood == "wide":                                # (the leap) eyes wide: a lash up
                pic.put(ex + (1 if ex == right else 0), ey - 1, EYE, "face")
    if True:
        for bx in (left - 2, right + 2):                        # blush
            pic.put(bx, ey + 4, BLUSH, "face"); pic.put(bx + (1 if bx > mid else -1), ey + 4, BLUSH, "face")
    my = ey + 5
    if mood == "angry":                                         # a small pout (a little cross, not furious)
        for dx, dy in ((-1, 1), (0, 0), (1, 0), (2, 1)):
            pic.put(int(mid) + dx - 1, my + dy, MOUTH, "face")
    elif mood == "wide":                                        # an "o"
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            pic.put(int(mid) + dx - 1, my + dy, MOUTH, "face")
    elif mood == "grimace":                                     # teeth gritted: a tight wavy line
        for dx, dy in ((-2, 0), (-1, 1), (0, 0), (1, 1), (2, 0)):
            pic.put(int(mid) + dx - 1, my + dy, MOUTH, "face")
    else:                                                       # a little smile
        for dx, dy in ((-2, 0), (-1, 1), (0, 1), (1, 0)):
            pic.put(int(mid) + dx - 1, my + dy, MOUTH, "face")

OUTLINE_OF = {"cap": CAP[0], "spot": CAP[0], "gill": GILL[0], "stem": STEM[0], "small": SMALL_CAP[0], "face": STEM[0]}

def to_image(pic, colours_cap):
    im = Image.new('RGBA', (W, H))
    for (x, y), (colour, _) in pic.px.items():
        im.putpixel((x, y), colour + (255,))
    outline = colours_cap[0]
    for (x, y), (_, part) in list(pic.px.items()):            # each part outlined in its own darkest shade
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if (nx, ny) not in pic.px and 0 <= nx < W and 0 <= ny < H:
                c = outline if part in ("cap", "spot") else OUTLINE_OF[part]
                im.putpixel((nx, ny), c + (255,))
    return im

def shadow(im, s):
    cx, y0 = s["cx"], int(s["stem_bottom"]) + 2
    for y, half in ((y0, 11), (y0 + 1, 13), (y0 + 2, 10)):
        for x in range(int(cx - half), int(cx + half) + 1):
            if 0 <= y < H and im.getpixel((x, y))[3] == 0:
                im.putpixel((x, y), SHADOW)

SPORE_SPOTS = [(-1.1, -0.2), (1.12, -0.35), (-0.7, -1.15), (0.6, -1.2), (1.2, 0.4), (-1.18, 0.5), (0.05, -1.4)]

def spores(im, s, many):
    """A cloud of spores round her cap (little soft clusters)."""
    for i, (u, v) in enumerate(SPORE_SPOTS if many else SPORE_SPOTS[:4]):
        cx, cy = s["cx"] + u * s["cap_rx"], s["cap_y"] + v * s["cap_ry"]
        for k, (dx, dy) in enumerate(((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1), (1, 1))[: 3 + i % 4]):
            x, y = int(cx + dx), int(cy + dy)
            if 0 <= x < W and 0 <= y < H and im.getpixel((x, y))[3] == 0:
                im.putpixel((x, y), SPORE[min(k, len(SPORE) - 1)])

def shroom_mother(phase=1, pose="", left=False):
    mirrored_light(left)
    s = dict(BASE, **POSES[pose])
    s["cap_y"] += Y0
    s["stem_bottom"] += Y0
    colours = CAP_ANGRY if phase == 3 else CAP
    mood = MOODS.get(pose, "angry" if phase == 3 else "calm")
    pic = Picture()
    if pose != "_shield":                                      # hidden: only her cap shows
        stem(pic, s, phase)
        face(pic, s, mood)
        gills(pic, s)
    cap(pic, s, colours)
    spots(pic, s)
    little_mushrooms(pic, s)
    im = to_image(pic, colours)
    shadow(im, s)
    if phase == 3:
        spores(im, s, many=False)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if left else im

SPRITES = {}
for phase in (1, 2, 3):
    for pose in POSES:
        if pose == "_shield" and phase != 2:                   # only her guards' phase shields her
            continue
        tag = "" if phase == 1 else f"_f{phase}"
        for side in ("", "_left"):
            SPRITES[f"shroom_mother{tag}{pose}{side}"] = (lambda p, q, l: lambda: shroom_mother(p, q, l))(
                phase, pose, side == "_left")

if __name__ == "__main__":
    for name, make in SPRITES.items():
        im = make(); im.save(f"{sys.argv[1]}/{name}.png"); print(name, im.size)
