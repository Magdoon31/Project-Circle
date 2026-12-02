# The Mascot, the Lunapark's (optional) boss of the song fight (pixel art 1:4, 26.11) -> assets/img/combat/bosses.
# (26.11, Filip) a clown: sweet, but a little unsettling - (27.11) pink and maroon, slim, longer arms. A cream painted face with pink diamonds round
# small, fixed eyes, a glossy pink nose, a painted smile a bit too wide; tufts of pink candy-floss hair, a little gold
# cone hat with pink stripes and a pompom, a frilled pink collar, a round gold suit with pink pompom buttons, cream
# gloves and big pink shoes.
# Shaded by hand rules, never flat: the clown is built from round 3D shapes (the head a sphere, the suit an egg, the
# hat a cone, the collar a scalloped ring...) and every pixel is lit from the top left on its own shape, then painted
# with that part's colour ramp; the parts are outlined in their own darkest shade (never black) and where one part
# stands in front of another the one behind darkens a little along the edge.
#   mascot.png (40 x 48) + _sway1 / _sway2 (leaning left / right: it sways to the beat)
#   + _leap (crouching before a jump and as it lands) + _fly (stretched up in the air, arms up)
#   + _spin1 .. _spin8 (arms out, turning round once: 1 faces you, 3 its right side, 5 its back, 7 its left side)
#   + every picture again as mascot_dark...: from bar 44 of the song its make-up runs (streaks under the eyes, the
#   smile smeared and dripping at the corners, the eyes tired)
#   + mascot_shadow.png: its shadow on the floor, drawn apart (it stays on the ground while the clown jumps)
# Front-facing (it turns only in the spin), so no _left pictures are needed.
# Run: py tools/make_mascot.py <folder>
import math
import sys
from PIL import Image

W, H = 40, 48
CX = 20.0                        # the clown's middle (art px); it stands with its shoes at FEET
FEET = 46.0
LIGHT = (-0.52, -0.66, 0.54)     # from the top left, towards you (x right, y down, z out)
_l = math.sqrt(sum(c * c for c in LIGHT)); LIGHT = tuple(c / _l for c in LIGHT)
AMBIENT = 0.16
BOUNCE = 0.10                    # a little warm light from the floor on the undersides

# colour ramps, darkest first (the first one is that part's outline)
# (27.11, Filip) darker: pink-maroon like the song's floor (63, 0, 28), a little lighter so it stands out on it
FACE = [(72, 24, 44), (140, 90, 106), (182, 136, 146), (208, 172, 176), (226, 198, 198), (240, 220, 214)]
GOLD = [(38, 4, 18), (66, 8, 32), (88, 12, 44), (110, 20, 58), (134, 34, 74), (158, 52, 92)]   # the suit: maroon
PINK = [(62, 6, 34), (112, 22, 66), (152, 40, 94), (186, 64, 122), (212, 98, 150), (232, 140, 180)]
HAIR = [(66, 8, 38), (114, 26, 72), (154, 48, 102), (188, 78, 132), (216, 118, 164)]
NOSE = [(72, 4, 32), (132, 14, 58), (178, 30, 84), (212, 62, 120), (240, 132, 172)]
GLOVE = [(78, 40, 58), (150, 116, 126), (190, 162, 166), (212, 190, 190), (230, 212, 208)]
PAINT = [(84, 8, 44), (134, 24, 76), (178, 48, 110), (208, 86, 146)]          # the diamonds and the smile
EYE, EYE_SHINE = (40, 12, 30), (250, 232, 236)
MOUTH = (64, 10, 36)
BLUSH = (204, 120, 140)
RUN = [(58, 16, 52), (92, 32, 84), (122, 56, 108)]                            # runny make-up (dark part)
SHADOW = (26, 0, 12, 110)

