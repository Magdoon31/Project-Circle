# Prism, the Rainbow Fields' boss (pixel art 1:4, 25.11) -> assets/img/combat/bosses. A floating glass triangular
# prism (Pink Floyd style): the triangle faces you, its depth going back; seen a little from above and turned a little.
# Rendered as a small 3D model at 8x, shaded like glass (lighter towards the top and the light, a Fresnel rim at the
# edges, a soft shine streak, rainbow bands of split light sliding over the faces), then brought down to 40 x 44 and
# finished by hand rules: one palette for all pictures (the glass's + the rainbow's), a dark violet outline (never black), bright ridge lines,
# a soft violet shadow apart under it (it floats).
#   prism.png + _idle1.._idle4 (floating up and down, the rainbow bands slide) + _shoot (a burst of light at its tip)
#   + _spin1.._spin4 (turning round while its sprinkler fires)
#   _f2 (at 80 %): cracks in the glass with rainbow light leaking out;  _f3 (at 40 %): broken into floating pieces
#   held together by threads of light (every pose again per phase: prism_f2_idle1 ...)
# Run: py tools/make_prism.py <folder>
import math
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

W, H = 40, 44                    # the picture (art px)
K = 8                            # rendered this many times bigger, then brought down
CENTRE = (20.0, 23.0)            # the prism's middle on the picture
SIDE, DEPTH = 27.0, 13.0         # the triangle's side, the prism's depth (art px)
TILT = math.radians(16)          # seen this much from above
YAW = math.radians(20)           # turned this much (its right side shows)
SPIN_YAWS = [math.radians(a) for a in (20, 65, 110, 155)]   # 180 degrees round = the same again
BOB = (0, -1, -2, -1)            # px up per idle frame
LIGHT = np.array([-0.55, 0.65, 0.52])      # from the top left, in front
LIGHT = LIGHT / np.linalg.norm(LIGHT)

OUTLINE = (40, 22, 70)
SHADOW = (34, 18, 60, 88)
RIDGE = (246, 250, 255)
CRACK = (52, 30, 88)
GLASS_DARK = np.array([92, 96, 168])       # the glass: from its shaded side ...
GLASS_LIGHT = np.array([226, 240, 255])    # ... to where the light falls
SPECTRUM = [(255, 86, 96), (255, 160, 70), (255, 228, 92), (120, 230, 120), (90, 190, 255), (150, 120, 255)]
PALETTE_SIZE = 44                # glass colours (median cut) ... + the rainbow's own (SPECTRUM, 2 shades each)

# --- the model -------------------------------------------------------------------------------------------------
def model():
    h = SIDE * math.sqrt(3) / 2
    tri = [(0.0, h * 2 / 3), (-SIDE / 2, -h / 3), (SIDE / 2, -h / 3)]   # apex up, its middle at 0
    front = [np.array([x, y, DEPTH / 2]) for x, y in tri]
    back = [np.array([x, y, -DEPTH / 2]) for x, y in tri]
    faces = {"front": front, "back": back[::-1]}
    for i, name in enumerate(("left", "bottom", "right")):            # the three long sides
        a, b = i, (i + 1) % 3
        faces[name] = [front[a], back[a], back[b], front[b]]
    return faces

