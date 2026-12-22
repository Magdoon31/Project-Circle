# Assembly Line, the Toy Factory's boss: the factory's core (pixel art 1:4, 27.11) -> assets/img/combat/bosses.
# (27.11, Filip - after his reference picture) a mauve metal machine seen from above at an angle: a big copper
# funnel on top, little copper chimneys with knobs and blue-steel cones puffing steam, copper pipes bending down to
# the floor on the left, a crane arm with a hanging hook on the right, a vent grille, a round porthole, a gauge, a
# panel of lights, a copper-framed intake at the bottom with rails running out of it. More broken phase by phase:
#   F2 dented, cracked, scorched; a rivet gone, the porthole cracked, a leaking pipe, a red warning light
#   F3 torn open (a glowing hole in the front), the funnel crushed, the crane arm snapped, the gauge smashed,
#   sparks, black smoke instead of steam
# Hand-shaded, never flat: every metal face has a gradient and bevelled edges (lit top-left, dark bottom-right),
# pipes are shaded as cylinders, rivets catch the light; outlines are each material's darkest shade (never black).
#   assembly_line.png (64 x 52) + _idle1 .. _idle4 (steam rising, lights blinking, the needle wobbling, the hook
#   swaying, sparks); _f2..., _f3...: the same for the phases. Drawn centred (a square boss), never turned round.
#   + assembly_line_field1..4 (80 x 58): the clear blue shield dome over it while its machines stand (shimmering)
#   + assembly_machine_1/2/3 (+ _idle1..4, 30 x 28, -> combat/enemies): its machines, little copies of the core;
#     the light tells them apart (green / amber / red), 2 and 3 have warning stripes
# Run: py tools/make_assembly_line.py <bosses folder> <enemies folder>
import math
import random
import sys
from PIL import Image

W, H = 64, 52
FRAMES = 4

# palettes, darkest (the outline) first
BODY = [(52, 32, 52), (92, 64, 90), (124, 94, 120), (152, 122, 146), (180, 152, 172), (206, 182, 198), (226, 208, 218)]
ANNEX = [(44, 28, 46), (76, 52, 76), (104, 78, 102), (130, 104, 126), (156, 130, 150)]
COPPER = [(78, 36, 22), (128, 66, 32), (176, 102, 46), (214, 140, 66), (240, 182, 104), (252, 222, 160)]
STEEL = [(44, 46, 82), (72, 80, 124), (108, 120, 168), (150, 164, 206), (196, 206, 236)]
HOLE = [(26, 12, 26), (46, 22, 40), (70, 36, 58)]
GLASS = [(70, 96, 120), (110, 150, 176), (168, 206, 222)]
RAIL = [(56, 40, 36), (96, 72, 60), (140, 110, 90)]
STEAM = [(226, 196, 156), (242, 222, 186), (252, 240, 214)]
SMOKE = [(46, 40, 50), (74, 66, 78), (104, 96, 108)]
SPARK = [(255, 214, 90), (255, 248, 200)]
GLOW = [(150, 50, 30), (230, 110, 40), (255, 190, 90)]
RED, GREEN, AMBER = [(150, 30, 40), (240, 70, 70)], [(30, 110, 60), (90, 220, 120)], [(170, 110, 20), (250, 200, 70)]
SCORCH = (64, 42, 56)
SHADOW = (40, 30, 30, 90)


class Canvas:
    def __init__(self):
        self.im = Image.new("RGBA", (W, H))

    def put(self, x, y, c, a=255):
        x, y = int(x), int(y)
        if 0 <= x < W and 0 <= y < H:
            if a >= 255:
                self.im.putpixel((x, y), tuple(c[:3]) + (255,))
            else:                                    # blend over what is there
                r, g, b, old = self.im.getpixel((x, y))
                k = a / 255
                if old == 0:
                    self.im.putpixel((x, y), tuple(c[:3]) + (a,))
                else:
                    self.im.putpixel((x, y), (int(r + (c[0] - r) * k), int(g + (c[1] - g) * k),
                                              int(b + (c[2] - b) * k), max(old, a)))

    def get(self, x, y):
        if 0 <= x < W and 0 <= y < H:
            return self.im.getpixel((int(x), int(y)))
        return (0, 0, 0, 0)