OUTLINE = {"face": FACE[0], "hair": HAIR[0], "hat": GOLD[0], "pompom": PINK[0], "collar": PINK[0],
           "suit": GOLD[0], "button": PINK[0], "arm": GOLD[0], "glove": GLOVE[0], "leg": GOLD[0],
           "shoe": PINK[0], "nose": NOSE[0], "cuff": PINK[0]}
RAMP = {"face": FACE, "hair": HAIR, "hat": GOLD, "pompom": PINK, "collar": PINK, "suit": GOLD, "button": PINK,
        "arm": GOLD, "glove": GLOVE, "leg": GOLD, "shoe": PINK, "nose": NOSE, "cuff": PINK}
GLOSSY = {"nose", "button", "pompom", "shoe"}
SMALL_PARTS = {"nose", "button", "pompom"}      # no dark edge round these on the part behind
SPIN_FRAMES = 8
SUIT_R = (6.9, 8.4, 6.3)          # (27.11) slimmer than before (8.6, 8.6, 7.6)
SHOULDER_X = 6.0
DOTS = [(-0.62, -0.36), (0.66, -0.18), (-0.30, 0.42), (0.42, 0.52), (1.55, 0.10), (-1.50, 0.05),
        (2.45, -0.30), (-2.40, 0.40), (3.14, 0.20)]    # (angle round the suit, height -1..1)


def lit(n):
    d = n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2]
    return max(0.0, d) + AMBIENT + BOUNCE * max(0.0, n[1])


def gloss(n):
    """A tight highlight: the light reflected straight at you."""
    d = n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2]
    rz = 2 * d * n[2] - LIGHT[2]
    return max(0.0, rz) ** 14


def ramp(colours, t, lowest=1):
    i = lowest + int(round(max(0.0, min(1.0, t)) * (len(colours) - 1 - lowest)))
    return colours[i]


def norm(v):
    l = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / l for c in v)


# --- the shapes -------------------------------------------------------------------------------------------------
class Ellipsoid:
    """Radii (rx, ry, rz) in its own frame, turned by `yaw` round the upright axis."""
    def __init__(self, part, c, r, yaw=0.0, **extra):
        self.part, self.c, self.r, self.yaw = part, c, r, yaw
        self.extra = extra

    def hit(self, x, y):
        """(z of the front surface, normal) where the view ray through (x, y) meets it, or None."""
        cx, cy, cz = self.c
        rx, ry, rz = self.r
        cs, sn = math.cos(self.yaw), math.sin(self.yaw)
        dy = (y - cy) / ry
        if abs(dy) >= 1:
            return None
        # a point (x, y, z): local lx = (x-cx)cs + (z-cz)sn ; lz = -(x-cx)sn + (z-cz)cs
        px = x - cx
        a = (sn / rx) ** 2 + (cs / rz) ** 2
        b = 2 * (px * cs * sn / rx ** 2 - px * sn * cs / rz ** 2)
        c = (px * cs / rx) ** 2 + (px * sn / rz) ** 2 + dy * dy - 1
        disc = b * b - 4 * a * c
        if disc < 0:
            return None
        t = (-b + math.sqrt(disc)) / (2 * a)          # the larger z: the front
        z = cz + t
        lx, lz = px * cs + t * sn, -px * sn + t * cs
        gx, gy, gz = lx / rx ** 2, (y - cy) / ry ** 2, lz / rz ** 2
        n = norm((gx * cs - gz * sn, gy, gx * sn + gz * cs))
        return z, n, (lx / rx, dy, lz / rz)


class Cone:
    """The hat: a cone standing on (base_x, base_y), its tip `height` up, leaning `lean` px sideways at the tip."""
    def __init__(self, part, base, radius, height, lean, cz, yaw):
        self.part, self.base, self.radius, self.height, self.lean, self.cz, self.yaw = \
            part, base, radius, height, lean, cz, yaw

    def hit(self, x, y):
        bx, by = self.base
        t = (by - y) / self.height                      # 0 at the base .. 1 at the tip
        if not 0 <= t <= 1:
            return None
        ax = bx + self.lean * t * math.cos(self.yaw)
        az = self.cz - self.lean * t * math.sin(self.yaw)
        r = self.radius * (1 - t)
        dx = x - ax
        if abs(dx) >= r:
            return None
        dz = math.sqrt(r * r - dx * dx)
        n = norm((dx / r, -self.radius / self.height, dz / r))
        phi = math.atan2(dx, dz) - self.yaw              # the angle round the hat (turns with the clown)
        return az + dz, n, (phi, t)