def turned(p, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    x, y, z = p[0] * c + p[2] * s, p[1], -p[0] * s + p[2] * c       # round the upright axis
    c, s = math.cos(TILT), math.sin(TILT)
    return np.array([x, y * c - z * s, y * s + z * c])             # tipped towards you (seen from above)

def normal(points):
    n = np.cross(points[1] - points[0], points[2] - points[0])
    return n / np.linalg.norm(n)

def to_screen(p, bob):
    return ((CENTRE[0] + p[0]) * K, (CENTRE[1] - p[1] + bob) * K)

# --- rendering at 8x ---------------------------------------------------------------------------------------------
def spectrum_at(t):
    """A rainbow colour for 0 <= t <= 1 (smooth between the six)."""
    t = min(max(t, 0.0), 0.9999) * (len(SPECTRUM) - 1)
    i, f = int(t), t - int(t)
    a, b = np.array(SPECTRUM[i]), np.array(SPECTRUM[i + 1])
    return a + (b - a) * f

FAN_FROM = 0.42                  # the white light comes in on the left edge, this far down from the tip ...
FAN_SPREAD = math.radians(17)    # ... and opens into a rainbow fan this wide (each side of its middle line)
FAN_DOWN = math.radians(14)      # ... going this much downwards to the right
FAN_STRENGTH = 0.8

def with_fan(colour, poly, xs, ys, mask):
    tip, left = poly[0], poly[1]
    ox, oy = tip[0] + (left[0] - tip[0]) * FAN_FROM, tip[1] + (left[1] - tip[1]) * FAN_FROM
    ang = np.arctan2(ys - oy, xs - ox) - FAN_DOWN                  # 0 = the fan's middle line
    dist = np.hypot(xs - ox, ys - oy) / K
    t = (ang + FAN_SPREAD) / (2 * FAN_SPREAD)                      # 0 (red, top) .. 1 (violet, bottom)
    inside = (t >= 0) & (t <= 1) & mask
    fade = np.clip(dist / 10.0, 0, 1) ** 0.6 * FAN_STRENGTH        # white near where it comes in, colours further on
    fan = np.stack([np.interp(np.clip(t, 0, 1), np.linspace(0, 1, 6), [c[k] for c in SPECTRUM]) for k in range(3)], -1)
    edge = np.clip(1 - np.abs(t - 0.5) * 2, 0, 1) ** 0.25          # soft at the fan's two sides
    k = np.where(inside, fade * edge, 0)[..., None]
    white = np.where(inside & (dist < 4), (1 - dist / 4) * 0.6, 0)[..., None]
    out = colour * (1 - k) + fan * k
    return out + (255 - out) * white

def render(yaw, bob, band_phase, glow=0.0):
    """-> (rgb float array, alpha mask, face id array, faces seen) at 8x."""
    size = (W * K, H * K)
    rgb = np.zeros((H * K, W * K, 3))
    alpha = np.zeros((H * K, W * K), bool)
    face_id = np.full((H * K, W * K), -1)
    seen = {}
    faces = {name: [turned(p, yaw) for p in pts] for name, pts in model().items()}
    order = sorted(faces, key=lambda n: np.mean([p[2] for p in faces[n]]))   # far ones first
    ys, xs = np.mgrid[0:H * K, 0:W * K]
    for idx, name in enumerate(order):
        pts = faces[name]
        n = normal(pts)
        if n[2] <= 0.02:
            continue                                                # facing away
        poly = [to_screen(p, bob) for p in pts]
        mask_img = Image.new('L', size)
        ImageDraw.Draw(mask_img).polygon(poly, fill=255)
        mask = np.array(mask_img) > 127
        seen[name] = (poly, n)
        # glass shading: how much it faces the light, lighter towards the top of the face, a Fresnel rim
        light = 0.35 + 0.65 * max(0.0, float(np.dot(n, LIGHT)))
        top, bottom = min(p[1] for p in poly), max(p[1] for p in poly)
        up = 1 - (ys - top) / max(1.0, bottom - top)               # 1 at the face's top, 0 at its bottom
        rim = ndimage.distance_transform_edt(mask) / K             # art px from the face's edge
        fresnel = np.clip(1.2 - rim / 3.0, 0, 1) * 0.35
        shade = np.clip(light * (0.72 + 0.28 * up) + fresnel + glow, 0, 1.15)
        colour = GLASS_DARK + (GLASS_LIGHT - GLASS_DARK) * np.clip(shade, 0, 1)[..., None]
        # the rainbow bands: split light sliding over the glass (diagonal, in screen space)
        u = (xs * 0.8 + ys * 0.6) / K * 0.11 + band_phase + idx * 0.37
        frac = u - np.floor(u)
        in_band = np.clip(1 - np.abs(frac - 0.5) / 0.22, 0, 1) ** 0.8
        band = np.stack([np.interp(frac, np.linspace(0.28, 0.72, 6), [c[k] for c in SPECTRUM]) for k in range(3)], -1)
        colour = colour * (1 - 0.5 * in_band[..., None]) + band * (0.5 * in_band[..., None])
        # the front: white light splits inside it into a fan of rainbow (Pink Floyd), brightest at the far side
        if name == "front":
            colour = with_fan(colour, poly, xs, ys, mask)
        # a soft shine streak across the front
        if name == "front":
            streak = np.exp(-(((xs - ys * 0.55) / K - (CENTRE[0] - 18)) / 2.2) ** 2) * 0.55
            colour = colour + (255 - colour) * streak[..., None]
        rgb[mask] = colour[mask]
        alpha |= mask
        face_id[mask] = idx
    return rgb, alpha, face_id, seen

# --- breaking it (phase 3) ------------------------------------------------------------------------------------------
SHARDS = [(-100, 10), (10, 130), (130, 260)]   # angle ranges (degrees, round its middle): 3 big pieces ...
SHARD_PUSH = 2.0                               # ... pushed this many art px apart

def shattered(rgb, alpha, bob):
    cy, cx = (CENTRE[1] + bob) * K, CENTRE[0] * K
    ys, xs = np.mgrid[0:H * K, 0:W * K]
    ang = (np.degrees(np.arctan2(-(ys - cy), xs - cx)) + 360) % 360
    out_rgb, out_a = np.zeros_like(rgb), np.zeros_like(alpha)
    centres = []
    for lo, hi in SHARDS:
        lo, hi = lo % 360, hi % 360
        part = ((ang >= lo) & (ang < hi)) if lo < hi else ((ang >= lo) | (ang < hi))
        mid = math.radians((lo + ((hi - lo) % 360) / 2))
        dx, dy = int(round(math.cos(mid) * SHARD_PUSH * K)), int(round(-math.sin(mid) * SHARD_PUSH * K))
        m = part & alpha
        moved = np.roll(np.roll(m, dy, 0), dx, 1)
        out_rgb[moved] = np.roll(np.roll(rgb, dy, 0), dx, 1)[moved]
        out_a |= moved
        centres.append((cx + dx + math.cos(mid) * 6 * K, cy + dy - math.sin(mid) * 6 * K))
    return out_rgb, out_a, centres

# --- down to pixel art ----------------------------------------------------------------------------------------------
def brought_down(rgb, alpha):
    """8x -> 1x: each pixel the average of its block (only the drawn part), drawn when at least half of it is."""
    a = alpha.reshape(H, K, W, K).mean(axis=(1, 3))
    weights = alpha.reshape(H, K, W, K)[..., None]
    total = (rgb.reshape(H, K, W, K, 3) * weights).sum(axis=(1, 3))
    count = np.maximum(weights.sum(axis=(1, 3)), 1)
    return total / count, a >= 0.5

def palette_of(pictures):
    """One palette for every picture of a phase: the glass's colours (median cut of them all) and the rainbow's,
    so the split light keeps its colours."""
    sheet = Image.new('RGB', (W * len(pictures), H))
    for i, (rgb, mask) in enumerate(pictures):
        im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
        sheet.paste(im, (i * W, 0), Image.fromarray((mask * 255).astype(np.uint8)))
    cut = sheet.quantize(PALETTE_SIZE, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    glass = np.array(cut.getpalette()[:PALETTE_SIZE * 3]).reshape(-1, 3)
    rainbow = [np.array(c) for c in SPECTRUM] + [np.array(c) * 0.55 + GLASS_LIGHT * 0.45 for c in SPECTRUM]
    return np.vstack([glass] + rainbow).astype(float)

def in_palette(rgb, palette):
    """Each pixel to its nearest palette colour (weighted like the eye: green counts most)."""
    weight = np.array([0.30, 0.59, 0.11]) ** 0.5
    d = (((rgb[:, :, None, :] - palette[None, None]) * weight) ** 2).sum(-1)
    return palette[d.argmin(-1)]

def finished(rgb, mask, palette, seen, bob, extras):
    """The picture in the palette, outlined, ridges lit, extras drawn (cracks, threads, a flash), its shadow."""
    im = Image.fromarray(np.clip(in_palette(rgb, palette), 0, 255).astype(np.uint8)).convert('RGBA')
    px = im.load()
    for y in range(H):
        for x in range(W):
            if not mask[y, x]:
                px[x, y] = (0, 0, 0, 0)
    draw_ridges(px, mask, seen)
    for extra in extras:
        extra(px, mask)
    outline(px, mask)
    shadow(px, bob)
    return im

def line_cells(a, b):
    (x0, y0), (x1, y1) = a, b
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    return [(int(round(x0 + (x1 - x0) * t / max(1, steps - 1))), int(round(y0 + (y1 - y0) * t / max(1, steps - 1))))
            for t in range(steps)]

def draw_ridges(px, mask, seen):
    """The edges where two faces you see meet: a bright glass ridge (the outline takes the silhouette)."""
    edges = {}
    for name, (poly, _) in seen.items():
        pts = [(round(x / K - 0.5, 1), round(y / K - 0.5, 1)) for x, y in poly]
        for i in range(len(pts)):
            key = tuple(sorted((pts[i], pts[(i + 1) % len(pts)])))
            edges[key] = edges.get(key, 0) + 1
    for (a, b), count in edges.items():
        if count < 2:
            continue
        for x, y in line_cells(a, b):
            if 0 <= x < W and 0 <= y < H and mask[y, x]:
                px[x, y] = RIDGE + (255,)

def outline(px, mask):
    for y in range(H):
        for x in range(W):
            if mask[y, x]:
                continue
            if any(0 <= x + dx < W and 0 <= y + dy < H and mask[y + dy, x + dx]
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                px[x, y] = OUTLINE + (255,)

def shadow(px, bob):
    """A soft violet shadow apart under it - smaller when it floats higher."""
    half = 9 + bob // 2
    for y, inset in ((H - 3, 2), (H - 2, 0), (H - 1, 2)):
        for x in range(int(CENTRE[0]) - half + inset, int(CENTRE[0]) + half - inset):
            if px[x, y][3] == 0:
                px[x, y] = SHADOW

# --- extras ----------------------------------------------------------------------------------------------------------
CRACKS = [[(0.55, 0.22), (0.48, 0.42), (0.58, 0.60), (0.52, 0.86)],     # in the front triangle: (across, down)
          [(0.58, 0.60), (0.80, 0.74)]]

def front_point(seen, across, down):
    """A point on the front triangle: down 0 = its tip, 1 = its bottom edge; across 0..1 along that row."""
    poly = seen["front"][0]
    tip, left, right = poly[0], poly[1], poly[2]
    lx, ly = tip[0] + (left[0] - tip[0]) * down, tip[1] + (left[1] - tip[1]) * down
    rx, ry = tip[0] + (right[0] - tip[0]) * down, tip[1] + (right[1] - tip[1]) * down
    return ((lx + (rx - lx) * across) / K - 0.5, (ly + (ry - ly) * across) / K - 0.5)

def crack_extra(seen):
    def draw(px, mask):
        if "front" not in seen:
            return
        for path in CRACKS:
            pts = [front_point(seen, a, d) for a, d in path]
            cells = []
            for a, b in zip(pts, pts[1:]):
                cells += line_cells(a, b)
            for k, (x, y) in enumerate(cells):                    # light leaking out on its right side
                nx, ny = x + 1, y
                if 0 <= nx < W and 0 <= ny < H and mask[ny, nx] and (nx, ny) not in cells:
                    c = spectrum_at(k / max(1, len(cells) - 1))
                    old = px[nx, ny]
                    px[nx, ny] = tuple(int(old[i] * 0.45 + c[i] * 0.55) for i in range(3)) + (255,)
            for x, y in cells:
                if 0 <= x < W and 0 <= y < H and mask[y, x]:
                    px[x, y] = CRACK + (255,)
    return draw

def threads_extra(centres):
    """Threads of light between the floating pieces (rainbow, soft)."""
    def draw(px, mask):
        pts = [(x / K, y / K) for x, y in centres]
        for i, (a, b) in enumerate(zip(pts, pts[1:] + pts[:1])):
            cells = line_cells(a, b)
            for k, (x, y) in enumerate(cells):
                if 0 <= x < W and 0 <= y < H and not mask[y, x]:
                    c = spectrum_at(k / max(1, len(cells) - 1))
                    px[x, y] = tuple(int(v) for v in c) + (235,)
    return draw

def flash_extra(seen):
    """A burst of light at the tip: a white heart, gold arms, rainbow corners."""
    def draw(px, mask):
        poly = seen.get("front", next(iter(seen.values())))[0]
        tip = min(poly, key=lambda p: p[1])
        x0, y0 = int(tip[0] / K), int(tip[1] / K)
        rays = {(0, 0): (255, 255, 255, 255)}
        for d in (1, 2, 3):
            fade = 255 if d < 3 else 190
            for dx, dy in ((d, 0), (-d, 0), (0, -d), (0, d)):
                rays[(dx, dy)] = (255, 248, 200, fade) if d < 3 else (255, 220, 120, fade)
        for i, (dx, dy) in enumerate(((1, -1), (-1, -1), (1, 1), (-1, 1), (2, -2), (-2, -2))):
            c = SPECTRUM[i % len(SPECTRUM)]
            rays[(dx, dy)] = c + (220,)
        for (dx, dy), c in rays.items():
            x, y = x0 + dx, y0 + dy
            if 0 <= x < W and 0 <= y < H:
                px[x, y] = c
    return draw

# --- the pictures ------------------------------------------------------------------------------------------------------
def poses():
    """name -> (yaw, bob, band phase, glow, flash)"""
    out = {"": (YAW, 0, 0.0, 0.0, False)}
    for k in range(4):
        out[f"_idle{k + 1}"] = (YAW, BOB[k], k * 0.25, 0.0, False)
        out[f"_spin{k + 1}"] = (SPIN_YAWS[k], 0, k * 0.25, 0.0, False)
    out["_shoot"] = (YAW, 0, 0.1, 0.12, True)
    return out

def phase_pictures(phase):
    raw = {}
    for pose, (yaw, bob, band, glow, flash) in poses().items():
        rgb, alpha, _, seen = render(yaw, bob, band, glow)
        centres = []
        if phase == 3:
            rgb, alpha, centres = shattered(rgb, alpha, bob)
        small, mask = brought_down(rgb, alpha)
        raw[pose] = (small, mask, seen, bob, flash, centres)
    palette = palette_of([(v[0], v[1]) for v in raw.values()])
    out = {}
    for pose, (small, mask, seen, bob, flash, centres) in raw.items():
        extras = []
        if phase == 2:
            extras.append(crack_extra(seen))
        if phase == 3:
            extras.append(threads_extra(centres))
        if flash:
            extras.append(flash_extra(seen))
        tag = "" if phase == 1 else f"_f{phase}"
        out[f"prism{tag}{pose}"] = finished(small, mask, palette, seen if phase != 3 else {}, bob, extras)
    return out

if __name__ == "__main__":
    for phase in (1, 2, 3):
        for name, im in phase_pictures(phase).items():
            im.save(f"{sys.argv[1]}/{name}.png"); print(name, im.size)