# --- shapes -------------------------------------------------------------------------------------------------------
def box(cv, x0, y0, x1, y1, pal, top=0, light=0.0):
    """A metal box: its top face (top px high, lighter) and front face (a gradient), bevelled, outlined."""
    n = len(pal)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            edge = x in (x0, x1) or y in (y0, y1)
            if edge:
                cv.put(x, y, pal[0]); continue
            if y < y0 + top:                          # the top face: lit, a soft gradient to the back
                t = (y - y0) / max(1, top)
                i = n - 2 - (1 if t < 0.35 else 0) + int(light)
                if y == y0 + top - 1:
                    i = n - 1                         # the front edge of the top catches the light
            else:
                t = (y - y0 - top) / max(1, y1 - y0 - top)
                i = int(round((n - 3) - t * (n - 4) + light))
                if x == x0 + 1:
                    i += 1                            # the lit left bevel
                elif x == x1 - 1:
                    i -= 1                            # the shaded right bevel
                if y == y1 - 1:
                    i -= 1
            cv.put(x, y, pal[max(1, min(n - 1, i))])


def rivet(cv, x, y, pal=BODY):
    cv.put(x, y, pal[-1]); cv.put(x + 1, y, pal[2]); cv.put(x, y + 1, pal[2]); cv.put(x + 1, y + 1, pal[1])


def pipe_v(cv, x, y0, y1, w, pal=COPPER):
    """A vertical pipe: shaded across like a cylinder (light on the left), outlined."""
    for y in range(y0, y1 + 1):
        for k in range(w):
            if k in (0, w - 1):
                c = pal[0]
            else:
                t = (k - 1) / max(1, w - 3)
                c = pal[[4, 3, 2, 1][min(3, int(t * 3.99))]] if w > 3 else pal[3]
                if k == 1 and w > 4:
                    c = pal[5]
            cv.put(x + k, y, c)


def pipe_h(cv, x0, x1, y, w, pal=COPPER):
    """A horizontal pipe: light on the top."""
    for x in range(x0, x1 + 1):
        for k in range(w):
            if k in (0, w - 1):
                c = pal[0]
            else:
                t = (k - 1) / max(1, w - 3)
                c = pal[[5, 3, 2, 1][min(3, int(t * 3.99))]] if w > 3 else pal[3]
            cv.put(x, y + k, c)


def joint(cv, x, y, w, h, pal=COPPER):
    """A pipe joint / collar: a slightly wider band, lit on the top left."""
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            edge = xx in (x, x + w - 1) or yy in (y, y + h - 1)
            c = pal[0] if edge else (pal[4] if yy == y + 1 or xx == x + 1 else pal[2])
            cv.put(xx, yy, c)


def ball(cv, cx, cy, r, pal=COPPER):
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if d <= r:
                lx, ly = (x + 0.5 - cx) / r, (y + 0.5 - cy) / r
                v = -0.55 * lx - 0.65 * ly + 0.5 * math.sqrt(max(0, 1 - lx * lx - ly * ly))
                i = 1 + int(round(max(0, min(1, (v + 0.4) / 1.2)) * (len(pal) - 2)))
                cv.put(x, y, pal[0] if d > r - 0.8 else pal[i])


def cone(cv, cx, top, bottom, half, pal=STEEL, bent=0):
    """A pointed steel cone (a chimney hat): shaded across, the left side lit."""
    for y in range(top, bottom + 1):
        t = (y - top) / max(1, bottom - top)
        w = max(0.5, half * t)
        shift = bent * (1 - t)
        for x in range(int(cx - w - 1 + shift), int(cx + w + 2 + shift)):
            dx = (x + 0.5 - cx - shift) / max(0.6, w)
            if abs(dx) > 1:
                continue
            if abs(dx) > 0.75 or y == bottom:
                c = pal[0]
            else:
                c = pal[[4, 3, 2, 2, 1][min(4, int((dx + 0.75) / 1.5 * 4.99))]]
            cv.put(x, y, c)


def puff(cv, cx, cy, r, pal, alpha=255):
    """A round puff of steam / smoke: lit on the top left, soft (semi-clear) edge."""
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if d <= r:
                lx, ly = (x + 0.5 - cx) / r, (y + 0.5 - cy) / r
                i = 2 if lx + ly < -0.5 else 1 if lx + ly < 0.4 else 0
                cv.put(x, y, pal[i], int(alpha * (0.75 if d > r - 0.9 else 1.0)))


