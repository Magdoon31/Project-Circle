# Milo and the Core's heart in the Core fight (pixel art 1:4, 01.12) -> assets/img/combat/bosses. The design: the doc "Milo - projekt
# postaci" (an ordinary boy of no age, something a little off): brown messy hair (01.12, Filip: was violet), a violet waistcoat with amber
# buttons, a cream shirt with rolled sleeves, dark knee shorts, cream socks, worn brown shoes; amber eyes that glow,
# and a slight glitch at his edges.
# Drawn as a map of materials (hair, skin, shirt, waistcoat...) and shaded per material afterwards: lit from the top
# left (a lit rim where a material meets the empty top / left, shade towards the bottom right), outlined in a dark
# violet (never black); so a pose turned on its side (lying) is lit from the same side too.
#   milo.png (20 x 28, facing right) + _walk1 .. _walk4 + _shoot (his near hand out, glowing)
#   _f2..., _f3..., _f4...: the phases - the clothes more and more worn (scorch marks, a lost button, a torn edge),
#   the eyes from amber to red-amber (= the phase colours), F4: a glitch row always
#   + milo_f2_rewind / milo_f4_rewind: while he rewinds time (F2, F4) - rows of him slipping sideways, colours split
#   + milo_fallen: lying on his front, head lifted, reaching out to the heart (it faces right; _left = heart on his left)
#   + every picture as ..._left (facing left, lit from the same side).
# Run: py tools/make_milo.py <bosses folder> <objects folder>
import math
import random
import sys
from PIL import Image

W, H = 20, 28
OUTLINE = (44, 28, 70)
RAMPS = {   # darkest -> lightest (the outline is OUTLINE)
    "hair":  [(66, 42, 34), (92, 60, 42), (122, 82, 56), (150, 106, 72)],   # (01.12, Filip) brown, not violet
    "skin":  [(196, 140, 124), (217, 169, 148), (238, 196, 176), (250, 222, 204)],
    "shirt": [(184, 168, 156), (214, 202, 188), (238, 228, 212), (252, 246, 234)],
    "vest":  [(76, 54, 138), (98, 72, 170), (126, 98, 206), (152, 124, 232)],
    "pants": [(40, 34, 58), (58, 50, 78), (78, 70, 102), (98, 90, 124)],
    "sock":  [(184, 168, 156), (214, 202, 188), (238, 228, 212), (252, 246, 234)],
    "shoe":  [(70, 40, 40), (96, 56, 50), (120, 74, 62), (142, 94, 78)],
    "button": [(170, 100, 40), (230, 150, 70), (255, 196, 110), (255, 226, 170)],
    "mouth": [(150, 84, 90)] * 4,
    "scorch": [(52, 36, 60), (66, 46, 78), (80, 58, 94), (94, 70, 110)],
}
EYES = {0: [(206, 128, 72), (240, 182, 124)],   # 0 = fallen: dimmed
        1: [(255, 196, 96), (255, 236, 190)], 2: [(255, 168, 80), (255, 226, 170)],
        3: [(255, 138, 70), (255, 210, 150)], 4: [(255, 105, 60), (255, 196, 140)]}
SHADOW = (30, 16, 26, 90)
GLOW = (255, 210, 140)

# the head + torso facing right (3/4): H hair, S skin, e eye (far), E eye (near), m mouth, W shirt, V waistcoat,
# B button. The arms and legs are added per pose.
BODY = [
    "....................",
    "..........H.........",
    ".......HHHHH........",
    ".....HHHHHHHHH......",
    "....HHHHHHHHHHH.....",
    "....HHHHHHHHHHHH....",
    "...HHHHSSSHHHSHH....",
    "...HHHSSSSSSSSSH....",
    "...HHSSSSeSSSESS....",
    "...HHSSSSeSSSESS....",
    "....HSSSSSSSSSSS....",
    "....HSSSSSSmmSSS....",
    ".....SSSSSSSSSS.....",
    "........SSS.........",
    "......WWWSWWW.......",
    ".....VVVWWWVVV......",
    ".....VVVVBWVVVV.....",
    ".....VVVVVWVVVV.....",
    ".....VVVVBWVVVV.....",
    ".....VVVVVWVVVV.....",
    ".....VVVVBVVVVV.....",
    "......VVVVVVVV......",
]
BUTTONS = [(9, 16), (9, 18), (9, 20)]


def blank():
    return [[None] * W for _ in range(H)]


def put(m, x, y, mat):
    if 0 <= x < W and 0 <= y < H:
        m[y][x] = mat


