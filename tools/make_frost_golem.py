# Frost Golem, the Tundra's boss (pixel art 1:4, 27.11) -> assets/img/combat/bosses.
# (27.11, Filip - after his reference picture) a hulking golem built of FACETED CHUNKS: a small head sunk between
# huge shoulders, a broad chest, long arms of chunks ending in big fists near the ground, short wide legs, crystal
# spikes on the shoulders, head and back, angry eyes. Its material changes with the phases:
#   F1 stone with a little ice (the spikes are rock shards); F2 stone split by glowing ice cracks, more faces ice,
#   the spikes ice; F3 mostly ice - only some faces still stone - with dark blue cracks running through it (27.11).
# Shaded by hand rules, never flat: every chunk is cut into faces (low-poly), each face lit from the top left with
# a little of the chunk's roundness left in it (a soft gradient), the edges between faces catch the light (a thin
# glint on the lit side); ice is lighter and glints more; outlines are each material's darkest shade (never black).
#   frost_golem.png (56 x 60, facing right a little) + _walk1 .. _walk4 (heavy steps) + _raise (arms up: the swing
#   before a stomp) + _stomp (fists slammed into the ground, snow kicked up)
#   _f2..., _f3...: the phases (+ angrier: F1 yellow eyes, F2 brighter + a frown, F3 orange-red eyes, a deep frown,
#   frosty breath, leaning forward)
#   + every picture as ..._left: facing left, lit from the same side (the top left), not a mirror image.
# Run: py tools/make_frost_golem.py <folder>
import math
import random
import sys
from PIL import Image

W, H = 56, 60
CX = 28.0
LIGHT = (-0.52, -0.66, 0.54)
_l = math.sqrt(sum(c * c for c in LIGHT)); LIGHT = tuple(c / _l for c in LIGHT)
AMBIENT = 0.13
BOUNCE = 0.12                    # cold light from the snow below
YAW = math.radians(22)           # turned this much towards the way it faces
FACETS = 16                      # faces per chunk
ROUND = 0.22                     # how much of the chunk's roundness stays in a face (no flat faces)

STONE = [(34, 36, 50), (58, 62, 80), (82, 88, 106), (108, 114, 132), (136, 142, 158), (166, 172, 186)]
SHARD = [(40, 44, 60), (70, 76, 96), (100, 108, 128), (132, 140, 158), (166, 174, 190), (204, 210, 222)]
ICE = [(30, 74, 132), (58, 124, 190), (96, 170, 226), (142, 208, 244), (192, 236, 252), (238, 252, 255)]
VEIN = [(120, 210, 250), (200, 244, 255)]          # the glowing ice in the cracks (F2)
DEEP_VEIN = [(22, 52, 104), (38, 82, 146)]         # (27.11) F3: darker blue cracks, through the ice too
SHADOW = (20, 28, 48, 100)
EYES = {1: [(214, 170, 40), (255, 238, 120)],     # (rim, core)
        2: [(240, 200, 60), (255, 252, 210)],
        3: [(230, 90, 50), (255, 214, 170)]}
BREATH = (226, 240, 252)
ICE_SHARE = {1: 0.10, 2: 0.24, 3: 0.78}           # the share of a chunk's faces that are ice, by phase


def lit(n):
    d = n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2]
    return max(0.0, d) + AMBIENT + BOUNCE * max(0.0, n[1])


def ramp(colours, t, lowest=1):
    i = lowest + int(round(max(0.0, min(1.0, t)) * (len(colours) - 1 - lowest)))
    return colours[i]


def norm(v):
    l = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / l for c in v)


def dot(a, b):
    return sum(a[i] * b[i] for i in range(3))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def noise(x, y, seed=0):
    def h(i, j):
        return ((i * 73856093) ^ (j * 19349663) ^ (seed * 83492791)) % 1000 / 1000.0
    i, j = math.floor(x), math.floor(y)
    fx, fy = x - i, y - j
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, c, d = h(i, j), h(i + 1, j), h(i, j + 1), h(i + 1, j + 1)
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy


