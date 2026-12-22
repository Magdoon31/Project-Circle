# Night Bloom, the Underground Garden's boss (pixel art 1:4, 01.12) -> assets/img/combat/bosses.
# (01.12, Filip - after his reference picture of a lotus) a night lotus floating on two lily pads, thorny vines
# hanging under them, sparkles round it. It blooms, then turns ravenous, phase by phase:
#   F1 half open, a golden seed-pod and stamens inside      F2 wide open, glowing
#   F3 the petals darken, thorny "teeth" show inside        F4 a gaping maw of thorns, thick vines, pink-violet
#   (01.12, Filip) from F3 the pads turn sharp: toothed edges, tears and thin ragged rips
# The petals are set round an upright axis like a real flower (an inner ring of cream ones, an outer ring of pink
# ones), seen a little from above; each is a pointed leaf-shape shaded on its own (lit from the top left, cream at
# the base to a deeper tip, a crease down its middle, a dark edge where it lies over another) - never flat.
#   night_bloom.png (52 x 52) + _idle1 .. _idle4 (the petals breathe, sparkles twinkle) + _shoot (petals flung wide)
#   + _spin1 .. _spin4 (turning round while it sprinkles, the pads swinging a little with it) + _walk1 .. _walk4
#   (floating along: it bobs, the pads tip, the vines trail); _f2..., _f3..., _f4...: the phases.
#   No shadow in the pictures (the game draws the real one's shadow - its copies have none); front-facing: the game
#   never mirrors it (sprites.FRONT_FACING), so the light stays top left.
# Run: py tools/make_night_bloom.py <folder>
import math
import random
import sys
from PIL import Image

W, H = 52, 52
CX, CY = 26.0, 30.0              # the flower's heart (the petals' base)
PITCH = math.radians(28)         # seen this much from above
LIGHT = (-0.55, 0.62, 0.56)      # x right, y UP, z towards you: top left, in front
_l = math.sqrt(sum(c * c for c in LIGHT)); LIGHT = tuple(c / _l for c in LIGHT)

# ramps, darkest (outline) first
PINK = [(92, 20, 54), (150, 40, 88), (196, 66, 118), (226, 104, 146), (244, 146, 176), (252, 190, 206)]
CREAM = [(120, 64, 66), (196, 120, 104), (232, 166, 132), (248, 202, 160), (254, 228, 190), (255, 244, 220)]
DUSK = [(58, 14, 50), (98, 28, 82), (138, 44, 110), (172, 66, 136), (200, 98, 160), (224, 140, 186)]    # F3/F4 outer
BLUSH = [(110, 34, 70), (190, 82, 124), (228, 128, 160), (244, 166, 190), (252, 200, 214), (255, 228, 234)]  # outer, inside
ROSE = [(96, 30, 70), (156, 62, 104), (204, 100, 138), (232, 140, 166), (248, 184, 198), (255, 222, 228)]  # F3/F4 inner
LEAF = [(18, 52, 30), (34, 86, 44), (54, 120, 58), (82, 156, 72), (120, 190, 92), (168, 220, 128)]
VINE = [(16, 40, 26), (30, 66, 38), (46, 96, 50), (70, 128, 64)]
GOLD = [(120, 70, 20), (186, 128, 36), (236, 186, 70), (255, 230, 140)]
THROAT = [(30, 6, 26), (60, 12, 44), (104, 20, 70), (170, 40, 110), (236, 90, 170)]
BONE = [(110, 90, 96), (190, 174, 170), (234, 224, 214), (255, 250, 240)]
SPARK = [(255, 240, 180), (255, 214, 120), (255, 190, 220)]

PHASES = {   # outer / inner petal tilt from upright (deg), colours, what is inside, vines
    1: {"outer": 34, "inner": 14, "out": PINK, "in": CREAM, "heart": "pod", "vines": 3, "thick": 1, "glow": 0},
    2: {"outer": 60, "inner": 30, "out": PINK, "in": CREAM, "heart": "pod", "vines": 3, "thick": 1, "glow": 1},
    3: {"outer": 70, "inner": 44, "out": DUSK, "in": ROSE, "heart": "teeth", "vines": 4, "thick": 1, "glow": 1},
    4: {"outer": 92, "inner": 66, "out": DUSK, "in": ROSE, "heart": "maw", "vines": 5, "thick": 2, "glow": 2},
}
OUTER_N, INNER_N = 8, 6
OUTER_L, INNER_L = 20.0, 15.5    # petal lengths (file px)
OUTER_W, INNER_W = 7.6, 6.4      # half widths
BREATH = [0, 2.5, 4, 2.5]        # deg added to the tilt, frame by frame (idle)
SHOOT_OPEN = 16                  # deg more while it shoots
LEAF_SWING = 9                   # deg: how far the pads turn back and forth while it spins
WALK_BOB = [0, 1, 0, -1]         # px up (walking: floating along)
WALK_LIFT = [0.0, 0.8, 0.0, -0.8]   # px: one pad up, the other down
WALK_SWAY = [0.0, 1.0, 0.0, -1.0]   # px: the vines trailing
SPIN_STEP = 0.25                 # a quarter of an outer petal's step per spin frame (4 frames = one step: seamless)