def body(m, phase):
    for y, row in enumerate(BODY):
        for x, c in enumerate(row):
            mat = {"H": "hair", "S": "skin", "e": "eye", "E": "eye", "m": "mouth", "W": "shirt", "V": "vest",
                   "B": "button"}.get(c)
            if mat:
                put(m, x, y, mat)
    if phase >= 3:                                    # a button lost
        put(m, 9, 20, "vest")
    if phase >= 2:                                    # scorch marks on the waistcoat
        for x, y in ((6, 19), (7, 20), (12, 17)) + (((11, 20), (13, 19), (6, 16)) if phase >= 3 else ()):
            put(m, x, y, "scorch")
    if phase >= 3:                                    # its lower edge torn
        for x in (7, 10, 12):
            put(m, x, 21, None)


def arm(m, side, pose, frame):
    """side -1 = the far arm (left on the screen), +1 = the near one. Sleeve (shirt), forearm, hand (skin)."""
    x0 = 4 if side < 0 else 14
    swing = 0                                         # (01.12, Filip) his hands don't swing as he walks
    if pose == "shoot" and side > 0:                  # the near arm out, towards you
        for x in range(14, 19):
            put(m, x, 16, "shirt" if x < 16 else "skin")
            put(m, x, 17, "shirt" if x < 16 else "skin")
        put(m, 19, 16, "skin")
        return
    for y in range(15, 18):
        put(m, x0, y, "shirt"); put(m, x0 + (1 if side > 0 else 0), y, "shirt")
    for y in range(18, 20):
        put(m, x0 + (swing if y == 19 else 0), y, "skin")
        put(m, x0 + (1 if side > 0 else 0) + (swing if y == 19 else 0), y, "skin")


def legs(m, pose, frame):
    """Shorts, a bit of leg, cream socks, shoes; walking moves the feet."""
    for y in (22, 23):
        for x in range(6, 14):
            put(m, x, y, "pants")
    steps = {"walk": [(-1, 1), (0, 0), (1, -1), (0, 0)][frame]}.get(pose, (0, 0))
    lifts = {"walk": [(0, 1), (0, 0), (1, 0), (0, 0)][frame]}.get(pose, (0, 0))
    for (lx, step, lift) in ((7, steps[0], lifts[0]), (11, steps[1], lifts[1])):
        x = lx + step
        for y in range(24, 27):
            yy = y - lift
            mat = "skin" if y == 24 else "sock"
            put(m, x, yy, mat); put(m, x + 1, yy, mat)
        put(m, x, 26 - lift, "shoe"); put(m, x + 1, 26 - lift, "shoe"); put(m, x + 2, 26 - lift, "shoe")


def build(pose="", frame=0, phase=1):
    m = blank()
    legs(m, pose, frame)
    arm(m, -1, pose, frame)
    body(m, phase)
    arm(m, 1, pose, frame)
    return m


def mirror(m):
    return [row[::-1] for row in m]


FALLEN_W, FALLEN_H = 36, 13
# (01.12, Filip) lying on his front, facing right (= towards the heart: _left when it is on his left): he lifts his
# head a little and reaches out to it - his near arm stretched forward and a little up, the hand open (fingers
# spread, not pointing); shoes on the left
FALLEN = [
    "",
    "......................HHHH",
    ".....................HHHHHH",
    "....................HHHHHHHH",
    "....................HHHHSSSS",
    "....................HHHSSeSS",
    "....................HHSSSSSSS",
    ".....................HSSSmSS",
    ".........VVVVVVVVVVV..SSSS",
    ".ZXXSPPPPVVVVVVVVVVVWWWSS",
    "ZZXXSPPPPVVVVVVVVVVVWWWWWW",
    "ZZXXSPPPPVVVVVVVVVVVVWW",
]
# the reaching arm over that: forearm rising from the sleeve, an open hand (palm + 3 spread fingers + thumb)
REACH = [(26, 10), (27, 10), (27, 9), (28, 9), (29, 9), (30, 9), (30, 8),
         (31, 8), (32, 8), (31, 9), (32, 9),           # the palm
         (33, 7), (34, 8), (33, 9), (32, 10)]          # fingers spread + the thumb under


def fallen_map():
    m = [[None] * FALLEN_W for _ in range(FALLEN_H)]
    mats = {"H": "hair", "S": "skin", "e": "eye", "m": "mouth", "W": "shirt", "V": "vest", "B": "button",
            "P": "pants", "X": "sock", "Z": "shoe"}
    for y, row in enumerate(FALLEN):
        for x, c in enumerate(row):
            if c in mats:
                m[y][x] = mats[c]
    for x, y in REACH:
        m[y][x] = "skin"
    for x, y in ((12, 9), (16, 11), (18, 8)):         # F4's scorch marks stay on him
        m[y][x] = "scorch"
    return m