class Collar:
    """A frilled ring: a flat disc whose edge goes in and out in scallops."""
    def __init__(self, part, c, radius, thick, yaw, scallops=9):
        self.part, self.c, self.radius, self.thick, self.yaw, self.scallops = part, c, radius, thick, yaw, scallops

    def edge(self, phi):
        return self.radius * (1 + 0.09 * math.cos(self.scallops * (phi - self.yaw)))

    def inside(self, x, y, z):
        cx, cy, cz = self.c
        rho = math.hypot(x - cx, z - cz)
        R = self.edge(math.atan2(x - cx, z - cz))
        if rho >= R:
            return False
        return abs(y - cy) <= self.thick * math.sqrt(1 - (rho / R) ** 2) + 0.3 * math.cos(
            self.scallops * (math.atan2(x - cx, z - cz) - self.yaw)) * (rho / R) ** 4

    def hit(self, x, y):
        cx, cy, cz = self.c
        top = cz + self.radius * 1.12
        z = top
        while z > cz - self.radius * 1.12:
            if self.inside(x, y, z):
                e = 0.25
                n = norm((self.f(x + e, y, z) - self.f(x - e, y, z), self.f(x, y + e, z) - self.f(x, y - e, z),
                          self.f(x, y, z + e) - self.f(x, y, z - e)))
                phi = math.atan2(x - cx, z - cz) - self.yaw
                return z, tuple(-c for c in n), (phi, math.hypot(x - cx, z - cz) / self.radius)
            z -= 0.2
        return None

    def f(self, x, y, z):
        return 0.0 if self.inside(x, y, z) else 1.0


def rot(v, yaw):
    """Turn a point (x, y, z), given relative to the clown's middle axis, round the upright axis."""
    x, y, z = v
    cs, sn = math.cos(yaw), math.sin(yaw)
    return (CX + x * cs + z * sn, y, -x * sn + z * cs)


def limb(part, a, b, r0, r1, yaw, steps=9):
    """An arm / leg as a row of spheres from a to b (relative points), thinning from r0 to r1."""
    out = []
    for i in range(steps + 1):
        t = i / steps
        p = tuple(a[k] + (b[k] - a[k]) * t for k in range(3))
        r = r0 + (r1 - r0) * t
        out.append(Ellipsoid(part, rot(p, yaw), (r, r, r)))
    return out


# --- the poses --------------------------------------------------------------------------------------------------
# relative points: x right, y down (absolute), z towards you; the arms' hands and the body's squash per pose
POSES = {
    "":        {"lean": 0.0},
    "_sway1":  {"lean": -1.0},
    "_sway2":  {"lean": 1.0},
    "_leap":   {"squash": 0.84, "arms": "down", "mood": "squeeze"},
    "_fly":    {"stretch": 1.07, "arms": "up", "legs": "tucked", "mood": "wide"},
}
for k in range(SPIN_FRAMES):
    POSES[f"_spin{k + 1}"] = {"yaw": k * math.tau / SPIN_FRAMES, "arms": "out"}

LEAN_DEG = 5.0                   # how far it leans while swaying


