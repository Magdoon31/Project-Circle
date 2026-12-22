# The Void (pixel art 1:4, 01.12) -> assets/img/combat/bosses. Filip's choices: a mass of void with one big eye and
# writhing tendrils all round (it has to be frightening); in every phase it has swallowed the bosses of that phase (they
# stick out of it); in F4 they all wear theatre masks (four kinds - the real one wears a different one than its copies);
# after the interlude it breaks up and flares into its last form - huge, burning white-violet and broken - the whole end.
# Every picture is 80 x 80 (its body 64 x 64 in the middle, the tendrils reach out round it), drawn round its middle
# (sprites.CENTRED), looking at you (never mirrored: FRONT_FACING). Lit from the top left; outlined in a deep violet
# (never black); the void itself is full of stars. It breathes slowly (the whole body rises and sinks, all on it too).
#   void_boss (+ _idle1..4, _shoot)          F1: slime (Slime King) drips from it, prism shards are stuck in it
#   void_boss_f2 (...)                       F2: mushroom caps big and small (Shroom Mother), ice spikes, ice crust,
#                                            icicles under it, spores (Frost Golem)
#   void_boss_f3 (...)                       F3: riveted plates, a gauge, gears, a smoking pipe, a lamp, a hazard crate,
#                                            a toy soldier's hat, cables hanging out of its back (the Factory)
#   void_boss_f4 (+ _<mask>_idle1..4)        F4 (the Pale World): pale, a mask - scream / grin / weep / still
#   void_boss_f5 (...)                       F5: everything at once, torn, glitching
#   void_boss_interlude1..4                  the interlude: it hangs there and speaks, its eye half shut, breathing
#   void_boss_breakup1..12                   ... then what it swallowed falls off, it glitches, flares into its last form
#   void_boss_god1..4                        the end: huge, burning, broken (torn holes, a bite out of it), star eye
#   void_boss_death<1..6>_<1..4>             after your shot: cracking more and more (each level a loop: flecks fly)
#   void_boss_burst1..8                      it bursts: a flash, lots of shards flying out (quick)
#   void_boss_bestiary                       (02.12) its Bestiary card: just the mass, tendrils and eye
#   void_shard1..3 (8 x 8, combat/objects)   the pieces drifting away after it bursts
# Run: py tools/make_void_boss.py <bosses folder> <objects folder>   (the bosses folder: combat/bosses/void_boss)
import math
import random
import sys

import numpy as np
from PIL import Image

S = 80                                                # (01.12) the picture (its tendrils reach out far) ...
OFF = 8                                               # ... round the 64 x 64 body: its own coordinates are 0..64
MID = (32.0, 33.0)
OUTLINE = (24, 10, 38)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.47
RAMPS = {
    "void":   [(16, 9, 30), (26, 15, 48), (40, 24, 70), (58, 36, 100), (84, 56, 140), (118, 84, 184), (160, 124, 226)],
    "pale":   [(150, 148, 170), (182, 180, 198), (206, 205, 220), (226, 225, 236), (240, 240, 247), (252, 252, 255)],
    "sclera": [(120, 98, 150), (170, 150, 200), (212, 198, 236), (238, 230, 250)],
    "iris":   [(110, 18, 84), (176, 34, 118), (236, 70, 156), (255, 140, 200), (255, 206, 232)],
    "slime":  [(48, 86, 28), (84, 137, 38), (118, 190, 52), (149, 236, 67), (206, 255, 156)],
    "prism":  [(96, 104, 168), (139, 158, 212), (139, 181, 209), (155, 210, 179), (217, 229, 248), (246, 250, 255)],
    "cap":    [(100, 18, 40), (160, 36, 58), (214, 58, 76), (238, 96, 110), (252, 150, 158)],
    "stem":   [(150, 108, 96), (200, 168, 148), (228, 196, 170), (246, 224, 200)],
    "ice":    [(30, 74, 132), (58, 118, 186), (96, 170, 226), (142, 208, 244), (192, 236, 252), (238, 252, 255)],
    "metal":  [(46, 26, 44), (78, 56, 80), (110, 86, 110), (140, 112, 136), (172, 146, 166), (206, 182, 198)],
    "rust":   [(70, 32, 22), (112, 56, 32), (156, 88, 44), (196, 124, 60)],
    "mask":   [(150, 136, 150), (190, 180, 188), (222, 214, 216), (242, 238, 236), (254, 252, 250)],
    "petal":  [(196, 150, 178), (226, 190, 208), (246, 220, 230), (255, 240, 246)],
    "hazard": [(120, 84, 30), (190, 140, 48), (232, 184, 64), (252, 222, 120)],
    "god":    [(92, 58, 168), (140, 104, 224), (188, 160, 255), (226, 212, 255), (248, 244, 255), (255, 255, 255)],
    "edge":   [(150, 110, 220), (200, 170, 255), (232, 214, 255)],
}
EYE_DARK = (22, 6, 26)
STAR = [(140, 120, 200), (200, 186, 240), (250, 246, 255)]


class Canvas:
    def __init__(self):
        ys, xs = np.mgrid[0:S, 0:S] + 0.5
        self.x, self.y = xs - OFF, ys - OFF               # its own coordinates of each pixel
        self.ramp = np.full((S, S), "", dtype=object)
        self.light = np.zeros((S, S))
        self.colour = {}                                  # (x, y) -> an exact colour over everything (eyes, glints)
        self.stars = {}                                   # (x, y) -> a star: only where the void's skin still shows

    def paint(self, where, ramp, light):
        self.ramp[where] = ramp
        self.light[where] = np.broadcast_to(light, where.shape)[where]

    def dot(self, x, y, colour):
        x, y = int(x + OFF), int(y + OFF)
        if 0 <= x < S and 0 <= y < S:
            self.colour[(x, y)] = colour

    def polar(self, cx, cy):
        dx, dy = self.x - cx, self.y - cy
        return np.hypot(dx, dy), np.arctan2(dy, dx)


def lit_from(angle):
    """How lit a surface facing this way is: towards the top left = 1, the bottom right = 0."""
    return (np.cos(angle - math.radians(225)) + 1) / 2


def depth_of(mask):
    d = np.zeros(mask.shape)
    m = mask.copy()
    k = 0
    while m.any():
        k += 1
        d[m] = k
        m = m & np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)
    return d


def curve_mask(c, pts, widths):
    """Pixels within the (tapering) width of a polyline; returns (inside, distance share, nearest index)."""
    flat = np.stack([c.x.ravel(), c.y.ravel()], 1)
    d2 = ((flat[:, None, :] - pts[None, :, :]) ** 2).sum(2)
    k = d2.argmin(1)
    dist = np.sqrt(d2[np.arange(len(k)), k]).reshape(S, S)
    w = widths[k].reshape(S, S)
    return dist < w, dist / np.maximum(w, 1e-6), k.reshape(S, S)