def shade(m, phase, glow_hand=False):
    H, W = len(m), len(m[0])
    im = Image.new("RGBA", (W, H))
    for y in range(H):
        for x in range(W):
            mat = m[y][x]
            if not mat:
                continue
            if mat == "eye":
                im.putpixel((x, y), EYES[phase][0] + (255,))
                continue
            ramp = RAMPS[mat]
            up = m[y - 1][x] if y > 0 else None
            left = m[y][x - 1] if x > 0 else None
            down = m[y + 1][x] if y < H - 1 else None
            right = m[y][x + 1] if x < W - 1 else None
            i = 2
            if up != mat or left != mat:
                i = 3                                  # lit rim (top / left)
            if down != mat or right != mat:
                i = 1 if i == 2 else 2                 # shaded side (bottom / right)
            if i == 2 and mat in ("hair", "vest", "pants") and x + 2 < W and m[y][x + 2] != mat:
                i = 1                                  # the round side turning away from the light
            if mat == "hair" and (x + y) % 5 == 0 and i == 2:
                i = 1                                  # strands
            if mat == "hair" and (x * 3 + y) % 7 == 0 and i == 3 and y > 2:
                i = 2                                  # the lit rim broken by strands
            im.putpixel((x, y), ramp[i] + (255,))
    # eyes: a light glint on the near eye's top, a soft glow round both
    eyes = [(x, y) for y in range(H) for x in range(W) if m[y][x] == "eye"]
    if eyes:
        top = min(eyes, key=lambda p: (p[1], -p[0]))
        im.putpixel(top, EYES[phase][1] + (255,))
    # outline outside the figure
    for y in range(H):
        for x in range(W):
            if m[y][x]:
                continue
            if any(0 <= x + dx < W and 0 <= y + dy < H and m[y + dy][x + dx]
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                im.putpixel((x, y), OUTLINE + (255,))
    for x, y in eyes:                                 # the eye glow: on the skin round each eye (soft)
        for dx, dy in ((0, -1), (1, 0), (-1, 0)):
            q = (x + dx, y + dy)
            if 0 <= q[0] < W and 0 <= q[1] < H and m[q[1]][q[0]] == "skin" and phase >= 2:
                r, g, b, a = im.getpixel(q)
                im.putpixel(q, (min(255, r + 10), min(255, g + 2), b, a))
    if glow_hand:
        for x, y, a in ((19, 15, 120), (19, 17, 120), (18, 15, 80), (18, 18, 70)):
            if im.getpixel((x, y))[3] == 0:
                im.putpixel((x, y), GLOW + (a,))
        im.putpixel((19, 16), (255, 232, 180, 255))
    return im


def glitch(im, rows, shift, split=False):
    """Rows of the picture slipping sideways (a broken image), optionally split into violet / amber edges."""
    out = im.copy()
    for y0, h in rows:
        band = im.crop((0, y0, W, y0 + h))
        out.paste((0, 0, 0, 0), (0, y0, W, y0 + h))
        out.alpha_composite(band, (shift, y0))
        if split:
            for y in range(y0, y0 + h):
                for x in range(W):
                    if out.getpixel((x, y))[3] and (x == 0 or out.getpixel((x - 1, y))[3] == 0):
                        if x - 1 >= 0:
                            out.putpixel((x - 1, y), (150, 120, 230, 200))
                    if out.getpixel((x, y))[3] and (x == W - 1 or out.getpixel((x + 1, y))[3] == 0):
                        if x + 1 < W:
                            out.putpixel((x + 1, y), (255, 168, 80, 200))
    return out


def shadow_under(im, lying=False):
    W, H = im.size
    for y in range(H - 3, H):
        for x in range(W):
            dx, dy = (x + 0.5 - W / 2) / (6.5 if not lying else 13.5), (y + 0.5 - (H - 1.5)) / 1.6
            if dx * dx + dy * dy < 1 and im.getpixel((x, y))[3] == 0:
                im.putpixel((x, y), SHADOW)
    return im


def milo(pose="", frame=0, phase=1, left=False):
    if pose == "fallen":
        m = fallen_map()
        if left:
            m = mirror(m)
        return shadow_under(shade(m, 0), lying=True)
    m = build("" if pose == "rewind" else pose, frame, phase)
    if left:
        m = mirror(m)
    im = shade(m, phase, glow_hand=(pose == "shoot" and not left))
    if pose == "shoot" and left:
        for x, y, a in ((0, 15, 120), (0, 17, 120), (1, 15, 80), (1, 18, 70)):
            if im.getpixel((x, y))[3] == 0:
                im.putpixel((x, y), GLOW + (a,))
        im.putpixel((0, 16), (255, 232, 180, 255))
    if pose == "rewind":
        im = glitch(im, [(3, 3), (11, 2), (17, 3), (23, 2)], 2 if not left else -2, split=True)
    elif phase == 4:
        im = glitch(im, [(9, 1), (19, 1)], 1 if not left else -1)
    return shadow_under(im)


SPRITES = {}
for _phase, _tag in ((1, ""), (2, "_f2"), (3, "_f3"), (4, "_f4")):
    for _pose, _frames in (("", [0]), ("walk", [0, 1, 2, 3]), ("shoot", [0])):
        for _k in _frames:
            suffix = (f"_{_pose}" if _pose else "") + (str(_k + 1) if _pose == "walk" else "")
            for _left in (False, True):
                SPRITES[f"milo{_tag}{suffix}{'_left' if _left else ''}"] = \
                    (lambda p, k, ph, l: lambda: milo(p, k, ph, l))(_pose, _k, _phase, _left)
for _phase, _tag in ((2, "_f2"), (4, "_f4")):
    for _left in (False, True):
        SPRITES[f"milo{_tag}_rewind{'_left' if _left else ''}"] = (lambda ph, l: lambda: milo("rewind", 0, ph, l))(_phase, _left)
for _left in (False, True):
    SPRITES[f"milo_fallen{'_left' if _left else ''}"] = (lambda l: lambda: milo("fallen", 0, 4, l))(_left)



# --- the Core's heart (milo_core, 64 x 64, drawn round its middle) -------------------------------------------------
# (01.12, Filip: after his picture of a heart built from an engine - its colour and shape) An anatomical heart put
# together from engine parts, in dark steel and chrome: three chrome stacks and a finned cylinder on top, a clutch disc low on the left, a gear behind its right edge, a turbo
# snail up on the right, a crankshaft down the middle - and between them a hot amber valve (its light, Milo's colour)
# that flares on each beat. Lit from the top left, outlined in a dark blue-grey (never black). Frames:
#   milo_core, _beat1, _beat2           a beat (picked from how big the heart is on its beat): bigger, hotter
#   milo_core_shield (+ _beat1/2)       while Milo stands: an amber cage of light round it (his colours)
#   milo_core_stopped                   the heart stopped: its light out (only an ember left)
#   milo_core_broken (+ _beat1/2)       after Milo falls: cracked open, the light leaking out, sparks
import numpy as np

HW = HH = 64
HC = (26.0, 28.0)                                     # the middle it grows round on a beat (in its own coordinates)
PC = (32.0, 33.0)                                     # ... and where that is in the picture
MODEL = 0.86                                          # its own coordinates -> picture px
HEART_OUTLINE = (24, 26, 36)
STEEL = [(32, 34, 44), (46, 49, 60), (64, 67, 80), (86, 90, 104), (114, 118, 132), (150, 154, 166), (196, 200, 208)]
CHROME = [(40, 42, 54), (70, 74, 88), (112, 116, 130), (160, 164, 176), (212, 216, 222), (244, 246, 248)]
RUBBER = [(28, 30, 40), (44, 46, 58), (66, 68, 82), (96, 98, 112), (132, 134, 148)]
HOT = [(120, 40, 34), (200, 84, 44), (255, 150, 70), (255, 206, 130), (255, 244, 214)]
EMBER = [(56, 30, 34), (84, 40, 38), (110, 52, 42)]
SHIELD = (255, 196, 96)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.47


class Canvas:
    """Each pixel: (ramp, shade 0..1); later layers cover earlier ones."""

    def __init__(self, scale):
        ys, xs = np.mgrid[0:HH, 0:HW] + 0.5
        self.scale = scale * MODEL
        self.u = HC[0] + (xs - PC[0]) / self.scale         # the heart's own (model) coordinates of each pixel
        self.v = HC[1] + (ys - PC[1]) / self.scale
        self.ramp = np.full((HH, HW), "", dtype=object)
        self.light = np.zeros((HH, HW))

    def paint(self, where, ramp, light):
        self.ramp[where] = ramp
        self.light[where] = np.broadcast_to(light, where.shape)[where]

    def polar(self, cx, cy):
        dx, dy = self.u - cx, self.v - cy
        return np.hypot(dx, dy), np.arctan2(dy, dx)


def lit_from(angle):
    """How lit a surface facing this way (radians) is: the top left = 1, the bottom right = 0."""
    return (np.cos(angle - math.radians(225)) + 1) / 2


def body_mask(c):
    u, v = c.u, c.v
    tilt = -(v - 33) * 0.22
    rx = 15.5 * (1 - np.clip((v - 33) / 17, 0, 1) ** 1.3 * 0.85)
    main = ((u - 25 - tilt) / rx) ** 2 + ((v - 33) / 15.5) ** 2 < 1
    left = ((u - 18) / 8.5) ** 2 + ((v - 21) / 7) ** 2 < 1
    right = ((u - 33) / 8.5) ** 2 + ((v - 21.5) / 7.5) ** 2 < 1
    return main | left | right


def dome_light(mask):
    """A dome over the mask (deeper = higher), lit from the top left."""
    d = np.zeros(mask.shape)
    m = mask.copy()
    k = 0
    while m.any():
        k += 1
        d[m] = k
        m = m & np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)
    h = np.sqrt(d / max(1, k))
    gy, gx = np.gradient(h)
    ys, xs = np.mgrid[0:HH, 0:HW]
    return np.clip(0.55 + (-gx - gy) * 2.4 - (xs + ys - PC[0] - PC[1]) * 0.012, 0, 1)