def norm(v):
    l = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / l for c in v)


def dot(a, b):
    return sum(a[i] * b[i] for i in range(3))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def project(v):
    """A direction / offset in the world (x right, y up, z towards you) -> screen (dx, dy) and depth."""
    x, y, z = v
    cp, sp = math.cos(PITCH), math.sin(PITCH)
    return x, -y * cp + z * sp, z * cp + y * sp


def ramp(colours, t, lowest=1):
    i = lowest + int(round(max(0.0, min(1.0, t)) * (len(colours) - 1 - lowest)))
    return colours[i]


class Petal:
    def __init__(self, azimuth, tilt, length, half, outside, inside, ring):
        self.ring = ring
        a, t = math.radians(azimuth), math.radians(tilt)
        self.axis = (math.sin(t) * math.cos(a), math.cos(t), math.sin(t) * math.sin(a))   # a = 90: towards you
        self.side = (-math.sin(a), 0.0, math.cos(a))                                        # across the petal
        self.length, self.half = length, half
        ax, ay, self.depth = project(self.axis)
        sx, sy, _ = project(self.side)
        self.a2, self.s2 = (ax * length, ay * length), (sx * half, sy * half)
        n = norm(cross(self.side, self.axis))                 # the petal's face
        self.show_inside = n[2] * math.cos(PITCH) + n[1] * math.sin(PITCH) > 0 or self.axis[2] < 0
        self.normal = n if dot(n, (0, math.sin(PITCH), math.cos(PITCH))) > 0 else tuple(-c for c in n)
        self.colours = inside if self.show_inside else outside

    def cover(self, x, y):
        """(u along 0..1, v across -1..1) if the pixel is on the petal, else None."""
        px, py = x - CX, y - CY
        (ax, ay), (sx, sy) = self.a2, self.s2
        det = ax * sy - ay * sx
        if abs(det) < 1e-6:
            return None
        u = (px * sy - py * sx) / det
        v = (ax * py - ay * px) / det
        if not 0.02 <= u <= 1.0:
            return None
        width = (math.sin(math.pi * min(1.0, u ** 0.8))) ** 0.55
        if u > 0.55:
            width *= (1 - (u - 0.55) / 0.45) ** 0.75          # a pointed tip
        if abs(v) > max(width, 0.35 / max(0.2, math.hypot(sx, sy) / 4) * width):
            return None
        return u, v / max(0.05, width)

    def colour(self, u, v):
        lit = dot(self.normal, LIGHT)
        shade = 0.42 + 0.38 * lit + (0.22 if self.show_inside else 0.0) * (1 - u) - 0.25 * u * u
        across = (self.side[0] * LIGHT[0] + self.side[2] * LIGHT[2]) * v
        shade += 0.16 * across
        if abs(v) < 0.14 and 0.08 < u < 0.85:
            shade -= 0.12                                 # the crease down its middle
        if u > 0.82:
            shade -= 0.12                                 # a deeper tip
        if abs(v) > 0.78 and across > 0.05:
            shade += 0.22                                 # its lit edge
        return ramp(self.colours, shade)


def petals(phase, open_extra=0.0, turn=0.0):
    p = PHASES[phase]
    out = []
    step_o, step_i = 360 / OUTER_N, 360 / INNER_N
    for k in range(OUTER_N):
        out.append(Petal(k * step_o + turn * step_o + 90 + step_o / 2, p["outer"] + open_extra, OUTER_L, OUTER_W,
                         p["out"], BLUSH if phase < 3 else p["out"][1:] + [p["out"][-1]], "outer"))
    for k in range(INNER_N):
        out.append(Petal(k * step_i + turn * step_o + 90, p["inner"] + open_extra * 0.8, INNER_L, INNER_W,
                         p["in"], p["in"], "inner"))
    return out