def facet_dirs(seed):
    """FACETS directions spread over a sphere (a jittered spiral), turned at random: the chunk's faces."""
    rng = random.Random(seed)
    out = []
    for i in range(FACETS):
        y = 1 - 2 * (i + 0.5) / FACETS
        r = math.sqrt(1 - y * y)
        a = i * 2.39996 + rng.uniform(-0.35, 0.35)
        out.append(norm((math.cos(a) * r + rng.uniform(-0.15, 0.15), y, math.sin(a) * r + rng.uniform(-0.15, 0.15))))
    return out


# --- shapes -----------------------------------------------------------------------------------------------------
class Chunk:
    """A faceted rock / ice chunk: an ellipsoid whose surface is cut into flat-ish faces."""
    def __init__(self, c, r, seed, kind="body", tag=None):
        self.c, self.r, self.seed, self.kind, self.tag = c, r, seed, kind, tag
        self.dirs = facet_dirs(seed)

    def hit(self, x, y):
        cx, cy, cz = self.c
        rx, ry, rz = self.r
        dx, dy = (x - cx) / rx, (y - cy) / ry
        q = 1 - dx * dx - dy * dy
        if q <= 0:
            return None
        # faces cut the ellipsoid a little: a pixel near the rim is "outside" where a face planes it off
        dz = math.sqrt(q)
        smooth = norm((dx / rx, dy / ry, dz / rz))
        best = max(range(FACETS), key=lambda i: dot(smooth, self.dirs[i]))
        face = self.dirs[best]
        if dot(smooth, face) < 0.80 and q < 0.10:      # trim the rim: a chunk is not a perfect ellipse
            return None
        n = norm(tuple(face[i] * (1 - ROUND) + smooth[i] * ROUND for i in range(3)))
        return cz + dz * rz, n, best


class Spike:
    """A crystal spike: six sides from `base` to `tip`."""
    def __init__(self, base, tip, radius, seed):
        self.kind, self.tag, self.seed = "spike", None, seed
        self.base, self.tip, self.radius = base, tip, radius
        ax = tuple(tip[i] - base[i] for i in range(3))
        self.length = math.sqrt(sum(a * a for a in ax))
        self.axis = tuple(a / self.length for a in ax)
        up = (0.0, 0.0, 1.0) if abs(self.axis[2]) < 0.9 else (1.0, 0.0, 0.0)
        self.u = norm(cross(self.axis, up))
        self.v = cross(self.axis, self.u)

    def inside(self, p):
        d = tuple(p[i] - self.base[i] for i in range(3))
        t = dot(d, self.axis) / self.length
        if not 0 <= t <= 1:
            return None
        a, b = dot(d, self.u), dot(d, self.v)
        phi = math.atan2(b, a)
        facet = math.pi / 3
        local = ((phi + facet / 2) % facet) - facet / 2
        r = math.hypot(a, b) * math.cos(local)
        limit = self.radius * (1 - ((t - 0.6) / 0.4) ** 1.2) if t > 0.6 else self.radius * (0.85 + 0.15 * t / 0.6)
        return (t, phi) if r <= limit else None

    def hit(self, x, y):
        r = self.radius + 0.5
        if not (min(self.base[0], self.tip[0]) - r <= x <= max(self.base[0], self.tip[0]) + r and
                min(self.base[1], self.tip[1]) - r <= y <= max(self.base[1], self.tip[1]) + r):
            return None
        z = max(self.base[2], self.tip[2]) + r
        while z > min(self.base[2], self.tip[2]) - r:
            got = self.inside((x, y, z))
            if got:
                t, phi = got
                side = round(phi / (math.pi / 3))
                a = side * math.pi / 3
                n_side = tuple(self.u[i] * math.cos(a) + self.v[i] * math.sin(a) for i in range(3))
                n = norm(tuple(n_side[i] + self.axis[i] * (0.8 if t > 0.6 else 0.05) for i in range(3)))
                return z, n, side * 2 + (1 if t > 0.6 else 0)
            z -= 0.25
        return None