# --- the mass of void ------------------------------------------------------------------------------------------------
def tendril_mask(c, t, radius, centre, count, sway=1.0, reach=1.0, seed=0, thick=0.17, bottom=0):
    """(01.12, Filip: more writhing, from every side - it has to be frightening) Tendrils coming out of it all round
    (fewer at the top), each an S-shaped wave that crawls along it (t), tapering to a hooked tip."""
    out = np.zeros((S, S), bool)
    rng = random.Random(seed)
    for i in range(count):
        base = math.radians(90 + 360 * (i + 0.5) / count + rng.uniform(-12, 12))   # starts below, goes all round
        if math.sin(base) < -0.85:                                            # not straight up out of its top
            base += math.radians(35)
        dx, dy = math.cos(base), math.sin(base)
        nx, ny = -dy, dx
        length = radius * reach * rng.uniform(0.75, 1.15) * (1.0 if dy > 0 else 0.85)
        phase = rng.uniform(0, math.tau)
        waves = rng.uniform(1.2, 2.0)
        n = 34
        pts, widths = [], []
        for k in range(n):
            s = k / (n - 1)
            r = radius * 0.6 + length * s
            side = math.sin(math.pi * waves * s * 2 - t + phase) * radius * 0.28 * s ** 0.8 * sway
            hook = (s ** 3) * radius * 0.35 * math.sin(t + phase) * sway             # the tip curling
            droop = (s ** 2) * radius * 0.25 * (1 if dy > -0.3 else 0.3)            # heavy: they sag a little
            pts.append((centre[0] + dx * r + nx * (side + hook), centre[1] + dy * r + ny * (side + hook) + droop))
            widths.append(max(0.45, radius * thick * (1 - s) ** 0.9))
        inside, _, _ = curve_mask(c, np.array(pts), np.array(widths))
        out |= inside
    if bottom:   # (01.12, Filip: two big ones below looked like frog legs) a fringe of thinner, shorter ones under it
        out |= tendril_mask(c, t + 1.3, radius * 0.8, (centre[0], centre[1] + radius * 0.25), bottom * 4, sway, 0.85,
                            seed + 50, thick * 0.75) & (c.y > centre[1] + radius * 0.35)
    return out


def mass_shape(c, t, radius, centre=MID, tendrils=7, sway=1.0, calm=True, seed=0, bottom=0):
    """The mass: a slowly breathing blob (calm: only a gentle swell - 01.12, Filip: the folding was too wild) and its
    tendrils."""
    r, a = c.polar(*centre)
    if calm:
        wob = 1 + 0.03 * np.sin(2 * a + 0.6) + 0.025 * np.sin(3 * a - 1.1) + 0.012 * math.sin(t)
    else:
        wob = 1 + 0.07 * np.sin(3 * a + t) + 0.05 * np.sin(5 * a - 2 * t + 1) + 0.03 * np.sin(8 * a + 3 * t)
    body = r < radius * wob
    if tendrils:
        body |= tendril_mask(c, t, radius, centre, tendrils, sway=sway, seed=seed, bottom=bottom)
    return body


def paint_void(c, body, ramp="void", stars_seed=1, frame=0, glow=0.0):
    """The void's skin: dark inside (stars, a faint nebula), a lit rim towards the top left."""
    d = depth_of(body)
    gy, gx = np.gradient(d)
    facing = np.arctan2(-gy, -gx)
    rim = np.exp(-(d - 1) / 2.2)
    neb = 0.08 * (np.sin(c.x * 0.45 + c.y * 0.2 + frame * 0.5) + np.sin(c.y * 0.5 - c.x * 0.15 - frame * 0.3))
    light = 0.1 + 0.62 * rim * lit_from(facing) + 0.12 * rim + neb + glow
    c.paint(body, ramp, np.clip(light, 0, 1))
    rng = random.Random(stars_seed)
    pts = [(x, y) for y in range(S) for x in range(S) if body[y, x] and d[y, x] > 3]
    for x, y in rng.sample(pts, min(len(pts), 26)):
        tw = (x * 7 + y * 3 + frame) % 4
        if ramp == "pale":
            c.stars[(x, y)] = (96, 90, 120) if tw else (70, 64, 96)
        else:
            c.stars[(x, y)] = STAR[2] if tw == 0 else STAR[1] if tw == 1 else STAR[0]
            if tw == 0 and (x + y) % 3 == 0:                                # a bigger star: a little cross
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    c.stars.setdefault((x + dx, y + dy), STAR[0])
    return d


def eye(c, cx, cy, rx, ry, look=(0, 0), wide=False, lid=0.0, star=False, glow=False):
    """Its eye: an almond (pointed corners), the lid's shadow at its top, a magenta iris, a slit pupil, a glint.
    lid 0..1 = how far the upper lid is down."""
    u, v = c.x - cx, c.y - cy
    shape = np.abs(v) < ry * np.clip(1 - (u / rx) ** 2, 0, 1) ** 0.8
    shut = v < -ry + lid * ry * 1.6
    sclera = shape & ~shut
    c.paint(shape & shut, "void", 0.45)
    c.paint(sclera, "sclera", np.clip(0.75 - (v + ry) / (2 * ry) * 0.2 - 0.35 * (v < -ry * 0.5 + lid * ry * 1.6), 0, 1))
    ir = min(rx, ry) * (0.78 if wide else 0.7)
    ix, iy = cx + look[0], cy + look[1] + lid * ry * 0.3
    r = np.hypot(c.x - ix, c.y - iy)
    iris = sclera & (r < ir)
    c.paint(iris, "iris", np.clip(0.95 - r / ir * 0.7 + (0.15 if glow else 0), 0, 1))
    if star:                                            # god mode: a four-pointed star instead of a slit
        for k in range(-3, 4):
            c.dot(ix + k, iy, (255, 255, 255)) if abs(k) < 3 else c.dot(ix + k, iy, (255, 220, 250))
            c.dot(ix, iy + k, (255, 255, 255)) if abs(k) < 3 else c.dot(ix, iy + k, (255, 220, 250))
    else:
        pw = 0.9 if wide else 0.75
        pupil = sclera & (np.abs(c.x - ix) < pw) & (np.abs(c.y - iy) < ir * 0.85)
        c.paint(pupil, "void", 0.0)
        c.dot(ix - ir * 0.45, iy - ir * 0.45, (255, 236, 248))            # the glint
    return shape


def glow_ring(c, cx, cy, r0, r1, colour, strength):
    """A soft glow (stored as exact semi-transparent colours where nothing is drawn yet)."""
    r, _ = c.polar(cx, cy)
    ring = (r > r0) & (r < r1) & (c.ramp == "")
    for y, x in zip(*np.nonzero(ring)):
        k = 1 - (r[y, x] - r0) / (r1 - r0)
        if BAYER[y % 4, x % 4] + 0.47 < k * strength:
            c.colour[(x, y)] = colour + (int(90 * k),)