# --- the other parts --------------------------------------------------------------------------------------------
RIPS = [[(-0.62, -0.02), (-0.5, 0.12), (-0.44, 0.04), (-0.33, 0.22), (-0.26, 0.16)],   # (leaf-local, -1..1)
        [(0.28, -0.52), (0.36, -0.38), (0.33, -0.27), (0.45, -0.14)],
        [(0.05, 0.35), (0.14, 0.42), (0.12, 0.55)]]


def torn(x, y, cx, cy, rx, ry):
    """Is (x, y) on one of the rips (a crooked line, about a pixel wide)?"""
    for rip in RIPS:
        pts = [(cx + px * rx, cy + py * ry) for px, py in rip]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            vx, vy = x1 - x0, y1 - y0
            t = max(0.0, min(1.0, ((x - x0) * vx + (y - y0) * vy) / (vx * vx + vy * vy)))
            if math.hypot(x - x0 - vx * t, y - y0 - vy * t) < 0.62:
                return True
    return False


LEAF_SHARP = [(20, 40, 30), (34, 66, 44), (50, 94, 56), (72, 122, 68), (104, 154, 86), (146, 186, 116)]   # F3+
LEAVES = ((180, 0.35), (0, math.pi - 0.35))     # (where round the flower, deg; its notch's angle)
LEAF_R, LEAF_RX, LEAF_RY = 12.5, 11.5, 4.8


def leaves(px, phase, swing=0.0, lift=(0.0, 0.0)):
    """Two lily pads under the flower: flattened round leaves with a notch, veins, a lit rim. `swing` turns them a
    little round the flower (deg), `lift` raises each a little (walking). From F3 on they turn sharp: a toothed
    edge, a few tears and holes."""
    sharp = phase >= 3
    pal = LEAF_SHARP if sharp else LEAF
    for (az, notch), up in zip(LEAVES, lift):
        a = math.radians(az + swing)
        cx, cy = CX + math.cos(a) * LEAF_R * 1.05, CY + 3.5 + math.sin(a) * LEAF_R * 0.32 - up
        rx = LEAF_RX * (0.86 + 0.14 * abs(math.cos(a))) * (1.12 if sharp else 1.0)
        ry = LEAF_RY * (1.1 if sharp else 1.0)
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
                d = dx * dx + dy * dy
                ang = math.atan2(dy, dx)
                edge = 1.0
                if sharp:                                  # pointed teeth all round + a few tears
                    tooth = abs(((ang * 5 / math.pi) % 2) - 1) ** 1.6
                    edge = 0.52 + 0.48 * tooth
                    for tear in (1.2, 2.6, -1.9):
                        if abs(((ang - tear + math.pi) % math.tau) - math.pi) < 0.09:
                            edge = min(edge, 0.3)
                if d > edge:
                    continue
                if abs(((ang - notch + math.pi) % math.tau) - math.pi) < 0.22 * (0.4 + d):
                    continue                               # the notch (towards the flower)
                if sharp and torn(x + 0.5, y + 0.5, cx, cy, rx, ry):
                    continue                               # (01.12) ragged rips through it (thin, crooked)
                rim = d > edge * 0.82
                shade = 0.62 - 0.30 * dx - 0.35 * dy + (0.12 if not rim else -0.05)
                vein = abs(((ang * 9 / math.tau) % 1) - 0.5) > 0.44 and d > 0.12
                c = ramp(pal, shade + (0.18 if vein else 0.0))
                if d > edge * 0.93:
                    c = pal[0] if dy > -0.2 else pal[2]
                px[(x, y)] = (c, -50.0, "leaf")