# --- the poses --------------------------------------------------------------------------------------------------
POSES = {
    "":       {},
    "_walk1": {"step": 1.0, "bob": 1.0},
    "_walk2": {"step": 0.0, "bob": -0.7},
    "_walk3": {"step": -1.0, "bob": 1.0},
    "_walk4": {"step": 0.0, "bob": -0.7},
    "_raise": {"raise": True},
    "_stomp": {"stomp": True},
}


def build(pose, phase, f):
    """The chunks, built facing you (x across, y down, z towards you), then turned YAW towards its side."""
    p = POSES[pose]
    step, bob = p.get("step", 0.0), p.get("bob", 0.0)
    up, stomp = p.get("raise", False), p.get("stomp", False)
    sink = 3.0 if stomp else (-1.0 if up else 0.0)
    lean = 2.0 if phase == 3 else 0.0
    cs, sn = math.cos(YAW), math.sin(YAW)
    T = lambda q: (CX + f * (q[0] * cs + q[2] * sn), q[1], -q[0] * sn + q[2] * cs)
    seed = iter(range(1000))
    shapes = []
    add = lambda c, r, **kw: shapes.append(Chunk(T(c), r, next(seed), **kw))
    # legs: short and wide apart
    for side in (-1, 1):
        stride = step * side * 3.0
        add((side * 8.0, 45.5 + bob * 0.5 + sink * 0.5, stride * 0.4), (5.6, 5.0, 5.4))
        add((side * 9.0, 53.0 - (1.0 if stride > 0 else 0.0), stride + 1.0), (6.4, 4.0, 6.2))
    # hips, belly, chest
    ty = 27.0 + bob + sink
    add((0.0, 40.0 + bob + sink, 0.0), (10.0, 5.0, 7.5))
    add((0.0, ty + 7.5, lean * 0.5), (9.5, 6.5, 8.0))
    add((-4.5, ty, lean), (8.5, 8.5, 8.5), tag="chest")
    add((4.5, ty, lean), (8.5, 8.5, 8.5), tag="chest")
    # the head, small and low between the shoulders
    head = Chunk(T((0.0, 15.5 + bob + sink + lean, 4.5 + lean)), (5.4, 5.0, 5.2), next(seed), tag="head")
    shapes.append(head)
    # shoulders, arms of chunks, big fists
    for side in (-1, 1):
        sh = (side * 14.5, ty - 6.5, lean * 0.5)
        add(sh, (8.0, 7.2, 7.6), tag="shoulder")
        swing = -step * side * 3.2
        if up:                                         # the swing: both fists high over the head
            elbow, fore, fist = (side * 18.5, ty - 13.0, 0.0), (side * 15.5, ty - 19.0, 2.0), (side * 10.5, 7.5, 3.0)
        elif stomp:                                    # slammed into the ground in front
            elbow, fore, fist = (side * 16.0, ty + 4.0, 5.0), (side * 13.0, ty + 13.0, 9.0), (side * 9.5, 52.5, 12.0)
        else:
            elbow, fore, fist = (side * 19.0, ty + 2.5, swing * 0.4), (side * 20.0, ty + 11.0, swing * 0.8), \
                (side * 20.0, 48.5 + bob * 0.4, 1.5 + swing)
        add(elbow, (4.8, 5.2, 4.8))
        add(fore, (5.0, 5.4, 5.0))
        add(fist, (6.6, 6.0, 6.4), tag="fist")
    # crystal spikes: on the shoulders, the head and the back
    spikes = [((-15.0, ty - 12.0, -1.0), [(-0.3, -1.0, -0.1, 10.0), (-0.9, -0.6, 0.0, 7.0), (0.25, -1.0, -0.4, 6.0)]),
              ((15.0, ty - 12.0, -1.0), [(0.3, -1.0, -0.1, 10.0), (0.9, -0.6, 0.0, 7.0), (-0.25, -1.0, -0.4, 6.0)]),
              ((0.0, 11.0 + bob + sink + lean, 2.0 + lean), [(0.0, -1.0, -0.2, 5.5), (-0.6, -0.9, -0.3, 4.0),
                                                            (0.6, -0.9, -0.3, 4.0)]),
              ((-6.0, ty - 6.0, -7.0), [(-0.2, -1.0, -0.6, 8.0), (-0.7, -0.7, -0.6, 6.0)]),
              ((6.0, ty - 6.0, -7.0), [(0.2, -1.0, -0.6, 8.0), (0.7, -0.7, -0.6, 6.0)])]
    for base, dirs in spikes:
        for dx, dy, dz, size in dirs:
            d = norm((dx, dy, dz))
            tip = tuple(base[i] + d[i] * size for i in range(3))
            shapes.append(Spike(T(base), T(tip), 1.7 + size * 0.09, next(seed)))
    return shapes, head, stomp