def funnel(cv, cx, top, bottom, top_half, neck_half, crushed=0.0, frame=0, phase=1):
    """The big copper funnel: a dark mouth (an ellipse) on top, the cone narrowing to its neck, rivet bands."""
    mouth_h = 3
    for y in range(top, bottom + 1):
        t = (y - top) / max(1, bottom - top)
        half = top_half + (neck_half - top_half) * min(1, t * 1.25)
        dent = crushed * (1.5 if 0.25 < t < 0.6 else 0)
        for x in range(int(cx - half - 1), int(cx + half + 2)):
            dx = (x + 0.5 - cx) / max(1, half)
            if abs(dx) > 1:
                continue
            if crushed and dx > 0.2:
                if x + 0.5 - cx > half - dent:        # F3: its right side is crushed in
                    continue
            if abs(dx) > 0.86:
                c = COPPER[0]
            else:
                band = (y - top) in (mouth_h + 3, mouth_h + 4) or (y == bottom - 2)
                k = (dx + 0.86) / 1.72
                i = [4, 4, 3, 3, 2, 2, 1][min(6, int(k * 6.99))]
                if band:
                    i = min(5, i + 1) if (y - top) == mouth_h + 3 else max(1, i - 1)
                c = COPPER[i]
            cv.put(x, y, c)
    # the mouth: a rim and the dark inside (stuff bubbling in it)
    for y in range(top - 1, top + mouth_h + 2):
        for x in range(int(cx - top_half - 1), int(cx + top_half + 2)):
            ex, ey = (x + 0.5 - cx) / (top_half + 0.5), (y + 0.5 - (top + 1.2)) / (mouth_h * 0.75)
            d = ex * ex + ey * ey
            if crushed and ex > 0.55 and ey > -0.3:
                continue
            if d <= 1.0:
                if d > 0.62:
                    c = COPPER[5] if ey < 0 else COPPER[3]           # the rim, lit at the back
                    if d > 0.9:
                        c = COPPER[0]
                else:
                    c = HOLE[0] if ey < 0.1 else HOLE[1]
                cv.put(x, y, c)
    bub = [(cx - 2, top + 1), (cx + 1, top + 2), (cx + 3, top + 1), (cx - 1, top + 2)][frame]
    cv.put(*bub, HOLE[2])


def scorch(cv, cx, cy, r, rng):
    for y in range(int(cy - r), int(cy + r + 1)):
        for x in range(int(cx - r * 1.4), int(cx + r * 1.4 + 1)):
            d = math.hypot((x - cx) / 1.4, y - cy) / r
            if d < 1 and rng.random() < 1 - d * 0.8 and cv.get(x, y)[3] == 255 and cv.get(x, y)[:3] not in \
                    [c for c in BODY[:1]]:
                old = cv.get(x, y)
                k = 0.45 * (1 - d)
                cv.put(x, y, tuple(int(old[i] + (SCORCH[i] - old[i]) * k) for i in range(3)))


def crack(cv, pts, pal=BODY):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0))
        for s in range(n + 1):
            x = round(x0 + (x1 - x0) * s / max(1, n)); y = round(y0 + (y1 - y0) * s / max(1, n))
            if cv.get(x, y)[3] == 255:
                cv.put(x, y, pal[0])
                if cv.get(x + 1, y + 1)[3] == 255:
                    cv.put(x + 1, y + 1, pal[-2])         # a lit lip under the crack


def dent(cv, cx, cy, pal=BODY):
    for dx, dy, i in ((0, 0, 1), (1, 0, 2), (-1, 0, 2), (0, -1, 1), (0, 1, 3), (1, 1, 4), (-1, 1, 3)):
        if cv.get(cx + dx, cy + dy)[3] == 255:
            cv.put(cx + dx, cy + dy, pal[i])


