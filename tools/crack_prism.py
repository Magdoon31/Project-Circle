# (02.12, Filip) Faint cracks on Prism's F3 pictures (its three shards): thin lines a shade darker than the crystal,
# a lighter lip under each (lit from the top left) - drawn onto the existing pictures.
# Once, on fresh pictures (after tools/make_prism.py; run twice = cracks twice):
#   py tools/crack_prism.py assets/img/combat/bosses/prism
import random
import sys
from PIL import Image

FRAMES = ["prism_f3", "prism_f3_shoot"] + [f"prism_f3_idle{k}" for k in range(1, 5)] + \
         [f"prism_f3_spin{k}" for k in range(1, 5)]
LIGHT = 128                 # crystal pixels are brighter than this (the outline and the seams are darker)
DARKEN = 0.72               # a crack: the crystal x this, towards lavender
LIP = 1.10                  # the lip under it


def luma(p):
    return 0.3 * p[0] + 0.59 * p[1] + 0.11 * p[2]


def shards(im):
    """The three biggest light crystal areas (the shards), top to bottom."""
    w, h = im.size
    px = im.load()
    seen, out = set(), []
    for y in range(h):
        for x in range(w):
            if (x, y) in seen or px[x, y][3] < 255 or luma(px[x, y]) < LIGHT:
                continue
            todo, area = [(x, y)], []
            seen.add((x, y))
            while todo:
                cx, cy = todo.pop()
                area.append((cx, cy))
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in seen and px[nx, ny][3] == 255 \
                            and luma(px[nx, ny]) >= LIGHT:
                        seen.add((nx, ny))
                        todo.append((nx, ny))
            if len(area) > 30:
                out.append(area)
    biggest = sorted(out, key=len, reverse=True)[:3]                 # the three shards (not a bit of a seam)
    return sorted(biggest, key=lambda a: (min(p[1] for p in a), min(p[0] for p in a)))


def crack(im, area, seed):
    px = im.load()
    inside = set(area)
    xs, ys = [p[0] for p in area], [p[1] for p in area]
    rng = random.Random(seed)
    start = (round(min(xs) + (max(xs) - min(xs)) * rng.uniform(0.3, 0.6)),
             round(min(ys) + (max(ys) - min(ys)) * rng.uniform(0.35, 0.6)))
    if start not in inside:
        start = min(area, key=lambda p: (p[0] - start[0]) ** 2 + (p[1] - start[1]) ** 2)
    line = [start]
    way = rng.choice(((1, 1), (-1, 1)))                              # a jagged diagonal line through the start
    for sx, sy in (way, (-way[0], -way[1])):
        x, y = start
        for k in range(rng.randint(3, 5)):
            step = rng.random()
            x, y = (x + sx, y + sy) if step < 0.55 else (x + sx, y) if step < 0.8 else (x, y + sy)
            if (x, y) not in inside:
                break
            line.append((x, y))
    for x, y in line:
        r, g, b, a = px[x, y]
        px[x, y] = (int(r * DARKEN), int(g * DARKEN), int(min(255, b * DARKEN * 1.05)), a)
    for x, y in line:
        q = (x + 1, y + 1)
        if q in inside and q not in line:
            r, g, b, a = px[q]
            px[q] = (min(255, int(r * LIP)), min(255, int(g * LIP)), min(255, int(b * LIP)), a)


if __name__ == "__main__":
    folder, out = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else sys.argv[1]
    for name in FRAMES:
        im = Image.open(f"{folder}/{name}.png").convert("RGBA")
        for i, area in enumerate(shards(im)):
            crack(im, area, 11 + i)
        im.save(f"{out}/{name}.png")
        print(name)