def draw_heart(scale=1.0, glow=1, shield=False, stopped=False, broken=False):
    c = Canvas(scale)
    u, v = c.u, c.v
    # the stacks (behind it): chrome pipes, lit on their left, a dark open end with a lip
    for px, top, w in ((26, 2.5, 1.7), (30.8, 4, 1.5), (35.2, 1.5, 1.6)):
        pipe = (abs(u - px) < w) & (v > top) & (v < 20)
        c.paint(pipe, "chrome", np.clip(0.95 - (u - px + w) / (2 * w) * 0.9, 0, 1))
        lip = (abs(u - px) < w + 0.6) & (v > top - 0.5) & (v < top + 1.2)
        c.paint(lip, "chrome", np.clip(0.9 - (u - px + w) / (2 * w) * 0.6, 0, 1))
        c.paint((abs(u - px) < w - 0.6) & (v > top - 0.5) & (v < top + 0.6), "chrome", 0.0)
        for band in (top + 5, top + 9):                    # clamps round them
            c.paint((abs(u - px) < w + 0.4) & (abs(v - band) < 0.6), "steel", np.clip(0.8 - (u - px) / w * 0.4, 0, 1))
    # the gear behind its right edge
    r, a = c.polar(41.5, 32)
    teeth = r < 6.2 + 1.4 * (np.cos(a * 9) > 0.1)
    c.paint(teeth & (r > 2), "steel", 0.25 + 0.6 * lit_from(a) * (r > 5.5) + 0.2 * (r <= 5.5))
    c.paint(r < 2, "steel", 0.05)
    # the body: dark steel casing
    body = body_mask(c)
    c.paint(body, "steel", 0.12 + dome_light(body) * 0.78)
    # the finned cylinder up on the left
    cyl = (u > 11.5) & (u < 22.5) & (v > 8.5) & (v < 19)
    fin = (np.floor(v) % 2 == 0)
    c.paint(cyl, "steel", np.clip(0.85 - (u - 11.5) / 11 * 0.6 - 0.25 * fin, 0, 1))
    cap = (u > 12) & (u < 22) & (v > 6.5) & (v < 8.6)
    c.paint(cap, "chrome", np.clip(0.95 - (u - 12) / 10 * 0.55, 0, 1))
    c.paint(((u - 17) / 3.2) ** 2 + ((v - 7.5) / 0.9) ** 2 < 1, "chrome", 0.05)
    # the turbo snail up on the right: a spiral housing, a hot intake in its middle
    r, a = c.polar(36.5, 21)
    snail = r < 5.6
    spiral = ((a + math.pi) / math.tau * 3 + r / 1.9) % 1
    c.paint(snail, "chrome", np.clip(0.25 + 0.55 * lit_from(a) * (r > 4.4) + 0.35 * (spiral < 0.35) * (r <= 4.4), 0, 1))
    c.paint((u > 40) & (u < 45) & (abs(v - 18.5) < 1.6), "chrome", np.clip(0.9 - (v - 17) / 3.2 * 0.8, 0, 1))
    c.paint(r < 2.1, "hot", 0.3 + 0.18 * glow - 0.12 * r)
    # the clutch disc low on the left: rim, a ring of holes, springs, the hub
    r, a = c.polar(16.5, 38.5)
    c.paint(r < 8.6, "steel", np.where(r > 7.6, lit_from(a), 0.45 + 0.25 * lit_from(a)))
    holes = (r > 6) & (r < 7.3) & (np.cos(a * 10) > 0.75)
    c.paint(holes, "steel", 0.05)
    springs = (r > 3) & (r < 5.6) & (np.cos(a * 6) > 0.55)
    c.paint(springs, "chrome", 0.35 + 0.55 * lit_from(a + math.pi / 2))
    c.paint(r < 2.8, "chrome", np.clip(0.8 - (u - 14) / 5 * 0.7, 0, 1))
    c.paint(r < 1.1, "steel", 0.0)
    # the crankshaft down the middle: a chrome rod with counterweights
    c.paint((abs(u - 28.5 + (v - 35) * 0.08) < 1) & (v > 34) & (v < 47), "chrome",
            np.clip(0.95 - (u - 27.5 + (v - 35) * 0.08) / 2 * 0.9, 0, 1))
    for wy, dx in ((36.5, -1), (40.5, 1), (44.2, -0.5)):
        wx = 28.5 - (wy - 35) * 0.08 + dx
        wt = (abs(u - wx) < 2.8 - (wy - 36) * 0.12) & (abs(v - wy) < 1.2)
        c.paint(wt, "steel", np.clip(0.9 - (v - wy + 1.2) / 2.4 * 0.8, 0, 1))
    # the valve: its hot light, in a chrome ring
    r, a = c.polar(31, 30.5)
    c.paint(r < 3.4, "chrome", lit_from(a))
    c.paint(r < 2.5, "hot", 0.25 + 0.2 * glow - 0.28 * r)
    # (01.12, Filip) no hoses / cables on it any more
    return finish(c, glow, shield, stopped, broken)