# --- painting ---------------------------------------------------------------------------------------------------
def material(shape, face, phase):
    """'stone' / 'ice' / 'shard' for a face of a chunk (the same face keeps its material in every pose)."""
    if shape.kind == "spike":
        return "shard" if phase == 1 else "ice"
    v = ((shape.seed * 7919 + face * 104729) % 1000) / 1000.0
    return "ice" if v < ICE_SHARE[phase] else "stone"


def render(pose, phase, f):
    shapes, head, stomp = build(pose, phase, f)
    info = {}
    for y in range(H):
        for x in range(W):
            best = None
            for s in shapes:
                h = s.hit(x + 0.5, y + 0.5)
                if h and (best is None or h[0] > best[0][0]):
                    best = (h, s)
            if best:
                (z, n, face), s = best
                info[(x, y)] = (z, n, face, s, material(s, face, phase))
    return info, head, stomp


def paint(info, phase):
    im = Image.new("RGBA", (W, H))
    for (x, y), (z, n, face, s, mat) in info.items():
        shade = lit(n)
        colours = {"stone": STONE, "ice": ICE, "shard": SHARD}[mat]
        if mat == "stone":
            shade += (noise(x * 0.7, y * 0.7, s.seed) - 0.5) * 0.16          # the rock's grain
            if phase == 2 and vein(x, y, s):                                  # F2: glowing ice in the cracks
                im.putpixel((x, y), VEIN[0 if shade < 0.8 else 1] + (255,))
                continue
        else:
            shade += 0.08
        if phase == 3 and s.kind != "spike" and vein(x, y, s):                 # F3: dark blue cracks everywhere
            im.putpixel((x, y), DEEP_VEIN[0 if shade < 0.75 else 1] + (255,))
            continue
        colour = ramp(colours, shade)
        # the edge between two faces catches the light (on its lit side)
        for nx, ny in ((x - 1, y), (x, y - 1)):
            other = info.get((nx, ny))
            if other and other[3] is s and other[2] != face and lit(n) > lit(other[1]):
                colour = ramp(colours, shade + (0.35 if mat != "stone" else 0.2))
                break
        im.putpixel((x, y), colour + (255,))
    # outlines: the material's darkest shade; a chunk behind another darkens a little along the edge
    for (x, y), (z, n, face, s, mat) in info.items():
        dark = {"stone": STONE, "ice": ICE, "shard": SHARD}[mat]
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            other = info.get((nx, ny))
            if other is None:
                if 0 <= nx < W and 0 <= ny < H:
                    im.putpixel((nx, ny), dark[0] + (255,))
            elif other[3] is not s and other[0] > z + 1.6 and other[3].kind != "spike":
                im.putpixel((x, y), dark[1] + (255,))
    return im


def vein(x, y, s):
    """Thin branching cracks: where a noise field crosses its middle (per chunk, so they don't line up)."""
    a = noise(x * 0.2 + s.seed * 3.1, y * 0.2, s.seed)
    return abs(a - 0.5) < 0.035