def build(pose):
    p = POSES[pose]
    yaw = p.get("yaw", 0.0)
    shapes = []
    # head + hair
    shapes.append(Ellipsoid("face", rot((0, 15.0, 0), yaw), (8.4, 8.0, 8.2), yaw, head=True))
    for sx in (-1, 1):
        for (hx, hy, hz, hr) in ((7.6, 12.6, -1.0, 3.4), (8.8, 16.8, -1.6, 3.0), (5.8, 9.4, -2.0, 2.9),
                                 (6.0, 19.6, -3.0, 2.4)):
            shapes.append(Ellipsoid("hair", rot((sx * hx, hy, hz), yaw), (hr, hr * 0.92, hr), yaw))
    shapes.append(Ellipsoid("hair", rot((0, 13.0, -4.4), yaw), (6.4, 6.6, 4.0), yaw))     # the hair at the back
    shapes.append(Ellipsoid("nose", rot((0, 16.0, 7.7), yaw), (1.9, 1.8, 1.9), yaw))
    # the hat (leaning a little to its left = your right)
    shapes.append(Cone("hat", (CX, 8.6), 4.6, 8.0, 1.8, 0.0, yaw))
    tip = rot((1.8, 0.0, 0), yaw)
    shapes.append(Ellipsoid("pompom", (tip[0], 0.9, tip[2]), (1.9, 1.8, 1.9), yaw))
    # collar, suit, buttons
    shapes.append(Collar("collar", (CX, 24.2, 0.0), 8.6, 2.1, yaw))
    shapes.append(Ellipsoid("suit", rot((0, 32.0, 0), yaw), SUIT_R, yaw, suit=True))
    for by in (28.0, 32.0, 36.0):
        d = 32.0 - by
        z = SUIT_R[2] * math.sqrt(max(0.0, 1 - (d / SUIT_R[1]) ** 2)) + 0.3
        shapes.append(Ellipsoid("button", rot((0, by, z), yaw), (1.4, 1.3, 1.2), yaw))
    # arms
    arms = p.get("arms", "rest")
    for sx in (-1, 1):
        shoulder = (sx * SHOULDER_X, 26.0, 0.0)
        hand = {"rest": (sx * 10.0, 35.4, 1.2), "down": (sx * 9.4, 37.8, 2.0), "up": (sx * 9.4, 13.4, 0.6),
                "out": (sx * 15.8, 26.8, 0.0)}[arms]      # (27.11) a little longer
        arm = limb("arm", shoulder, hand, 2.4, 2.0, yaw)
        for piece in arm[-2:]:                       # a frilled pink cuff at the wrist
            piece.part = "cuff"
            piece.r = tuple(r * 1.12 for r in piece.r)
        shapes += arm
        shapes.append(Ellipsoid("glove", rot(tuple(hand[k] + (sx * 0.8 if k == 0 else 0) for k in range(3)), yaw),
                                (2.5, 2.4, 2.5), yaw))
    # legs + shoes
    tucked = p.get("legs") == "tucked"
    for sx in (-1, 1):
        top, foot = (sx * 2.8, 38.5, 0.0), (sx * (3.0 if not tucked else 2.5), 43.4 if not tucked else 41.6, 0.4)
        leg = limb("leg", top, foot, 2.2, 1.9, yaw, steps=5)
        leg[-1].part = "cuff"                         # ... and at the ankle
        leg[-1].r = tuple(r * 1.15 for r in leg[-1].r)
        shapes += leg
        shapes.append(Ellipsoid("shoe", rot((sx * 3.9, foot[1] + 1.6, 1.8), yaw), (3.2, 1.9, 4.3), yaw))
    return shapes, p


def transform(x, y, p):
    """Screen (art) px -> the point in the clown's own straight, unsquashed space (lean, squash, stretch)."""
    lean = math.radians(LEAN_DEG * p.get("lean", 0.0))
    if lean:                                         # leaning round its feet
        dx, dy = x - CX, y - FEET
        cs, sn = math.cos(-lean), math.sin(-lean)
        x, y = CX + dx * cs - dy * sn, FEET + dx * sn + dy * cs
    k = p.get("squash")
    if k:                                            # squashed down onto its feet, wider
        x, y = CX + (x - CX) * k, FEET - (FEET - y) / k * 1.0
        y = FEET - (FEET - y) * 1.0
    s = p.get("stretch")
    if s:
        x, y = CX + (x - CX) * s, FEET - (FEET - y) / s
    return x, y