def finish(c, glow, shield, stopped, broken):
    im = Image.new("RGBA", (HW, HH))
    px = im.load()
    ramps = {"steel": STEEL, "chrome": CHROME, "rubber": RUBBER, "hot": HOT}
    for y in range(HH):
        for x in range(HW):
            name = c.ramp[y, x]
            if not name:
                continue
            ramp = ramps[name]
            if name == "hot" and stopped:
                ramp = EMBER
            t = min(0.999, max(0.0, c.light[y, x] + BAYER[y % 4, x % 4] * 0.12))
            px[x, y] = ramp[int(t * len(ramp))] + (255,)
    if broken:
        crack(im, c, glow)
    out = im.copy()
    op = out.load()
    for y in range(HH):
        for x in range(HW):
            if px[x, y][3]:
                continue
            if any(0 <= x + dx < HW and 0 <= y + dy < HH and px[x + dx, y + dy][3] == 255
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                op[x, y] = HEART_OUTLINE + (255,)
    if not stopped:                                    # the hot light glows a little onto the steel round it
        glow_round(out, c, glow)
    if broken:
        sparks(out, glow)
    if shield:
        cage(out, glow)
    return out


def glow_round(im, c, glow):
    px = im.load()
    hot = c.ramp == "hot"
    for y in range(HH):
        for x in range(HW):
            if hot[y, x] or not px[x, y][3]:
                continue
            near = hot[max(0, y - 2):y + 3, max(0, x - 2):x + 3].sum()
            if near:
                r, g, b, a = px[x, y]
                k = min(1.0, near / 10) * (0.18 + 0.08 * glow)
                px[x, y] = (int(r + (255 - r) * k), int(g + (150 - g) * k * 0.8), int(b + (70 - b) * k * 0.4), a)


def crack(im, c, glow):
    """Jagged cracks running out of the valve, light leaking through (bright core, dark edges)."""
    rng = random.Random(7)
    px = im.load()
    sx, sy = PC[0] + (31 - HC[0]) * c.scale, PC[1] + (30.5 - HC[1]) * c.scale
    for a0 in (-2.4, -0.6, 0.8, 2.2, 3.5):
        x, y, a = sx, sy, a0
        for step in range(rng.randint(10, 16)):
            a += rng.uniform(-0.6, 0.6)
            x, y = x + math.cos(a), y + math.sin(a)
            xi, yi = int(x), int(y)
            if not (0 <= xi < HW and 0 <= yi < HH) or not px[xi, yi][3]:
                break
            px[xi, yi] = HOT[min(4, glow + (1 if step < 5 else 0))] + (255,)
            for dx, dy in ((1, 1), (0, 1)):
                q = (xi + dx, yi + dy)
                if 0 <= q[0] < HW and 0 <= q[1] < HH and px[q][3] and px[q][:3] not in HOT:
                    px[q] = STEEL[0] + (255,)


def sparks(im, glow):
    rng = random.Random(30 + glow)
    px = im.load()
    for _ in range(4 + glow * 3):
        x, y = rng.randint(6, HW - 7), rng.randint(6, HH - 7)
        if px[x, y][3] == 0:
            px[x, y] = (255, 226, 150, 230)
            for dx, dy in ((1, 0), (0, 1)):
                if px[x + dx, y + dy][3] == 0:
                    px[x + dx, y + dy] = (255, 150, 70, 140)


def cage(im, glow):
    """Milo's shield: an amber cage of light round the heart - a ring and a lattice of hexagons, see-through."""
    layer = Image.new("RGBA", (HW, HH))
    cx, cy, r = HW / 2 - 0.5, HH / 2 - 0.5, 28
    for y in range(HH):
        for x in range(HW):
            d = math.hypot(x - cx, y - cy)
            if d > r + 0.5:
                continue
            q = (x * 0.577 - y / 3) / 3.2
            s_ = (y * 2 / 3) / 3.2
            fx, fy = q - math.floor(q), s_ - math.floor(s_)
            line = min(fx, fy, 1 - fx, 1 - fy, abs(fx + fy - 1)) < 0.08
            lit = 1 if (x - cx) + (y - cy) < 0 else 0          # stronger on the top left
            if d > r - 1:
                a = 200 if lit else 150
            elif line:
                a = (70 if lit else 45) + glow * 12
            else:
                a = 14 + glow * 4
            layer.putpixel((x, y), SHIELD + (a,))
    for x, y in ((17, 10), (18, 10), (10, 17), (10, 18), (17, 11)):
        layer.putpixel((x, y), (255, 244, 210, 230))
    im.alpha_composite(layer)


BEATS = ((1.0, 1, ""), (1.06, 2, "_beat1"), (1.12, 3, "_beat2"))
for _scale, _glow, _tag in BEATS:
    SPRITES[f"milo_core{_tag}"] = (lambda s, g: lambda: draw_heart(s, g))(_scale, _glow)
    SPRITES[f"milo_core_shield{_tag}"] = (lambda s, g: lambda: draw_heart(s, g, shield=True))(_scale, _glow)
    SPRITES[f"milo_core_broken{_tag}"] = (lambda s, g: lambda: draw_heart(s, g, broken=True))(_scale, _glow)
SPRITES["milo_core_stopped"] = lambda: draw_heart(1.0, 0, stopped=True)



# --- (01.12, Filip) the heart's veins and its stand: separate pictures (combat/objects), drawn by core_fight.py ---------
#   milo_core_veins     (64 x 40) the veins coming out of its three stacks (their bottom covers the stacks' tops)
#   milo_core_veins_up  (64 x 64) the veins going on up: repeated above it to the top of the arena (it wraps round)
#   Irregular metal veins, not pipes: they bend and narrow a little (never swell), two twist round each other, a thin wire winds round
#   them all (each drawn with its own depth: in front / behind as it turns), joints here and there; the middle one
#   ribbed. Drawn over you (you walk behind them).
#   milo_core_stand     (12 x 13) a thin chrome rod the heart stands on, a small foot plate (under it, on the floor).
VEINS_H, VEINS_UP_H = 40, 64
TAU = math.tau


def _vein_specs(y):
    """The veins at row y of the repeated part (y counts up the arena; whole waves per 64 rows, so it wraps).
    (01.12, Filip) A vein never gets thicker than its own width - only a little narrower here and there.
    (name, centre x, half width, depth, ribbed, a joint here?) - bigger depth = nearer you."""
    t = TAU * y / VEINS_UP_H
    return [
        ("a", 34 - 5.5 * math.sin(t) + 1.4 * math.sin(3 * t), 2.3 - 0.25 * (1 - math.sin(3 * t + 2)), -math.cos(t), False,
         math.sin(3 * t + 2) > 0.97),
        ("b", 36.5 + 5.5 * math.sin(t), 1.9 - 0.2 * (1 - math.sin(2 * t + 1)), math.cos(t), True, False),
        ("c", 45 + 2.5 * math.sin(2 * t + 0.7) - 1.2 * math.sin(t + 2), 2.2 - 0.25 * (1 - math.sin(2 * t + 0.5)),
         0.3 * math.sin(2 * t), False, math.sin(2 * t + 0.5) < -0.98),
        ("w", 40 + 9 * math.sin(2 * t + 1.3), 0.8, 1.3 * math.cos(2 * t + 1.3), False, False),
    ]


STACK_OF = {"a": PC[0] + (26.0 - HC[0]) * MODEL, "b": PC[0] + (30.8 - HC[0]) * MODEL,
            "c": PC[0] + (35.2 - HC[0]) * MODEL}
STACK_HALF = 1.7


def _veins(height, phase_row, blend):
    """Draw the veins (a depth per pixel, so they go in front / behind each other)."""
    im = Image.new("RGBA", (HW, height))
    px = im.load()
    depth = np.full((height, HW), -99.0)
    owner = np.full((height, HW), "", dtype=object)
    for y in range(height):
        ty = phase_row + y
        here = {v[0]: v for v in _vein_specs(ty)}
        before = {v[0]: v for v in _vein_specs(ty - 1)}
        for name, centre, half, z, ribbed, joint in here.values():
            s = blend(y)                               # 0 = free, 1 = at its stack (the bottom of the first part)
            if name in STACK_OF:
                centre += (STACK_OF[name] - centre) * s
                half += (STACK_HALF - half) * s
                z *= 1 - s
            else:
                half *= max(0.0, 1 - s * 1.6)          # the wire ends before the heart
            if half < 0.4:
                continue
            slope = centre - (before[name][1] + (STACK_OF.get(name, before[name][1]) - before[name][1]) * blend(y - 1)
                              if name in STACK_OF else before[name][1])
            width = half * math.sqrt(1 + slope * slope)
            collar = name in STACK_OF and s > 0 and y >= height - 4
            if collar:
                width += 0.8
            for x in range(int(math.floor(centre - width)), int(math.ceil(centre + width))):
                n = (x + 0.5 - centre) / width
                if abs(n) >= 1 or not 0 <= x < HW:
                    continue
                round_ = math.sqrt(1 - n * n)
                zz = z + round_ * 0.25
                if zz <= depth[y, x]:
                    continue
                light = 0.42 - n * 0.42 + round_ * 0.2
                ramp = CHROME
                if ribbed and not collar:
                    light += 0.16 if ty % 2 == 0 else -0.22
                if joint or collar:
                    ramp, light = STEEL, light + 0.1
                if name == "w":
                    ramp, light = STEEL, light - 0.05
                light += BAYER[y % 4, x % 4] * 0.1
                px[x, y] = ramp[int(min(0.999, max(0.0, light)) * len(ramp))] + (255,)
                depth[y, x], owner[y, x] = zz, name
    # outlines: round each vein, and where one passes behind another
    out = im.copy()
    op = out.load()
    wrap = blend(0) == 0 and blend(height - 1) == 0
    for y in range(height):
        for x in range(HW):
            mine = owner[y, x]
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if wrap:
                    ny %= height
                if not (0 <= nx < HW and 0 <= ny < height):
                    continue
                other = owner[ny, nx]
                if not mine and other:
                    op[x, y] = HEART_OUTLINE + (255,)
                    break
                if mine and other and other != mine and depth[ny, nx] > depth[y, x] + 0.05:
                    op[x, y] = HEART_OUTLINE + (255,)
                    break
    return out


def veins_up():
    return _veins(VEINS_UP_H, 0, lambda y: 0.0)


def veins_base():
    def blend(y):
        t = max(0.0, min(1.0, y / (VEINS_H - 6)))
        return t * t * (3 - 2 * t)
    return _veins(VEINS_H, VEINS_UP_H, blend)


def stand():
    """(01.12, Filip: was a big stand) A thin chrome rod the heart's tip stands on, a small foot plate, its shadow."""
    w, h = 12, 13                                    # (01.12, Filip: 20, then 16 were too tall)
    im = Image.new("RGBA", (w, h))
    px = im.load()
    for y in range(h):
        for x in range(w):
            dx, dy = (x + 0.5 - w / 2) / 5.8, (y + 0.5 - 11.3) / 1.5
            if dx * dx + dy * dy < 1:
                px[x, y] = (30, 26, 40, 90)
    for y in range(0, 9):                            # the rod (its top hides under the heart)
        for x, light in ((5, 0.9), (6, 0.45)):
            px[x, y] = CHROME[int(min(0.999, light + BAYER[y % 4, x % 4] * 0.1) * len(CHROME))] + (255,)
    for x, light in ((4, 0.8), (5, 0.95), (6, 0.6), (7, 0.3)):   # a little collar on it
        px[x, 6] = STEEL[int(light * 6.99)] + (255,)
    for y, half in ((9, 3), (10, 4)):                # the foot plate
        for x in range(6 - half, 6 + half):
            t = (x - (6 - half)) / (2 * half)
            light = (0.95 if y == 9 else 0.55) - t * 0.5
            px[x, y] = STEEL[int(min(0.999, max(0.0, light)) * 7)] + (255,)
    out = im.copy()
    op = out.load()
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 255:
                continue
            if any(0 <= x + dx < w and 0 <= y + dy < h and px[x + dx, y + dy][3] == 255
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                op[x, y] = HEART_OUTLINE + (255,)
    return out


OBJECTS = {"milo_core_veins": veins_base, "milo_core_veins_up": veins_up, "milo_core_stand": stand}

if __name__ == "__main__":
    for name, make in SPRITES.items():
        im = make(); im.save(f"{sys.argv[1]}/{name}.png"); print(name, im.size)
    objects = sys.argv[2] if len(sys.argv) > 2 else sys.argv[1]   # -> assets/img/combat/objects
    for name, make in OBJECTS.items():
        im = make(); im.save(f"{objects}/{name}.png"); print(name, im.size)