def face(im, info, head, phase, f):
    """Eyes, a brow (frowning from F2), a mouth slit and in F3 frosty breath - on the head's front."""
    cx, cy, cz = head.c
    rx, ry, rz = head.r
    rim, core = EYES[phase]
    cs, sn = math.cos(YAW), math.sin(YAW)
    on_head = lambda q: q in info and info[q][3] is head

    def spot(u, v):
        lz = math.sqrt(max(0.0, 1 - u * u - v * v))
        return int(cx + f * (u * rx * cs + lz * rz * sn)), int(cy + v * ry)

    for u in (-0.42, 0.42):
        ex, ey = spot(u, -0.05)
        inward = 1 if (u < 0) == (f > 0) else -1       # towards the nose, on the screen
        eye = [(ex, ey), (ex + inward, ey)]
        for q in eye:
            if on_head(q):
                im.putpixel(q, core + (255,))
        for q in ((ex, ey + 1), (ex + inward, ey + 1)):
            if on_head(q):
                im.putpixel(q, rim + (255,))
        # the brow: always a dark ledge; from F2 it slants down to the nose (angry)
        for k, dx in enumerate((-inward, 0, inward, 2 * inward)):
            slant = (1 if k >= 2 else 0) if phase >= 2 else 0
            if phase == 3 and k == 0:
                slant = -1
            q = (ex + dx, ey - 2 + slant)
            if on_head(q) and q not in eye:
                im.putpixel(q, STONE[0] + (255,) if phase < 3 else ICE[0] + (255,))
    mx, my = spot(0.05, 0.55)
    for dx in range(-1, 3 if phase == 3 else 2):
        q = (mx + dx, my)
        if on_head(q):
            im.putpixel(q, (40, 34, 52, 255))
    if phase == 3:                                       # frosty breath drifting forward and up
        for dx, dy, a in ((3, 0, 170), (4, -1, 150), (5, -1, 130), (6, -2, 110), (5, -2, 90), (7, -3, 80),
                          (8, -3, 60), (8, -4, 40)):
            q = (mx + f * dx, my + dy)
            if 0 <= q[0] < W and 0 <= q[1] < H and q not in info:
                im.putpixel(q, BREATH + (a,))


def ground(im, info, stomp, f):
    for y in range(H - 6, H):
        for x in range(W):
            dx, dy = (x + 0.5 - CX) / 25.0, (y + 0.5 - (H - 3.0)) / 3.0
            if dx * dx + dy * dy < 1 and im.getpixel((x, y))[3] == 0:
                im.putpixel((x, y), SHADOW)
    if stomp:                                          # snow and ice bits kicked up round the fists
        rng = random.Random(4)
        for _ in range(60):
            a = rng.uniform(math.pi * 1.0, math.pi * 2.0)
            r = rng.uniform(4, 15)
            for side in (-1, 1):
                x = int(CX + f * (side * 9.5 * math.cos(YAW) + 12 * math.sin(YAW)) + math.cos(a) * r * 0.9)
                y = int(54 + math.sin(a) * r * 0.55)
                if 0 <= x < W and 0 <= y < H and (x, y) not in info:
                    im.putpixel((x, y), ICE[rng.randint(3, 5)] + (rng.choice((140, 200, 255)),))


def golem(pose="", phase=1, left=False):
    f = -1 if left else 1
    info, head, stomp = render(pose, phase, f)
    im = paint(info, phase)
    face(im, info, head, phase, f)
    ground(im, info, stomp, f)
    return im


SPRITES = {}
for _phase, _tag in ((1, ""), (2, "_f2"), (3, "_f3")):
    for _pose in POSES:
        for _left in (False, True):
            SPRITES[f"frost_golem{_tag}{_pose}{'_left' if _left else ''}"] = \
                (lambda q, ph, l: lambda: golem(q, ph, l))(_pose, _phase, _left)

if __name__ == "__main__":
    for name, make in SPRITES.items():
        im = make(); im.save(f"{sys.argv[1]}/{name}.png"); print(name, im.size)