# --- the face (painted on the head, in the head's own u, v) ------------------------------------------------------
EYES_U, EYES_V = 0.37, -0.20


def face_colour(u, v, base, dark, mood):
    """The painted face at (u, v) on the front of the head (u right, v down, -1..1); `base` = its lit cream."""
    for sx in (-1, 1):
        eu = sx * EYES_U
        du, dv = (u - eu) / 0.21, (v - EYES_V) / 0.40
        if abs(du) + abs(dv) < 1:                    # the pink diamond round the eye
            colour = PAINT[2] if abs(du) + abs(dv) < 0.72 else PAINT[1]
            if dark and dv > 0.2:
                colour = RUN[1]
            if (u - eu) ** 2 / 0.085 ** 2 + (v - EYES_V) ** 2 / 0.15 ** 2 < 1:     # the small, fixed eye
                if mood == "squeeze":
                    return EYE if abs(v - EYES_V) < 0.05 else colour
                if dark and v < EYES_V - 0.02:       # tired: a heavy lid
                    return PAINT[0]
                return EYE
            return colour
        if dark:                                     # the make-up runs down the cheeks
            run = abs(u - eu - sx * 0.02 * (v - EYES_V) * 3) < 0.05 + 0.02 * math.sin(v * 9)
            if run and EYES_V + 0.25 < v < 0.62 - 0.12 * (sx > 0):
                return RUN[0] if v < 0.45 else RUN[2]
    for sx in (-1, 1):                               # blush
        if (u - sx * 0.60) ** 2 + (v - 0.22) ** 2 < 0.12 ** 2:
            return BLUSH
    # the painted smile: a wide arc, a bit too wide for the face
    curve = 0.62 - 0.62 * u * u                     # corners up, reaching far into the cheeks
    thick = 0.07 + 0.06 * (1 - min(1.0, abs(u) / 0.7))
    if abs(u) < 0.78 and abs(v - curve) < thick:
        if abs(u) < 0.34 and abs(v - curve) < 0.035:
            return MOUTH                             # the real mouth: only in the middle
        return PAINT[3] if v < curve else PAINT[2]
    if dark:                                         # smeared: the corners drip down
        for sx in (-1, 1):
            if abs(u - sx * 0.72) < 0.06 and curve < v < curve + 0.34:
                return PAINT[1]
        if abs(u) < 0.7 and curve + thick <= v < curve + thick + 0.07:
            return PAINT[2] if (int(u * 40) % 3) else base
    return base


# --- painting ---------------------------------------------------------------------------------------------------
def render(pose, dark):
    shapes, p = build(pose)
    mood = p.get("mood", "calm")
    yaw = p.get("yaw", 0.0)
    depth, part_of, colour_of = {}, {}, {}
    for y in range(H):
        for x in range(W):
            sx, sy = transform(x + 0.5, y + 0.5, p)
            best = None
            for s in shapes:
                h = s.hit(sx, sy)
                if h and (best is None or h[0] > best[0][0]):
                    best = (h, s)
            if best is None:
                continue
            (z, n, local), s = best
            depth[(x, y)], part_of[(x, y)] = z, s.part
            colour_of[(x, y)] = paint(s, n, local, sx, sy, yaw, dark, mood)
    return depth, part_of, colour_of