# --- the machine --------------------------------------------------------------------------------------------------
def machine(phase=1, frame=0):
    cv = Canvas()
    rng = random.Random(phase * 10 + 3)
    sway = [0, 1, 0, -1][frame]
    # the shadow on the floor
    for y in range(44, 51):
        for x in range(4, 61):
            dx, dy = (x + 0.5 - 33) / 28.0, (y + 0.5 - 47.5) / 3.6
            if dx * dx + dy * dy < 1:
                cv.put(x, y, SHADOW[:3], SHADOW[3])
    # left pipes bending down to the floor
    pipe_h(cv, 3, 10, 27, 4)
    pipe_v(cv, 3, 27, 40, 4)
    joint(cv, 2, 30, 6, 3)
    ball(cv, 5, 42, 2.6, STEEL)
    pipe_h(cv, 6, 11, 36, 3)
    joint(cv, 9, 35, 3, 5)
    # the left annex (darker box)
    box(cv, 8, 21, 15, 39, ANNEX, top=3)
    rivet(cv, 10, 25, ANNEX); rivet(cv, 10, 35, ANNEX)
    # the main body
    box(cv, 13, 15, 52, 42, BODY, top=5)
    for x in range(14, 52):                            # a seam down the middle of the front + the top
        pass
    for y in range(21, 41):
        cv.put(32, y, BODY[1]); cv.put(33, y, BODY[4])
    for rx, ry in ((15, 22), (49, 22), (15, 38), (49, 38), (30, 22), (35, 22)):
        if not (phase >= 2 and (rx, ry) == (49, 22)):  # F2+: a rivet has popped off
            rivet(cv, rx, ry)
    # the right extension with a porthole + the crane arm
    box(cv, 50, 19, 57, 37, BODY, top=3, light=-0.5)
    # vent grille (top left of the front)
    box(cv, 17, 23, 26, 29, ANNEX, top=0)
    for y in (24, 26, 28):
        for x in range(18, 26):
            cv.put(x, y, ANNEX[0]); cv.put(x, y - 0 + 1 if y < 28 else y, ANNEX[3] if y < 28 else ANNEX[0])
    # round porthole (top right of the front)
    for y in range(22, 28):
        for x in range(38, 47):
            ex, ey = (x + 0.5 - 42.5) / 4.3, (y + 0.5 - 25) / 3.0
            d = ex * ex + ey * ey
            if d <= 1:
                if d > 0.55:
                    cv.put(x, y, COPPER[0] if d > 0.85 else (COPPER[4] if ey < 0 else COPPER[2]))
                else:
                    cv.put(x, y, GLASS[2] if ex + ey < -0.4 else GLASS[1] if ex + ey < 0.3 else GLASS[0])
    if phase >= 2:                                     # the glass cracked
        crack(cv, [(40, 24), (42, 25), (41, 26)], GLASS)
        crack(cv, [(42, 25), (44, 24)], GLASS)
    # the gauge (a half dial, the needle wobbling)
    for y in range(30, 35):
        for x in range(28, 38):
            ex, ey = (x + 0.5 - 33) / 4.6, (y + 0.5 - 34.5) / 4.4
            d = ex * ex + ey * ey
            if d <= 1 and y <= 34:
                cv.put(x, y, COPPER[0] if d > 0.75 or y == 34 else (GLASS[2] if phase < 3 else GLASS[0]))
    needle = {1: [-0.5, -0.3, -0.45, -0.25], 2: [0.5, 0.75, 0.6, 0.85], 3: [1.2, 1.25, 1.2, 1.3]}[phase][frame]
    for s in range(1, 4):
        cv.put(33 + round(math.sin(needle) * s), 34 - round(math.cos(needle) * s), RED[0] if phase < 3 else COPPER[0])
    if phase == 3:
        crack(cv, [(30, 32), (32, 33)], GLASS); crack(cv, [(35, 31), (36, 33)], GLASS)
    # the round button (left) and the panel of lights (right)
    ball(cv, 20.5, 32.5, 2.2, COPPER)
    box(cv, 40, 30, 47, 35, ANNEX, top=0)
    lights = {1: [GREEN, RED, AMBER, GREEN], 2: [RED, AMBER, RED, GREEN], 3: [RED, RED, RED, RED]}[phase]
    on = {1: [1, 0, 1, 1], 2: [frame % 2, 1, 1 - frame % 2, 0], 3: [frame % 2, 1 - frame % 2, 0, 0]}[phase]
    for k, (pal, lit) in enumerate(zip(lights, on)):
        x, y = 41 + (k % 2) * 3, 31 + (k // 2) * 2
        cv.put(x, y, pal[lit]); cv.put(x + 1, y, pal[0] if not lit else pal[1])
    # the intake at the bottom: a copper frame round a dark slot, rails running out
    box(cv, 17, 35, 48, 43, COPPER, top=2)
    for y in range(38, 43):
        for x in range(20, 46):
            cv.put(x, y, HOLE[0] if y > 39 else HOLE[1])
    for x in range(20, 46, 5):
        cv.put(x, 38, COPPER[3])                       # the shutter's teeth
    for y in range(43, 52):
        for x in (29, 36):
            cv.put(x, y, RAIL[0]); cv.put(x + 1, y, RAIL[2])
        if y % 2 == 0:
            for x in range(30, 36):
                cv.put(x, y, RAIL[1])
    # chimneys: copper pipes with knobs (inner) and blue-steel cones (outer)
    for cx, y0, knob in ((16, 6, True), (47, 7, True)):
        if phase == 3 and cx == 47:
            pipe_v(cv, cx - 1, 11, 17, 3)              # F3: snapped short, jagged
            cv.put(cx, 10, COPPER[0])
            continue
        pipe_v(cv, cx - 1, y0 + 2, 17, 3)
        joint(cv, cx - 2, 13, 5, 2)
        if knob and not (phase >= 2 and cx == 16):
            ball(cv, cx + 0.5, y0 + 0.5, 2.2)
    for cx, top, bent in ((10, 6, 0), (55, 4, 0)):
        bend = (2 if phase == 3 and cx == 10 else 0)
        pipe_v(cv, cx - 1, top + 9, 21 if cx == 10 else 19, 3, STEEL)
        cone(cv, cx + 0.5, top, top + 8, 3.2, STEEL, bent=bend)
    # the crane arm (right) and the hook on its chain
    if phase < 3:
        pipe_h(cv, 55, 62, 23, 3)
        joint(cv, 57, 22, 2, 5)
        hx = 61 + sway
        for y in range(26, 31):
            cv.put(hx if y < 29 else hx, y, STEEL[1] if y % 2 else STEEL[3])
        for x, y in ((hx - 1, 31), (hx, 32), (hx + 1, 31), (hx + 1, 30)):
            cv.put(x, y, STEEL[0])
        cv.put(hx, 31, STEEL[3])
    else:                                              # F3: the arm snapped, hanging down, the hook on the floor
        pipe_h(cv, 55, 58, 23, 3)
        for k in range(6):
            cv.put(59 + k // 2, 24 + k, COPPER[0]); cv.put(58 + k // 2, 24 + k, COPPER[3])
        for x, y in ((61, 42), (62, 43), (63, 42)):
            cv.put(x, y, STEEL[0])
    # the funnel on top
    funnel(cv, 32.5, 1, 15, 7.5, 3.0, crushed=1.0 if phase == 3 else 0.0, frame=frame, phase=phase)
    # damage
    if phase >= 2:
        for x, y in ((24, 33), (45, 39), (37, 19), (14, 27)):
            dent(cv, x, y)
        crack(cv, [(26, 30), (28, 32), (27, 35), (29, 37)])
        crack(cv, [(47, 28), (49, 31)])
        scorch(cv, 22, 26, 3.2, rng)
        scorch(cv, 50, 33, 2.6, rng)
    if phase == 3:
        tear(cv, frame)
        scorch(cv, 38, 37, 3.6, rng)
        scorch(cv, 16, 18, 3.0, rng)
        crack(cv, [(18, 18), (21, 20), (20, 22)])
        crack(cv, [(44, 17), (46, 20), (49, 20)])
        dent(cv, 30, 18); dent(cv, 51, 26)
    # steam / smoke from the chimneys + (F2) a leak at the left pipe
    pal = SMOKE if phase == 3 else STEAM
    for cx, top, size in ((16.5, 3, 2.4), (55.5, 2, 2.2), (10.5, 4, 2.0)):
        if phase >= 2 and cx == 16.5:
            top = 7
        rise = frame * 1.5
        puff(cv, cx + (frame % 2) * 0.5, top - rise, size + frame * 0.25, pal, 255 - frame * 40)
        puff(cv, cx - 1 + frame * 0.4, top - 4 - rise, max(1.0, size - 0.6), pal, 170 - frame * 30)
    if phase >= 2:
        puff(cv, 9 + frame * 0.6, 28 - frame, 1.4 + frame * 0.2, STEAM if phase == 2 else SMOKE, 200 - frame * 35)
    if phase == 3:
        for k in range(3):
            x = 30 + ((frame * 5 + k * 7) % 9) - 4
            y = 30 + ((frame * 3 + k * 4) % 5) - 2
            cv.put(x, y, SPARK[k % 2])
            cv.put(x + (1 if k else -1), y - 1, SPARK[0], 180)
    return cv.im


def tear(cv, frame):
    """F3: a jagged hole torn in the front, the inside glowing (flickering)."""
    edge = [(23, 28), (26, 26), (29, 27), (30, 30), (28, 33), (25, 34), (22, 32)]
    xs, ys = [p[0] for p in edge], [p[1] for p in edge]
    glow = frame in (0, 2)
    for y in range(min(ys), max(ys) + 1):
        for x in range(min(xs), max(xs) + 1):
            if inside(edge, x + 0.5, y + 0.5):
                d = math.hypot(x - 26, y - 30)
                cv.put(x, y, GLOW[2] if d < 1.5 and glow else GLOW[1] if d < 2.6 else HOLE[0])
    for (x0, y0), (x1, y1) in zip(edge, edge[1:] + edge[:1]):
        n = max(abs(x1 - x0), abs(y1 - y0))
        for s in range(n + 1):
            x = round(x0 + (x1 - x0) * s / n); y = round(y0 + (y1 - y0) * s / n)
            cv.put(x, y, BODY[5] if y0 > y1 or x1 < x0 else BODY[0])     # torn metal: bright bent lips


def inside(poly, x, y):
    c = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            c = not c
    return c


SPRITES = {}
for _phase, _tag in ((1, ""), (2, "_f2"), (3, "_f3")):
    SPRITES[f"assembly_line{_tag}"] = (lambda ph: lambda: machine(ph, 0))(_phase)
    for _k in range(FRAMES):
        SPRITES[f"assembly_line{_tag}_idle{_k + 1}"] = (lambda ph, k: lambda: machine(ph, k))(_phase, _k)


# --- (27.11, Filip) the shield dome: while its machines stand the core can't be hurt -------------------------------
FIELD_W, FIELD_H = 80, 58
FIELD_BASE = 50                  # the dome's flat bottom (file row); it sits on the core's floor line
FIELD = [(70, 150, 230), (120, 196, 250), (190, 232, 255), (240, 250, 255)]


def field(frame=0):
    """A clear blue half-dome: a faint fill with a hex pattern, a brighter rim, a lit streak on its top left, a ring
    on the floor; a band of light sweeps over it (frame by frame)."""
    im = Image.new("RGBA", (FIELD_W, FIELD_H))
    cx, rx, ry = FIELD_W / 2, FIELD_W / 2 - 1, FIELD_BASE - 1
    sweep = -0.9 + frame * 0.6
    for y in range(FIELD_H):
        for x in range(FIELD_W):
            dx = (x + 0.5 - cx) / rx
            if y <= FIELD_BASE:
                dy = (FIELD_BASE - y - 0.5) / ry
                d = dx * dx + dy * dy
                if d > 1:
                    continue
                rim = d > 0.86
                hexed = ((x + (y // 3) % 2 * 2) % 4 == 0 and y % 3 == 0)
                lit = -0.62 < dx < -0.2 and 0.45 < dy < 0.85 and abs(dx + 0.4 - (dy - 0.65) * 0.8) < 0.08
                band = abs(dx - sweep) < 0.07
                if rim:
                    c, a = FIELD[2 if d < 0.95 else 1], 170
                elif lit:
                    c, a = FIELD[3], 150
                elif band:
                    c, a = FIELD[2], 90
                elif hexed:
                    c, a = FIELD[1], 80
                else:
                    c, a = FIELD[0], 42 + int(40 * d)          # clearer in the middle, denser to the edge
                im.putpixel((x, y), c + (a,))
            elif y <= FIELD_BASE + 5:                           # the ring on the floor (an ellipse)
                ey = (y - FIELD_BASE - 2.5) / 3.0
                d = dx * dx + ey * ey
                if 0.82 < d <= 1.0:
                    im.putpixel((x, y), FIELD[1] + (130,))
    return im


# --- (27.11, Filip) the machines next to it: little copies of the core (the lights tell them apart) ---------------
MINI_W, MINI_H = 30, 28
MINI_LIGHTS = {1: GREEN, 2: AMBER, 3: RED}


def mini(kind=1, frame=0):
    """assembly_machine_<kind>: a small mauve box with a copper funnel, a chimney puffing, a porthole, a light."""
    cv = Canvas()
    cv.im = Image.new("RGBA", (MINI_W, MINI_H))
    global W, H
    keep = (W, H)
    W, H = MINI_W, MINI_H
    try:
        for y in range(22, 28):                                 # shadow
            for x in range(2, 29):
                dx, dy = (x + 0.5 - 15.5) / 13.0, (y + 0.5 - 24.5) / 2.6
                if dx * dx + dy * dy < 1:
                    cv.put(x, y, SHADOW[:3], SHADOW[3])
        pipe_v(cv, 2, 15, 23, 3)                                # a pipe down to the floor (left)
        joint(cv, 1, 17, 5, 2)
        box(cv, 4, 10, 26, 24, BODY, top=3)
        rivet(cv, 6, 15); rivet(cv, 23, 15)
        for x in range(6, 24, 4):                               # the copper intake at the bottom
            pass
        box(cv, 8, 19, 22, 24, COPPER, top=1)
        for y in range(21, 24):
            for x in range(10, 21):
                cv.put(x, y, HOLE[0] if y > 21 else HOLE[1])
        for y in range(13, 17):                                 # porthole
            for x in range(15, 21):
                ex, ey = (x + 0.5 - 18) / 3.0, (y + 0.5 - 15) / 2.0
                d = ex * ex + ey * ey
                if d <= 1:
                    cv.put(x, y, COPPER[0] if d > 0.6 else (GLASS[2] if ex + ey < -0.2 else GLASS[1]))
        pal = MINI_LIGHTS[kind]                                 # the light (blinks)
        lit = 1 if (frame + kind) % 4 != 0 else 0
        for x in (8, 9, 10, 11):
            cv.put(x, 13, ANNEX[0]); cv.put(x, 16, ANNEX[0])
        for y in (14, 15):
            cv.put(8, y, ANNEX[0]); cv.put(11, y, ANNEX[0])
            cv.put(9, y, pal[lit]); cv.put(10, y, pal[lit] if y == 15 else (pal[1] if lit else pal[0]))
        pipe_v(cv, 22, 4, 11, 3)                                # chimney with a knob
        ball(cv, 23.5, 3.5, 1.7)
        funnel(cv, 13.5, 2, 10, 4.0, 1.8, frame=frame % 4)
        for k in range(kind - 1):                               # 2, 3: more warning stripes on the top edge
            for x in range(6 + k * 3, 8 + k * 3):
                cv.put(x, 11, AMBER[1] if (x // 1) % 2 else ANNEX[0])
        puff(cv, 23.5 + (frame % 2) * 0.5, 1.5 - frame * 0.4, 1.2 + frame * 0.2, STEAM, 230 - frame * 45)
    finally:
        W, H = keep
    return cv.im


for _k in range(FRAMES):
    SPRITES[f"assembly_line_field{_k + 1}"] = (lambda k: lambda: field(k))(_k)


MACHINE_SPRITES = {}             # -> assets/img/combat/enemies
for _kind in (1, 2, 3):
    MACHINE_SPRITES[f"assembly_machine_{_kind}"] = (lambda kd: lambda: mini(kd, 0))(_kind)
    for _k in range(FRAMES):
        MACHINE_SPRITES[f"assembly_machine_{_kind}_idle{_k + 1}"] = (lambda kd, k: lambda: mini(kd, k))(_kind, _k)

if __name__ == "__main__":
    # py tools/make_assembly_line.py <bosses folder> <enemies folder>
    for folder, sprites in ((sys.argv[1], SPRITES), (sys.argv[2], MACHINE_SPRITES)):
        for name, make in sprites.items():
            im = make(); im.save(f"{folder}/{name}.png"); print(name, im.size)