# --- what it swallowed ---------------------------------------------------------------------------------------------
def in_polygon(c, pts):
    """Pixels inside a polygon (even-odd rule)."""
    inside = np.zeros((S, S), bool)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        if y0 == y1:
            continue
        crosses = ((c.y >= min(y0, y1)) & (c.y < max(y0, y1)))
        xs = x0 + (c.y - y0) * (x1 - x0) / (y1 - y0)
        inside ^= crosses & (c.x < xs)
    return inside


def shard(c, pts, ramp, light_side=0):
    """A faceted crystal (polygon split into two facets along its long axis: lit / shaded)."""
    inside = in_polygon(c, pts)
    (x0, y0), (x1, y1) = pts[0], pts[len(pts) // 2]
    side = (c.x - x0) * (y1 - y0) - (c.y - y0) * (x1 - x0)
    lit, dark = (0.97, 0.55) if ramp in ("ice", "prism") else (0.85, 0.35)
    c.paint(inside, ramp, np.where(side > 0, lit, dark) + 0.06 * np.sin(c.y * 1.3))
    return inside


def slime(c, t, radius, frame):
    """F1: a cap of slime over its top, dripping down its sides (glossy)."""
    r, a = c.polar(*MID)
    cap_edge = radius * (0.35 + 0.08 * np.sin(5 * a + t) + 0.06 * np.sin(9 * a - t))
    cap = (c.y < MID[1] - cap_edge * 0.0 - radius * 0.25 + 4 * np.sin(c.x * 0.5 + t)) & (c.ramp == "void")
    drips = np.zeros((S, S), bool)
    for i, dx in enumerate((-15, -7, 4, 13)):
        length = 8 + 5 * math.sin(t + i * 2.1) + i % 2 * 4
        x0 = MID[0] + dx
        top = MID[1] - radius * 0.3
        drips |= (np.abs(c.x - x0) < 1.6 - (c.y - top) / max(1, length) * 0.6) & (c.y > top) & (c.y < top + length)
        drips |= (np.hypot(c.x - x0, c.y - (top + length)) < 1.7)
    goo = (cap | drips) & ((c.ramp != "") | drips)
    c.paint(goo, "slime", np.clip(0.55 + 0.35 * np.sin(c.x * 0.2 - c.y * 0.15) - (c.y - 10) * 0.012, 0, 1))
    for x, y in ((MID[0] - 8, MID[1] - 15), (MID[0] - 6, MID[1] - 16), (MID[0] + 9, MID[1] - 12)):
        c.dot(x, y, (230, 255, 200))                                         # wet glints


def mushrooms(c, t, radius):
    """F2: caps growing out of it (red with cream spots, gills under), on short stems."""
    for (ax, ay, w, h, tilt) in ((-14, -15, 9, 5, -0.4), (12, -16, 7, 4, 0.35), (19, -2, 5, 3, 0.8)):
        bx, by = MID[0] + ax, MID[1] + ay
        stem = (np.abs((c.x - bx) - (c.y - by) * tilt) < 1.6) & (c.y > by) & (c.y < by + 5)
        c.paint(stem, "stem", np.clip(0.8 - (c.x - bx + 1.6) / 3.2 * 0.6, 0, 1))
        u, v = c.x - bx - tilt * 2, c.y - by
        cap = (u / w) ** 2 + (v / h) ** 2 < 1
        cap &= v < h * 0.45
        r, a = np.hypot(u / w, v / h), np.arctan2(v, u)
        c.paint(cap, "cap", np.clip(0.3 + 0.6 * lit_from(a) * r + 0.25 * (1 - r), 0, 1))
        c.paint(cap & (v > h * 0.2), "stem", 0.25)                           # the gills
        for sx, sy in ((-0.4, -0.5), (0.25, -0.65), (0.55, -0.15), (-0.7, 0.0)):
            c.dot(bx + tilt * 2 + sx * w, by + sy * h, RAMPS["stem"][3])


def ice_spikes(c):
    """F2: ice spikes jutting out of its lower half, frost creeping over it round them."""
    r, _ = c.polar(44, 46)
    frost = (r < 9) & (c.ramp == "void")
    c.paint(frost, "ice", np.clip(0.3 + 0.25 * np.sin(c.x * 1.7 + c.y * 2.3) - r / 30, 0, 1))
    for pts in ([(41, 43), (56, 50), (44, 47)], [(37, 47), (45, 61), (41, 48)], [(23, 45), (12, 56), (26, 49)],
                [(45, 37), (59, 34), (46, 41)], [(47, 49), (55, 58), (48, 51)]):
        shard(c, [(x, y) for x, y in pts] + [pts[0]], "ice")


def prisms(c):
    for pts in ([(18, 26), (9, 18), (13, 27), (20, 30)], [(46, 22), (55, 13), (51, 25), (47, 27)],
                [(40, 47), (46, 57), (42, 49)]):
        shard(c, pts + [pts[0]], "prism")


def factory(c, t, frame):
    """F3: riveted plates bolted onto it (one over its left side, one over its top right), a big gear half sunk into
    its right, a pipe out of its top (smoking), a cable hanging, a warning lamp blinking."""
    for (x0, x1, y0, y1) in ((9, 21, 26, 44), (37, 50, 14, 24)):
        plate = (c.x > x0) & (c.x < x1) & (c.y > y0) & (c.y < y1) & (c.ramp != "")
        c.paint(plate, "metal", np.clip(0.85 - (c.x - x0) / (x1 - x0) * 0.5 - (c.y - y0) / (y1 - y0) * 0.25, 0, 1))
        seam = plate & (np.abs(c.y - (y0 + y1) / 2) < 0.5)
        c.paint(seam, "metal", 0.1)
        for x in (x0 + 1, x1 - 2):
            for y in (y0 + 1, y1 - 2):
                c.dot(x, y, RAMPS["metal"][5])
                c.dot(x + 1, y + 1, RAMPS["metal"][1])
    lamp = (55, 140, 60) if frame % 2 else (255, 150, 70)
    c.dot(43, 17, lamp)
    c.dot(44, 17, lamp)
    cable = [(16 + k * 0.2, 44 + k) for k in range(9)]
    for k, (x, y) in enumerate(cable):
        c.dot(x + math.sin(frame + k * 0.6) * 0.8, y, (60, 40, 64) if k % 2 else (96, 72, 100))
    r, a = c.polar(48, 36)
    spin = frame * 0.2
    gear = (r < 8 + 1.6 * (np.cos(10 * (a + spin)) > 0.2)) & (r > 2.4)
    holes = (r > 4) & (r < 6) & (np.cos(4 * (a + spin)) > 0.6)
    c.paint(gear & ~holes, "metal", 0.3 + 0.6 * lit_from(a) * (r > 7.5) + 0.25 * (r <= 7.5))
    c.paint(gear & ~holes & (np.sin(c.x * 2.1 + c.y * 1.3) > 0.75), "rust", 0.45)           # rust on it
    c.paint(r <= 2.4, "metal", 0.1)
    pipe = (np.abs(c.x - 38) < 1.8) & (c.y > 9) & (c.y < 16)
    c.paint(pipe, "metal", np.clip(0.9 - (c.x - 36.2) / 3.6 * 0.8, 0, 1))
    c.paint((np.abs(c.x - 38) < 2.6) & (np.abs(c.y - 9.5) < 1), "metal", 0.7)
    if frame % 2 == 0:                                                       # a puff of smoke
        for x, y in ((37, 6), (39, 5), (38, 4)):
            c.dot(x, y, (170, 160, 180, 140))


def petals(c, frame):
    """F4: pale lotus petals (Night Bloom) behind the mask, round its top."""
    for k, ang in enumerate((-150, -110, -70, -30)):
        a = math.radians(ang + 3 * math.sin(frame * 0.8 + k))
        px, py = MID[0] + math.cos(a) * 17, MID[1] - 3 + math.sin(a) * 15
        u, v = c.x - px, c.y - py
        ca, sa = math.cos(a), math.sin(a)
        along, across = u * ca + v * sa, -u * sa + v * ca
        petal = (along / 7) ** 2 + (across / 3.4) ** 2 < 1
        c.paint(petal & (c.ramp == ""), "petal", np.clip(0.75 - along / 14 - across * 0.06, 0, 1))


def f2_extras(c, t, frame):
    """(01.12, Filip: more of the bosses in F2) Ice crust over its top right, icicles hanging under it, a cluster of
    small mushrooms low on its left, spores drifting round it."""
    r, a = c.polar(44, 22)
    crust = (r < 9 + 1.5 * np.sin(5 * a)) & (c.ramp == "void")
    facet = np.floor((a + math.pi) / (math.tau / 7)) % 2
    c.paint(crust, "ice", np.clip(0.55 + 0.25 * facet - r / 28, 0, 1))
    for x0, length in ((24, 7), (29, 9), (35, 6), (40, 8)):                 # icicles under it
        tip = MID[1] + 15 + length
        icicle = (np.abs(c.x - x0) < 1.6 * (tip - c.y) / length) & (c.y > MID[1] + 14) & (c.y < tip)
        c.paint(icicle, "ice", np.clip(0.9 - (c.x - x0 + 1.5) / 3 * 0.6, 0, 1))
    for (bx, by, w) in ((14, 40, 3.2), (11, 44, 2.4), (18, 45, 2.6)):        # the small mushrooms
        c.paint((np.abs(c.x - bx) < 0.8) & (c.y > by) & (c.y < by + 3), "stem", 0.6)
        u, v = c.x - bx, c.y - by
        cap = ((u / w) ** 2 + (v / (w * 0.6)) ** 2 < 1) & (v < w * 0.25)
        c.paint(cap, "cap", np.clip(0.35 + 0.6 * lit_from(np.arctan2(v, u)) * np.hypot(u / w, v / w), 0, 1))
        c.dot(bx - 1, by - 1, RAMPS["stem"][3])
    rng = random.Random(4)
    for i in range(9):                                                       # spores drifting up round it
        a0, r0 = rng.uniform(0, math.tau), rng.uniform(22, 30)
        y = MID[1] + math.sin(a0) * r0 * 0.8 - (frame * 2 + i * 3) % 8
        c.dot(MID[0] + math.cos(a0) * r0, y, (255, 170, 190, 200) if i % 2 else (246, 224, 200, 180))


def back_cables(c, t, frame):
    """(01.12, Filip) F3: cables out of its back - thick, hanging and swinging, a plug at each end (one sparking)."""
    rng = random.Random(8)
    for i, (ang, length) in enumerate(((-150, 26), (-120, 22), (-55, 24), (-25, 28), (200, 20))):
        a = math.radians(ang)
        pts, widths = [], []
        sx, sy = MID[0] + math.cos(a) * 12, MID[1] + math.sin(a) * 12
        for k in range(30):
            s = k / 29
            sway = math.sin(t + i * 1.3 + s * 2.5) * 3 * s
            x = sx + math.cos(a) * length * s * 0.8 + sway
            y = sy + math.sin(a) * length * s * 0.5 + (s ** 2) * length * 0.9         # it sags down
            pts.append((x, y))
            widths.append(1.4)
        inside, share, k = curve_mask(c, np.array(pts), np.array(widths))
        c.paint(inside, "metal", np.clip(0.7 - share * 0.5 + 0.15 * ((k // 3) % 2), 0, 1))
        ex, ey = pts[-1]
        c.paint((np.abs(c.x - ex) < 1.6) & (np.abs(c.y - ey - 1) < 1.6), "rust", 0.85)  # the plug (copper)
        if i == 1 and frame % 2 == 0:
            for dx, dy in ((2, 2), (-2, 3), (1, 4)):
                c.dot(ex + dx, ey + dy, (255, 240, 160))


def f3_extras(c, frame):
    """(01.12, Filip: much more of the Factory) A gauge on its upper plate, a small gear by the big one, a hazard-striped
    crate corner stuck in it low on the left, a row of bolts, a toy soldier's hat stuck on its top."""
    r, a = c.polar(15, 31)                                                   # the gauge
    c.paint(r < 3.6, "metal", np.where(r > 2.8, 0.8 * lit_from(a) + 0.1, 0.95))
    needle = math.radians(-140 + 30 * frame)
    for k in range(3):
        c.dot(15 + math.cos(needle) * k, 31 + math.sin(needle) * k, (196, 40, 46))
    r, a = c.polar(42, 46)                                                   # a small gear turning the other way
    gear = (r < 4 + 1 * (np.cos(8 * (a - frame * 0.25)) > 0.2)) & (r > 1.2)
    c.paint(gear, "metal", 0.3 + 0.6 * lit_from(a) * (r > 3.6) + 0.2)
    crate = in_polygon(c, [(10, 44), (21, 41), (24, 50), (13, 53)])          # a bomb crate's corner, hazard stripes
    stripe = ((c.x + c.y) // 3) % 2 == 0
    c.paint(crate & stripe, "hazard", np.clip(0.8 - (c.y - 41) / 12 * 0.4, 0, 1))
    c.paint(crate & ~stripe, "metal", 0.15)
    for x in range(24, 41, 4):                                               # bolts along its belly
        c.dot(x, MID[1] + 13, RAMPS["metal"][5])
        c.dot(x + 1, MID[1] + 14, RAMPS["metal"][1])
    hat = in_polygon(c, [(22, 15), (30, 12), (31, 16), (23, 19)])            # a toy soldier's shako, tilted
    c.paint(hat, "cap", np.clip(0.75 - (c.x - 22) / 10 * 0.5, 0, 1))
    c.paint(in_polygon(c, [(21, 18), (32, 15), (32, 17), (22, 20)]), "hazard", 0.7)    # its gold band
    c.dot(26, 12, RAMPS["hazard"][3])


# --- (01.12, Filip) F4's masks: four of them, like theatre masks (after his picture); in each round the copies all wear
# one and the real one another - find the odd one out --------------------------------------------------------------
MASKS = ("scream", "grin", "weep", "still")


def mask_height(c, kind):
    """The mask's surface (a dome with brow ridges, a nose, cheeks; 0 outside) and its outline."""
    cx, cy = MID[0], MID[1] - 1
    u, v = (c.x - cx) / 15, (c.y - cy) / 18.5
    face = (u ** 2 + (v * (1 + 0.15 * (v > 0))) ** 2) < 1
    h = np.sqrt(np.clip(1 - u ** 2 - v ** 2, 0, 1)) * 0.6
    brow_lift = {"scream": 1.0, "weep": 0.8, "grin": -0.7, "still": 0.0}[kind]
    for side in (-1, 1):
        bx = side * 0.36
        by = -0.28 - 0.1 * brow_lift * (1 - abs(u - bx) / 0.36) * (np.sign(side * (bx - u)) > 0)
        brow = np.exp(-((u - bx) / 0.3) ** 2 - ((v - (-0.3 - 0.12 * brow_lift * (0.36 - side * u) / 0.5)) / 0.06) ** 2)
        h += 0.22 * brow
        cheek_y = 0.18 if kind != "grin" else 0.1
        h += (0.14 if kind != "grin" else 0.24) * np.exp(-((u - side * 0.42) / 0.22) ** 2 - ((v - cheek_y) / 0.17) ** 2)
    h += 0.28 * np.exp(-(u / 0.09) ** 2) * np.clip((v + 0.25) / 0.45, 0, 1) * (v < 0.22)        # the nose ridge
    h += 0.18 * np.exp(-(u / 0.15) ** 2 - ((v - 0.2) / 0.07) ** 2)                               # its tip
    if kind == "scream":                                                     # furrows across the forehead
        for k in range(3):
            fy = -0.62 + 0.1 * k - 0.1 * (1 - np.abs(u) / 0.5)
            h -= 0.07 * np.exp(-((v - fy) / 0.025) ** 2) * (np.abs(u) < 0.5)
    return face, np.where(face, h, 0)


def mask_holes(c, kind):
    """Eye holes and the mouth for each mask (its own coordinates), and the tear tracks of the weeping one."""
    cx, cy = MID[0], MID[1] - 1
    u, v = (c.x - cx) / 15, (c.y - cy) / 18.5
    eyes = np.zeros((S, S), bool)
    for side in (-1, 1):
        ex, ey = side * 0.37, -0.12
        du, dv = (u - ex) * side, v - ey                                     # du > 0 = outwards
        if kind == "scream":   # slanting down outwards, inner corners high
            eyes |= (np.abs(du) < 0.21) & (np.abs(dv - du * 0.5) < 0.085 * (1 - (du / 0.21) ** 2))
        elif kind == "grin":   # crescents curved up (smiling), outer ends lifted: sly
            arc = dv + 0.06 - 1.4 * du ** 2 + du * 0.25
            eyes |= (np.abs(du) < 0.2) & (arc > -0.05) & (arc < 0.0) | \
                    ((np.abs(du) < 0.17) & (arc >= -0.05) & (arc < 0.03) & (dv < 0.05))
        elif kind == "weep":   # shut: thin arcs curving down
            arc = dv - 1.2 * du ** 2 + 0.03
            eyes |= (np.abs(du) < 0.19) & (np.abs(arc + 0.0) < 0.022)
        else:                  # still: plain almonds
            eyes |= (du / 0.18) ** 2 + (dv / 0.08) ** 2 < 1
    if kind == "scream":       # wide open, its corners pulled down (the picture's tragedy mask)
        top = 0.36 + 0.14 * u ** 2 / 0.16 - 0.04
        bottom = 0.66 - 0.2 * (u / 0.4) ** 2
        mouth = (np.abs(u) < 0.42) & (v > top) & (v < bottom)
    elif kind == "grin":       # a wide grin turned up at its corners
        top = 0.42 - 0.35 * (u / 0.48) ** 2
        bottom = 0.52 - 0.12 * (u / 0.48) ** 2
        mouth = (np.abs(u) < 0.48) & (v > top) & (v < bottom)
    elif kind == "weep":       # small, its corners down
        mouth = (np.abs(u) < 0.18) & (np.abs(v - 0.5 - 0.6 * u ** 2 * -1 + 0.03) < 0.03)
    else:
        mouth = (np.abs(u) < 0.2) & (np.abs(v - 0.48) < 0.022)
    return eyes, mouth


CREASES = {   # (01.12) carved lines on each mask, its own coordinates relative to the mask's middle (u, v in px)
    "scream": [[(-11, -9), (-7, -11), (-3, -12), (-1, -10)], [(11, -9), (7, -11), (3, -12), (1, -10)],      # brows up
               [(-6, -15), (0, -13), (6, -15)], [(-5, -12.5), (0, -11), (5, -12.5)],                         # furrows
               [(-4, 1), (-7, 6), (-8, 10)], [(4, 1), (7, 6), (8, 10)]],                                     # folds
    "grin":   [[(-11, -11), (-7, -9), (-3, -6)], [(11, -11), (7, -9), (3, -6)],                              # brows down
               [(-5, 2), (-9, 5), (-10, 8)], [(5, 2), (9, 5), (10, 8)], [(-11, -3), (-12, 0)], [(11, -3), (12, 0)]],
    "weep":   [[(-10, -8), (-6, -10), (-2, -11)], [(10, -8), (6, -10), (2, -11)], [(-3, 1), (-5, 5)], [(3, 1), (5, 5)]],
    "still":  [[(-9, -8), (-3, -8)], [(9, -8), (3, -8)]],
}


def crease(c, pts, cx, cy):
    """A carved line: dark in the groove, a light lip just under it (lit from the top left)."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for k in range(n + 1):
            x, y = cx + x0 + (x1 - x0) * k / n, cy + y0 + (y1 - y0) * k / n
            c.dot(x + 1, y + 1, RAMPS["mask"][4])
        for k in range(n + 1):
            x, y = cx + x0 + (x1 - x0) * k / n, cy + y0 + (y1 - y0) * k / n
            c.dot(x, y, RAMPS["mask"][0])


def masked(c, kind, frame):
    face, h = mask_height(c, kind)
    gy, gx = np.gradient(h)
    light = 0.55 + (gx + gy) * 14 + (h - 0.3) * 0.6
    c.paint(face, "mask", np.clip(light, 0, 1))
    eyes, mouth = mask_holes(c, kind)
    c.paint(face & (eyes | mouth), "void", 0.05)
    ys, xs = np.nonzero(face & eyes)                                        # its eye shines in the holes
    glowc = (220, 120, 200) if frame % 4 != 3 else (255, 160, 220)
    for y, x in zip(ys, xs):
        if (x + y + frame) % 5 == 0:
            c.colour[(x, y)] = glowc
    if kind == "grin":                                                       # teeth in the grin
        ys, xs = np.nonzero(face & mouth)
        for y, x in zip(ys, xs):
            if x % 3 == 0 and y == ys.min() + 1:
                c.colour[(x, y)] = RAMPS["mask"][2]
    if kind == "weep":                                                       # tear tracks down its cheeks
        for side in (-1, 1):
            for k in range(7):
                c.dot(MID[0] + side * 5.5 + (k % 2) * side * 0.4, MID[1] - 2 + k + frame % 2, (150, 196, 236))
    for pts in CREASES[kind]:
        crease(c, pts, MID[0], MID[1] - 1)
    # the outline of the face (it stands off the body)
    edge = face & ~(np.roll(face, 1, 0) & np.roll(face, -1, 0) & np.roll(face, 1, 1) & np.roll(face, -1, 1))
    c.paint(edge & (c.y > MID[1]), "mask", 0.05)


def glitch_rows(im, rows, seed, split=True):
    """Rows slipping sideways, the colours split into magenta / cyan at their ends (a broken picture)."""
    rng = random.Random(seed)
    out = im.copy()
    for _ in range(rows):
        y0, h = rng.randint(6, S - 10), rng.randint(1, 3)
        dx = rng.choice((-4, -3, -2, 2, 3, 4))
        band = im.crop((0, y0, S, y0 + h))
        out.paste((0, 0, 0, 0), (0, y0, S, y0 + h))
        out.alpha_composite(band, (dx, y0))
        if split:
            px = out.load()
            for y in range(y0, y0 + h):
                xs = [x for x in range(S) if px[x, y][3] == 255]
                if xs:
                    if xs[0] > 0:
                        px[xs[0] - 1, y] = (255, 60, 150, 210)
                    if xs[-1] < S - 1:
                        px[xs[-1] + 1, y] = (80, 240, 230, 210)
    return out


def render(c, outline=OUTLINE):
    im = Image.new("RGBA", (S, S))
    px = im.load()
    for y in range(S):
        for x in range(S):
            name = c.ramp[y, x]
            if not name:
                continue
            ramp = RAMPS[name]
            t = min(0.999, max(0.0, c.light[y, x] + BAYER[y % 4, x % 4] * 0.12))
            px[x, y] = ramp[int(t * len(ramp))] + (255,)
    solid = [[px[x, y][3] == 255 for x in range(S)] for y in range(S)]
    for y in range(S if outline else 0):
        for x in range(S):
            if solid[y][x]:
                continue
            if any(0 <= x + dx < S and 0 <= y + dy < S and solid[y + dy][x + dx]
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                px[x, y] = outline + (255,)
    for (x, y), col in c.stars.items():
        if 0 <= x < S and 0 <= y < S and c.ramp[y, x] in ("void", "pale") and c.light[y, x] < 0.5:
            px[x, y] = col + (255,)
    for (x, y), col in c.colour.items():
        if len(col) == 4:
            if px[x, y][3] == 0:
                px[x, y] = col
        else:
            if px[x, y][3] == 255:
                px[x, y] = col + (255,)
    return im


# --- the phases ----------------------------------------------------------------------------------------------------
RADIUS = 19
LOOKS = [(0, 0), (1, 0), (0, 1), (-1, 0)]
BOB = (0, -1, -1, 0)                                  # (01.12) the whole body rises and sinks a pixel (all on it too)


def bobbed(im, frame):
    out = Image.new("RGBA", im.size)
    out.alpha_composite(im, (0, BOB[frame % 4]))
    return out


def phase_picture(phase, frame=0, shoot=False, mask_kind=None):
    t = frame * math.pi / 2
    c = Canvas()
    pale = phase == 4
    radius = RADIUS + (2 if phase == 5 else 0) - (1 if shoot else 0)
    if pale:
        petals(c, frame)
    if phase == 3:
        back_cables(c, t, frame)
    body = mass_shape(c, t, radius, tendrils=9 if phase == 5 else 8, seed=phase, bottom=1 if phase < 4 else 0)
    paint_void(c, body, "pale" if pale else "void", stars_seed=phase, frame=frame, glow=0.06 if shoot else 0)
    look = (0, 0) if shoot else LOOKS[frame % 4]
    if phase == 1:
        slime(c, t, radius, frame)
        prisms(c)
    if phase == 2:
        ice_spikes(c)
        f2_extras(c, t, frame)
        mushrooms(c, t, radius)
    if phase == 3:
        factory(c, t, frame)
        f3_extras(c, frame)
    if pale:
        masked(c, mask_kind or "scream", frame)
    else:
        ey = MID[1] - 3
        if phase == 5:     # everything: a slime drip, a prism, a cap, an ice spike, a gear, cables, extra eyes
            slime(c, t, radius, frame)
            shard(c, [(44, 47), (54, 56), (46, 50), (44, 47)], "ice")
            shard(c, [(17, 25), (8, 17), (13, 27), (19, 29)], "prism")
            factory_gear_only(c, frame)
            mushrooms_one(c)
            eye(c, MID[0] - 11, MID[1] + 8, 3.2, 2.2, look=(0, 0), lid=0.3 if frame % 2 else 0.0)
            eye(c, MID[0] + 10, MID[1] + 10, 2.6, 1.8, look=(0, 0), lid=0.5)
        eye(c, MID[0], ey, 10.5, 7 if not shoot else 8.5, look=look, wide=shoot, glow=shoot)
        if shoot:
            glow_ring(c, MID[0], ey, 11, 16, (255, 120, 200), 0.9)
    im = render(c, outline=None if pale else OUTLINE)            # (01.12, Filip) F4: no outline
    if phase == 5:
        im = glitch_rows(im, 3 + frame % 2, seed=50 + frame)
    return bobbed(im, frame)


def factory_gear_only(c, frame):
    r, a = c.polar(48, 30)
    gear = (r < 5 + 1.2 * (np.cos(8 * (a + frame * 0.2)) > 0.2)) & (r > 1.6)
    c.paint(gear, "metal", 0.3 + 0.6 * lit_from(a) * (r > 4.6) + 0.25 * (r <= 4.6))


def mushrooms_one(c):
    bx, by = MID[0] - 12, MID[1] - 16
    u, v = c.x - bx, c.y - by
    cap = ((u / 7) ** 2 + (v / 4) ** 2 < 1) & (v < 1.8)
    c.paint((np.abs(c.x - bx) < 1.4) & (c.y > by) & (c.y < by + 5), "stem", 0.6)
    c.paint(cap, "cap", np.clip(0.3 + 0.6 * lit_from(np.arctan2(v, u)) * np.hypot(u / 7, v / 4), 0, 1))
    for sx, sy in ((-3, -2), (2, -3), (4, -1)):
        c.dot(bx + sx, by + sy, RAMPS["stem"][3])


def f5_parts(c, t, radius, frame):
    slime(c, t, radius, frame)
    shard(c, [(44, 47), (54, 56), (46, 50), (44, 47)], "ice")
    shard(c, [(17, 25), (8, 17), (13, 27), (19, 29)], "prism")
    factory_gear_only(c, frame)
    mushrooms_one(c)


# --- the interlude, breaking up, the end ---------------------------------------------------------------------------
def interlude(frame):
    """It hangs there and speaks: F5's body, calmer (one glitch row), the eye half shut, breathing in and out."""
    t = frame * math.pi / 2
    c = Canvas()
    radius = RADIUS + 2 + (1 if frame in (1, 2) else 0)
    body = mass_shape(c, t * 0.5, radius, tendrils=9, sway=0.6, seed=5)
    paint_void(c, body, stars_seed=5, frame=frame, glow=0.04 * (frame in (1, 2)))
    f5_parts(c, t * 0.5, radius, frame)
    eye(c, MID[0], MID[1] - 3, 10.5, 7, look=(0, 1), lid=0.45 if frame != 3 else 0.6)
    eye(c, MID[0] - 11, MID[1] + 8, 3.2, 2.2, lid=0.8)
    eye(c, MID[0] + 10, MID[1] + 10, 2.6, 1.8, lid=0.8)
    return glitch_rows(render(c), 1, seed=70 + frame, split=False)


GOD_RADIUS = 20
GOD_EDGE = (110, 70, 196)
WOUNDS = [((22, 27), 3.6), ((42, 39), 3.0), ((31, 45), 2.4)]   # torn holes in it (void showing)
NOTCH = ((47, 20), 6.0)                                                          # a bite out of its edge


def god_body(c, frame, rise=1.0, radius=GOD_RADIUS):
    """(01.12, Filip) The end's form, the whole time: huge and burning white-violet - and broken: torn holes where the
    dark void shows through, a bite out of its edge, its tendrils of light writhing wildly."""
    t = frame * math.pi / 2
    k = rise
    centre = (MID[0], MID[1] - 1)
    body = mass_shape(c, t, radius * (0.75 + 0.25 * k), centre=centre, tendrils=int(6 + 6 * k), sway=1.4,
                      calm=False, seed=21)
    (nx, ny), nr = NOTCH
    body &= np.hypot(c.x - nx, c.y - ny) > nr * k
    d = depth_of(body)
    gy, gx = np.gradient(d)
    light = 0.3 + 0.5 * k + 0.28 * np.exp(-(d - 1) / 2) * lit_from(np.arctan2(-gy, -gx)) \
        - 0.16 * (1 - np.exp(-d / 4)) + 0.04 * np.sin(c.x * 0.5 + c.y * 0.3 + frame * 1.6)
    c.paint(body, "god" if k > 0.3 else "void", np.clip(light, 0, 1))
    if k > 0.3:                                                              # the wounds: void inside, a hot rim
        for (wx, wy), wr in WOUNDS:
            r, a = c.polar(wx, wy)
            jag = wr * k * (1 + 0.3 * np.sin(2 * a + wx) + 0.15 * np.sin(7 * a + wy) * (np.cos(a) > 0))   # torn
            c.paint(body & (r < jag), "void", np.clip(0.15 + 0.2 * lit_from(a + math.pi) * (r > jag - 1.2), 0, 1))
            c.paint(body & (r >= jag) & (r < jag + 1), "god", 1.0)
    return body, centre


def star_eye(c, centre, size=1.0):
    u, v = c.x - centre[0], c.y - centre[1] + 1
    rx, ry = 7.5 * size, 5.2 * size
    hole = np.abs(v) < ry * np.clip(1 - (u / rx) ** 2, 0, 1) ** 0.8
    c.paint(hole, "void", 0.05 + 0.25 * (np.hypot(u, v) > 4.5 * size))
    for k2 in range(-5, 6):
        col = (255, 255, 255) if abs(k2) < 3 else (255, 200, 240)
        c.dot(centre[0] + k2, centre[1] - 1, col)
        if abs(k2) < 5:
            c.dot(centre[0], centre[1] - 1 + k2, col)
    for d in (-1, 1):
        c.dot(centre[0] + d, centre[1] - 1 + d, (255, 220, 250))
        c.dot(centre[0] + d, centre[1] - 1 - d, (255, 220, 250))


def halo(c, frame, centre, r, bits=12):
    """Its halo: bits of broken picture orbiting it (squares, magenta / cyan / white)."""
    cols = [(255, 255, 255), (255, 90, 190), (90, 240, 235), (210, 180, 255)]
    for i in range(bits):
        a = i * math.tau / bits + frame * 0.26
        x, y = centre[0] + math.cos(a) * r, centre[1] + math.sin(a) * r * 0.8
        size = 2 if i % 3 else 1
        for dx in range(size):
            for dy in range(size):
                c.dot(x + dx, y + dy, cols[(i + frame) % 4] + (230,))


def flecks(c, frame, centre, radius, count, seed=7, speed=1.0):
    """Flecks of light thrown off it - they fly outwards frame by frame (01.12, Filip: they stood still)."""
    rng = random.Random(seed)
    for i in range(count):
        a = rng.uniform(0, math.tau)
        r = radius + 2 + ((rng.uniform(0, 14) + frame * 3.5 * speed) % 16)
        c.dot(centre[0] + math.cos(a) * r, centre[1] + math.sin(a) * r, (255, 244, 255, 210))


def god(frame, rise=None, cracks=0.0):
    k = 1.0 if rise is None else rise
    c = Canvas()
    body, centre = god_body(c, frame, k)
    if k > 0.5:
        star_eye(c, centre, 0.8 + 0.2 * k)
    else:
        eye(c, centre[0], centre[1] - 1, 9, 6, glow=True)
    glow_ring(c, centre[0], centre[1], GOD_RADIUS * 0.9, GOD_RADIUS + 9 * k, (220, 190, 255), 0.5 + 0.35 * k)
    if k > 0.4:
        halo(c, frame, centre, GOD_RADIUS + 12, bits=int(8 + 10 * k))
    flecks(c, frame, centre, GOD_RADIUS, int(14 * k) + int(10 * cracks), speed=1 + cracks)
    im = render(c, outline=GOD_EDGE if k > 0.3 else OUTLINE)
    if cracks:
        im = crack(im, centre, cracks)
    rows = 2 if rise is None else int(6 * (1 - abs(0.5 - k) * 2)) + 2
    return glitch_rows(im, rows + int(4 * cracks), seed=200 + frame + int(cracks * 10))


def crack(im, centre, k):
    """After your shot: dark lines with white light leaking through, more and more."""
    px = im.load()
    rng = random.Random(3)
    for i in range(int(3 + 9 * k)):
        a = rng.uniform(0, math.tau)
        x, y = centre[0] + OFF, centre[1] + OFF
        for step in range(int(5 + 16 * k)):
            a += rng.uniform(-0.5, 0.5)
            x, y = x + math.cos(a), y + math.sin(a)
            xi, yi = int(x), int(y)
            if not (0 <= xi < S - 1 and 0 <= yi < S - 1) or px[xi, yi][3] < 255:
                break
            px[xi, yi] = (255, 255, 255, 255) if step % 3 else (255, 220, 250, 255)
            q = (xi + 1, yi + 1)
            if px[q][3] == 255 and px[q][:3] != (255, 255, 255):
                px[q] = (60, 30, 110, 255)
    return im


def breakup(k, frame):
    """The interlude's end, k 0..1: what it swallowed falls off and fades as it glitches harder; then (from 0.55) it
    flares up into the end's form - burning, broken, huge."""
    if k >= 0.55:
        return god(frame, rise=min(1.0, (k - 0.55) / 0.45 + 0.15))
    c = Canvas()
    t = frame * 0.9
    radius = RADIUS + 2
    body = mass_shape(c, t, radius, tendrils=9, sway=0.6 + k * 2, calm=k < 0.3, seed=5)
    paint_void(c, body, stars_seed=5, frame=frame, glow=k * 0.5)
    fall = k * 40
    random.seed(frame)
    parts = Canvas()                                    # the falling bits, drawn on their own and moved down / out
    parts.paint(mass_shape(parts, t, radius, tendrils=0), "void", 0.0)
    f5_parts(parts, t, radius, frame)
    ys, xs = np.nonzero((parts.ramp != "") & (parts.ramp != "void"))
    for y, x in zip(ys, xs):
        out = 1 if x > MID[0] + OFF else -1
        nx, ny = int(x + out * fall * 0.35), int(y + fall + (x % 5) * k * 3)
        if 0 <= nx < S and 0 <= ny < S and random.random() > k * 1.6:
            c.ramp[ny, nx], c.light[ny, nx] = parts.ramp[y, x], parts.light[y, x]
    eye(c, MID[0], MID[1] - 3, 10.5, 7, lid=0.45 * (1 - k * 2), glow=k > 0.3)
    im = render(c)
    return glitch_rows(im, int(2 + 10 * k), seed=100 + frame)


def burst(i):
    """It bursts (01.12, Filip: quick, no slow wave - lots of shards): a white flash, then shards of it flying out."""
    c = Canvas()
    centre = (MID[0], MID[1] - 1)
    k = i / (BURST_FRAMES - 1)
    core = (1 - k) ** 2 * 16
    if core > 1:
        r, _ = c.polar(*centre)
        c.paint(r < core, "god", np.clip(1.1 - r / (core + 2), 0, 1))
    rng = random.Random(5)
    cols = [(255, 255, 255), (226, 212, 255), (188, 160, 255), (120, 84, 184), (80, 240, 230), (255, 90, 190)]
    for n in range(46):
        a = rng.uniform(0, math.tau)
        speed = rng.uniform(0.6, 1.0)
        dist = 3 + (1 - (1 - k) ** 2) * 38 * speed
        size = 2 if n % 3 == 0 else 1
        if rng.random() < 0.15 + k * 0.5 and k > 0.3:
            continue
        x, y = centre[0] + math.cos(a) * dist, centre[1] + math.sin(a) * dist
        col = cols[n % len(cols)]
        for dx in range(size + 1):
            for dy in range(size):
                c.dot(x + dx, y + dy, col + (255,))
        c.dot(x - math.cos(a) * 2, y - math.sin(a) * 2, col + (120,))     # a short trail
    return render(c, outline=GOD_EDGE)


BURST_FRAMES = 8
DEATH_LEVELS = 6


def shard_piece(n):
    """A piece drifting away after it bursts (8 x 8): a small glowing crystal."""
    im = Image.new("RGBA", (8, 8))
    px = im.load()
    shapes = [[(3, 1), (4, 2), (3, 3), (4, 3), (3, 4), (4, 4), (3, 5), (2, 3)],
              [(2, 2), (3, 2), (4, 3), (3, 3), (5, 4), (4, 4), (4, 5)],
              [(3, 2), (4, 2), (2, 3), (3, 3), (4, 3), (5, 3), (3, 4), (4, 4)]][n]
    for x, y in shapes:
        lit = (x + y) < 7
        px[x, y] = (248, 244, 255, 255) if lit else (188, 160, 255, 255)
    for x, y in shapes:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if px[x + dx, y + dy][3] == 0:
                px[x + dx, y + dy] = (120, 80, 200, 255)
    return im


def all_pictures():
    out = {}
    for phase, tag in ((1, ""), (2, "_f2"), (3, "_f3"), (5, "_f5")):
        out[f"void_boss{tag}"] = lambda p=phase: phase_picture(p, 0)
        for f in range(4):
            out[f"void_boss{tag}_idle{f + 1}"] = lambda p=phase, f=f: phase_picture(p, f)
        out[f"void_boss{tag}_shoot"] = lambda p=phase: phase_picture(p, 0, shoot=True)
    out["void_boss_f4"] = lambda: phase_picture(4, 0, mask_kind="scream")
    for kind in MASKS:
        for f in range(4):
            out[f"void_boss_f4_{kind}_idle{f + 1}"] = lambda f=f, kind=kind: phase_picture(4, f, mask_kind=kind)
    for f in range(4):
        out[f"void_boss_interlude{f + 1}"] = lambda f=f: interlude(f)
        out[f"void_boss_god{f + 1}"] = lambda f=f: god(f)
    for i in range(12):
        out[f"void_boss_breakup{i + 1}"] = lambda i=i: breakup(i / 11, i)
    for lvl in range(DEATH_LEVELS):
        for f in range(4):
            out[f"void_boss_death{lvl + 1}_{f + 1}"] = lambda lvl=lvl, f=f: god(f, cracks=(lvl + 1) / DEATH_LEVELS)
    for i in range(BURST_FRAMES):
        out[f"void_boss_burst{i + 1}"] = lambda i=i: burst(i)
    out["void_boss_bestiary"] = bestiary_picture
    return out


def bestiary_picture():
    """(02.12, Filip) For the Bestiary: the Void alone - the mass, its tendrils and its eye, nothing it swallowed."""
    c = Canvas()
    body = mass_shape(c, 0.0, RADIUS, tendrils=8, seed=1, bottom=1)
    paint_void(c, body, stars_seed=1, frame=0)
    eye(c, MID[0], MID[1] - 3, 10.5, 7)
    return render(c)


OBJECTS = {f"void_shard{n + 1}": (lambda n=n: shard_piece(n)) for n in range(3)}

if __name__ == "__main__":
    for name, make in all_pictures().items():
        im = make(); im.save(f"{sys.argv[1]}/{name}.png"); print(name, im.size)
    objects = sys.argv[2] if len(sys.argv) > 2 else sys.argv[1]
    for name, make in OBJECTS.items():
        im = make(); im.save(f"{objects}/{name}.png"); print(name, im.size)