def paint(s, n, local, x, y, yaw, dark, mood):
    part = s.part
    shade = lit(n) * 0.95
    colours = RAMP[part]
    if part in GLOSSY and gloss(n) > 0.35:
        return colours[-1]
    if part == "face":
        lx, ly, lz = local
        base = ramp(FACE, shade)
        if lz > 0.15:
            return face_colour(lx, ly, base, dark, mood)
        if lz < -0.05 or ly < -0.55:                 # the back and top of the head: candy-floss hair
            return ramp(HAIR, shade + 0.04 * math.sin(lx * 17 + ly * 13))
        return base
    if part == "hat":
        phi, t = local
        stripe = math.sin(phi * 2 + t * 9.0)         # pink stripes winding up the cone
        if stripe > 0.45:
            return ramp(PINK, shade)
        return ramp(GOLD, shade)
    if part == "collar":
        phi, rho = local
        if math.cos(9 * phi) > 0.25:                 # the frill: pink and cream folds, all round
            return ramp(GLOVE, shade + 0.05)
        return ramp(PINK, shade)
    if part == "suit":
        lx, ly, lz = local
        phi = math.atan2(lx, lz)
        for dot_phi, dot_y in DOTS:                  # pink polka dots, turning with the suit
            d = (((phi - dot_phi + math.pi) % math.tau) - math.pi) * math.sqrt(max(0.0, 1 - ly * ly))
            if d * d / 0.17 ** 2 + (ly - dot_y) ** 2 / 0.14 ** 2 < 1:
                return ramp(PINK, shade + 0.12)
        if abs(ly - 0.62) < 0.07:                    # a gold belt seam: just a darker crease, following the body
            shade -= 0.18
    if part == "cuff":
        return ramp(GLOVE if (int((x + y) * 1.5) % 2) else PINK, shade)
    return ramp(colours, shade)


def to_image(depth, part_of, colour_of):
    im = Image.new("RGBA", (W, H))
    for (x, y), colour in colour_of.items():
        im.putpixel((x, y), colour + (255,))
    for (x, y), part in part_of.items():
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if (nx, ny) not in part_of:
                if 0 <= nx < W and 0 <= ny < H:     # the silhouette: each part's own darkest shade
                    im.putpixel((nx, ny), OUTLINE[part] + (255,))
            elif part_of[(nx, ny)] != part and part_of[(nx, ny)] not in SMALL_PARTS and \
                    depth[(nx, ny)] > depth[(x, y)] + 1.5:
                ramp_ = RAMP[part]                   # a part behind another: a soft dark edge along it
                im.putpixel((x, y), ramp_[1] + (255,))
    return im


def shine(im, pose, dark):
    """A shine in each eye (a fixed, glassy look)."""
    p = POSES[pose]
    if p.get("yaw", 0.0) or p.get("mood") == "squeeze":
        return
    for x in range(W):
        for y in range(H):
            pass
    eyes = [(x, y) for y in range(H) for x in range(W) if im.getpixel((x, y))[:3] == EYE]
    if not eyes:
        return
    for side in (-1, 1):
        mine = [e for e in eyes if (e[0] < CX) == (side < 0)]
        if mine:
            x, y = min(mine, key=lambda e: (e[1], e[0]))
            if not dark:
                im.putpixel((x, y), EYE_SHINE + (255,))


def mascot(pose="", dark=False):
    depth, part_of, colour_of = render(pose, dark)
    im = to_image(depth, part_of, colour_of)
    shine(im, pose, dark)
    return im


def shadow_picture():
    im = Image.new("RGBA", (W, 8))
    for y, half in ((2, 9), (3, 12), (4, 12.5), (5, 11), (6, 7)):
        for x in range(int(CX - half), int(CX + half) + 1):
            edge = abs(x + 0.5 - CX) / half
            a = SHADOW[3] if edge < 0.7 else int(SHADOW[3] * 0.6)
            im.putpixel((x, y), SHADOW[:3] + (a,))
    return im


SPRITES = {}
for _pose in POSES:
    for _dark in (False, True):
        SPRITES[f"mascot{'_dark' if _dark else ''}{_pose}"] = (lambda q, d: lambda: mascot(q, d))(_pose, _dark)
SPRITES["mascot_shadow"] = shadow_picture

if __name__ == "__main__":
    for name, make in SPRITES.items():
        im = make(); im.save(f"{sys.argv[1]}/{name}.png"); print(name, im.size)