def vines(px, phase, sway_by=0.0):
    """Thorny vines hanging under the pads (more and thicker as it turns ravenous)."""
    p = PHASES[phase]
    rng = random.Random(9)
    starts = [(20, 35), (32, 35), (26, 36), (13, 35), (39, 35)][:p["vines"]]
    for k, (sx, sy) in enumerate(starts):
        length = 7 + (k * 3) % 3 + (1 if p["thick"] > 1 else 0)
        sway = (1 if k % 2 else -1) * (1.2 + k * 0.3) + sway_by * (1 if k % 2 else -1)
        prev = None
        for i in range(length):
            t = i / length
            x = sx + sway * math.sin(t * 2.6) + (sx - 26) * 0.2 * t
            y = sy + i
            if y >= H:
                break
            for w in range(p["thick"] + 1):
                q = (int(x) + w, int(y))
                if q not in px:
                    px[q] = (VINE[1 + (1 if w == 0 else 0)] if w < p["thick"] else VINE[0], -60.0, "vine")
            if i % 3 == 1:                                # a thorn
                side = 1 if (i // 3 + k) % 2 else -1
                tx = int(x) + (p["thick"] + 1 if side > 0 else -1)
                if (tx, int(y)) not in px:
                    px[(tx, int(y))] = (VINE[3], -60.0, "vine")
                if p["thick"] > 1 and (tx + side, int(y) - 1) not in px:
                    px[(tx + side, int(y) - 1)] = (VINE[2], -60.0, "vine")


def heart(px, phase, frame):
    """What shows inside: a seed-pod + stamens (F1/F2), thorns round a throat (F3), a maw of thorns (F4)."""
    p = PHASES[phase]
    kind = p["heart"]
    cx, cy = CX, CY - 3.0
    if kind == "pod":
        for y in range(int(cy - 3), int(cy + 3)):
            for x in range(int(cx - 5), int(cx + 6)):
                dx, dy = (x + 0.5 - cx) / 4.2, (y + 0.5 - cy) / 2.0
                d = dx * dx + dy * dy
                if d <= 1:
                    c = GOLD[0] if d > 0.8 else ramp(GOLD, 0.8 - 0.4 * dx - 0.5 * dy)
                    if d < 0.5 and (x + y) % 3 == 0:
                        c = GOLD[1]                       # seed holes in the pod
                    px[(x, y)] = (c, 0.0, "heart")
        for k in range(9):                                # stamens round it
            a = k / 9 * math.tau
            x, y = int(cx + math.cos(a) * 5.2), int(cy + math.sin(a) * 2.6)
            px[(x, y)] = (GOLD[3] if (k + frame) % 3 else GOLD[2], 0.1, "heart")
            px[(x, y - 1)] = (GOLD[1], 0.1, "heart")
        return
    rx, ry = (5.5, 2.8) if kind == "teeth" else (8.0, 4.0)
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            d = dx * dx + dy * dy
            if d <= 1:
                glow = (1 - d) * (0.9 if kind == "maw" else 0.5) + (0.15 if frame % 2 else 0)
                c = THROAT[0] if d > 0.85 else ramp(THROAT, glow, 0)
                px[(x, y)] = (c, 0.0, "heart")
    count = 10 if kind == "teeth" else 14
    size = 2 if kind == "teeth" else 3
    for k in range(count):                                # thorns round the rim, pointing in
        a = k / count * math.tau + 0.2
        bx, by = cx + math.cos(a) * rx, cy + math.sin(a) * ry
        for s in range(size + 1):
            t = s / max(1, size)
            x, y = int(bx - math.cos(a) * s * 0.9), int(by - math.sin(a) * s * 0.55)
            c = BONE[3] if s == size else BONE[2] if s else BONE[1]
            if math.sin(a) > 0.2:
                c = BONE[1] if s < size else BONE[2]      # the lower ones are in shadow
            px[(x, y)] = (c, 0.2, "heart")
    if kind == "maw":                                     # a second, inner row of thorns
        for k in range(10):
            a = k / 10 * math.tau
            bx, by = cx + math.cos(a) * rx * 0.55, cy + math.sin(a) * ry * 0.55
            px[(int(bx), int(by))] = (BONE[2], 0.3, "heart")
            px[(int(bx - math.cos(a)), int(by - math.sin(a) * 0.5))] = (BONE[3], 0.3, "heart")


def sparkles(im, phase, frame):
    rng = random.Random(phase * 7 + 1)
    spots = [(rng.uniform(4, 48), rng.uniform(2, 30)) for _ in range(16 + phase * 3)]
    for k, (x, y) in enumerate(spots):
        if (k + frame) % 4 == 0:
            continue
        c = SPARK[2] if phase >= 3 and k % 2 else SPARK[k % 2]
        x, y = int(x), int(y)
        if im.getpixel((x, y))[3] == 0:
            im.putpixel((x, y), c + (110 if (k + frame) % 4 == 1 else 150,))
            if (k + frame) % 4 == 2:                       # a twinkle cross
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if 0 <= x + dx < W and 0 <= y + dy < H and im.getpixel((x + dx, y + dy))[3] == 0:
                        im.putpixel((x + dx, y + dy), c + (70,))


def glow(im, phase):
    """F2+: a soft light behind the flower (semi-clear: not part of its body)."""
    strength = PHASES[phase]["glow"]
    if not strength:
        return
    tint = (255, 214, 230) if phase < 3 else (240, 120, 190)
    radius = 17 + 3 * strength
    for y in range(H):
        for x in range(W):
            if im.getpixel((x, y))[3]:
                continue
            d = math.hypot((x + 0.5 - CX) / 1.2, y + 0.5 - (CY - 8)) / radius
            if d < 1:
                a = int((18 + 14 * strength) * (1 - d) ** 1.4)
                if a > 3:
                    im.putpixel((x, y), tint + (a,))


# --- painting ---------------------------------------------------------------------------------------------------
def bloom(phase=1, pose="", frame=0):
    open_extra = BREATH[frame] if pose in ("", "idle") else 0.0
    turn = 0.0
    if pose == "shoot":
        open_extra = SHOOT_OPEN
    if pose == "spin":
        turn = frame * SPIN_STEP
    swing, lift, sway_by, bob = 0.0, (0.0, 0.0), 0.0, 0
    if pose == "spin":                                    # the pads turn a little with it
        swing = LEAF_SWING * math.sin(frame * math.pi / 2)
    if pose == "walk":                                    # floating along: it bobs, the pads tip, the vines trail
        bob = WALK_BOB[frame]
        lift = (WALK_LIFT[frame], -WALK_LIFT[frame])
        sway_by = WALK_SWAY[frame]
    px = {}                                               # (x, y) -> (colour, depth, owner)
    vines(px, phase, sway_by)
    leaves(px, phase, swing, lift)
    all_petals = petals(phase, open_extra, turn)
    owner = {}
    for y in range(H):
        for x in range(W):
            best = None
            for k, pt in enumerate(all_petals):
                got = pt.cover(x + 0.5, y + 0.5)
                if got and (best is None or pt.depth > best[0].depth):
                    best = (pt, got, k)
            if best:
                pt, (u, v), k = best
                px[(x, y)] = (pt.colour(u, v), pt.depth * 10, k)
                owner[(x, y)] = pt
    # the heart sits between the back petals and the front ones
    hearts = {}
    heart(hearts, phase, frame)
    for q, (c, depth, _) in hearts.items():
        cur = px.get(q)
        if cur is None or cur[2] in ("leaf", "vine") or (isinstance(cur[2], int) and owner[q].depth < 0.15):
            px[q] = (c, 0.0, "heart")
    if bob:                                               # the whole flower moves up / down a pixel
        px = {(x, y - bob): v for (x, y), v in px.items()}
        owner = {(x, y - bob): v for (x, y), v in owner.items()}
    im = Image.new("RGBA", (W, H))
    for (x, y), (c, depth, who) in px.items():
        if 0 <= x < W and 0 <= y < H:
            im.putpixel((x, y), c + (255,))
    # edges: the silhouette in each part's darkest shade; a petal over another gets a dark rim on its edge
    for (x, y), (c, depth, who) in px.items():
        if not (0 <= x < W and 0 <= y < H):
            continue
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            other = px.get((nx, ny))
            if other is None:
                if 0 <= nx < W and 0 <= ny < H:
                    dark = (owner[(x, y)].colours[0] if isinstance(who, int) else
                            LEAF[0] if who == "leaf" else VINE[0] if who == "vine" else THROAT[0])
                    im.putpixel((nx, ny), dark + (255,))
            elif isinstance(who, int) and other[2] != who and other[1] < depth - 0.05:
                im.putpixel((x, y), owner[(x, y)].colours[1] + (255,))
    glow(im, phase)
    sparkles(im, phase, frame)
    return im


SPRITES = {}
for _phase, _tag in ((1, ""), (2, "_f2"), (3, "_f3"), (4, "_f4")):
    base = f"night_bloom{_tag}"
    SPRITES[base] = (lambda ph: lambda: bloom(ph, "", 0))(_phase)
    SPRITES[f"{base}_shoot"] = (lambda ph: lambda: bloom(ph, "shoot", 0))(_phase)
    for _k in range(4):
        SPRITES[f"{base}_idle{_k + 1}"] = (lambda ph, k: lambda: bloom(ph, "idle", k))(_phase, _k)
        SPRITES[f"{base}_spin{_k + 1}"] = (lambda ph, k: lambda: bloom(ph, "spin", k))(_phase, _k)
        SPRITES[f"{base}_walk{_k + 1}"] = (lambda ph, k: lambda: bloom(ph, "walk", k))(_phase, _k)

if __name__ == "__main__":
    for name, make in SPRITES.items():
        im = make()
        im.save(f"{sys.argv[1]}/{name}.png")
        print(name, im.size)
