# The Void enemies (pixel art 1:4, 24.11). They float or crawl on the dark of the Void: black, violet, a cold glow.
# Poses (sprites.py): red / purple / blue_crystal _idle1.._idle4 (floating up and down, a spark running along an edge;
# the red one's edges burn), red_crystal _aim (it glows hotter while it aims) + _shoot (a flash); voidling (19 x 13, was
# 7 x 7 - width 26) _walk1/_walk2 (its 4 side tentacles wave); void_soldier / void_beetle = the Factory's Toy Soldier and
# Scrap Beetle "remembered wrong": recoloured violet-black with glitched (shifted) rows, the same poses.
# The crystals are drawn round their middle (sprites.CENTRED) - the crystal sits on the hitbox, its shadow under it.
# Run: py tools/make_void_enemies.py <enemies folder: the Factory's sprites are read from it> <output folder>
import math
import random
import sys
from PIL import Image

def rgb(h, a=255): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (a,)
SHADOW = (0, 0, 0, 90)
FLY_SHADOW = (0, 0, 0, 70)

def draw(rows, colours, size=None, at=(0, 0)):
    im = Image.new('RGBA', size or (len(rows[0]), len(rows)))
    for y, row in enumerate(rows):
        assert len(row) == len(rows[0]), (y, row)
        for x, ch in enumerate(row):
            if ch != "." and 0 <= y + at[1] < im.height:
                im.putpixel((x + at[0], y + at[1]), colours[ch])
    return im

# --- the crystals ----------------------------------------------------------------------------------------------------
SMALL_CRYSTAL = [                # 9 x 12 (red, purple)
    "....o....",
    "...oWo...",
    "..oLLMo..",
    ".oLLMMDo.",
    "oLLLMMDDo",
    "oLLMMMDDo",
    "oLLMMDDDo",
    "oLMMMDDDo",
    ".oMMDDDo.",
    "..oMDDo..",
    "...oDo...",
    "....o....",
]
BIG_CRYSTAL = [                  # 11 x 14 (blue)
    ".....o.....",
    "....oWo....",
    "...oWLMo...",
    "..oLLLMMo..",
    ".oLLLMMMDo.",
    "oLLLLMMMDDo",
    "oLLLMMMDDDo",
    "oLLLMMMDDDo",
    "oLLMMMDDDDo",
    ".oLMMMDDDo.",
    "..oMMDDDo..",
    "...oMDDo...",
    "....oDo....",
    ".....o.....",
]
PURPLE_CRACK = [(5, 4), (4, 5), (5, 6), (4, 7)]   # (x, y) in the small crystal: its crack
RED = {"o": rgb('#2a0608'), "W": rgb('#fff0d0'), "L": rgb('#ff8a6a'), "M": rgb('#e0342a'), "D": rgb('#8a1418'),
       "F": (255, 190, 70, 200), "f": (255, 100, 40, 150)}
RED_HOT = dict(RED, L=rgb('#ffc8a0'), M=rgb('#ff5a3a'), D=rgb('#c8281a'))
RED_FLASH = dict(RED, L=rgb('#fff6e0'), M=rgb('#ffb080'), D=rgb('#ff6a40'))
PURPLE = {"o": rgb('#12061e'), "W": rgb('#ffffff'), "L": rgb('#e0a8ff'), "M": rgb('#a050e0'), "D": rgb('#5a2090')}
BLUE = {"o": rgb('#06121e'), "W": rgb('#ffffff'), "L": rgb('#c8f0ff'), "M": rgb('#5ab8f0'), "D": rgb('#2a5a9a')}
BLUE_GLOW = (140, 220, 255, 70)
SPARK = rgb('#ffffff')
BOB = (0, -1, -1, 0)             # px up per idle frame
MARGIN = 2                       # px round the crystal (flames, glow, shards)

def outline_cells(rows):
    """The outline's cells (x, y), top first - the spark runs along them."""
    return sorted(((x, y) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch == "o"), key=lambda p: p[1])

def edge_neighbours(im):
    """The empty pixels touching the picture."""
    out = []
    for y in range(im.height):
        for x in range(im.width):
            if im.getpixel((x, y))[3]:
                continue
            if any(0 <= x + dx < im.width and 0 <= y + dy < im.height and im.getpixel((x + dx, y + dy))[3] == 255
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out.append((x, y))
    return out

def crystal(kind, frame=1, pose=""):
    rows = BIG_CRYSTAL if kind == "blue" else SMALL_CRYSTAL
    colours = {"red": RED, "purple": PURPLE, "blue": BLUE}[kind]
    if pose == "_aim": colours = RED_HOT
    if pose == "_shoot": colours = RED_FLASH
    w, h = len(rows[0]) + 2 * MARGIN, len(rows) + 3          # + a row above (floating), a gap and the shadow
    size = (w, h)
    bob = BOB[frame % len(BOB)] if not pose else 0
    body = draw(rows, colours, size, (MARGIN, 1 + bob))
    if kind == "purple":                                       # the crack
        for x, y in PURPLE_CRACK:
            body.putpixel((x + MARGIN, y + 1 + bob), colours["o"])
    rng = random.Random(f"{kind}{frame}{pose}")
    if kind == "red":                                          # burning edges: flames licking upwards
        flames = [p for p in edge_neighbours(body) if p[1] < h - 6]
        count = {"": 7, "_aim": 12, "_shoot": 16}[pose]
        for x, y in rng.sample(flames, min(count, len(flames))):
            body.putpixel((x, y), RED["F"] if rng.random() < 0.5 else RED["f"])
    if kind == "blue":                                         # a cold glow all round
        glow = Image.new('RGBA', size)
        for x, y in edge_neighbours(body):
            glow.putpixel((x, y), BLUE_GLOW)
        body = Image.alpha_composite(glow, body)
    if kind == "purple":                                       # two little shards floating beside it, the other way
        for x, y in ((0, 4 - bob), (w - 2, 8 - bob)):
            body.putpixel((x, y), colours["L"]); body.putpixel((x + 1, y), colours["M"])
            body.putpixel((x, y + 1), colours["D"])
    edge = outline_cells(rows)
    sx, sy = edge[(frame * 3) % len(edge)]                     # the spark, a little further each frame
    body.putpixel((sx + MARGIN, sy + 1 + bob), SPARK)
    for x in range(MARGIN + 1, w - MARGIN - 1):                # its shadow (it floats)
        body.putpixel((x, h - 1), FLY_SHADOW)
    return body

# --- the voidling (19 x 13, 24.11 Filip: scary, 4 tentacles at its sides like an octopus, outlined all round): ------
# a ball of nothing with angry glowing eyes and a mouth full of teeth (width 26)
VOIDLING = {"P": rgb('#a050e0'), "K": rgb('#0a0716'), "k": rgb('#1e1236'), "E": rgb('#ff3a8a'), "e": rgb('#2a0010'),
            "W": rgb('#e8d8f0'), "m": rgb('#3a0a2a'), "T": rgb('#7a4ac0'), "t": rgb('#e8c0ff'), "O": rgb('#05030c'),
            "#": SHADOW}
VOIDLING_BODY = [
    "...PPPPP...",
    ".PPKKKKKPP.",
    "kKKKKKKKKKk",
    "kKEKKKKKEKk",
    "kKKEeKeEKKk",
    "kKKKKKKKKKk",
    "kKWmWmWmWKk",
    ".kmWmWmWmk.",
    "..kkkkkkk..",
]
VOIDLING_SIZE = (19, 13)
BODY_AT = (4, 1)                 # the body's top left on the picture
TENTACLES = ((0, 3, -1, -1), (0, 7, -1, 1), (10, 3, 1, -1), (10, 7, 1, 1))   # body x, y, out (-1 left), curl (-1 up)
TENTACLE_LENGTH = 4
TENTACLE_THICK = 1               # bits (from the body) drawn 2 px thick
TENTACLE_PHASE = {"": 0.0, "_walk1": 2.1, "_walk2": 4.2}   # how far along its wave each pose is

def outlined(im, colour):
    """Every empty pixel touching the picture (the shadow aside) gets the outline colour."""
    out = im.copy()
    for x, y in edge_neighbours(im):
        out.putpixel((x, y), colour)
    return out

def voidling(tag=""):
    im = Image.new('RGBA', VOIDLING_SIZE)
    im.alpha_composite(draw(VOIDLING_BODY, VOIDLING), BODY_AT)
    phase = TENTACLE_PHASE[tag]
    for n, (bx, by, out, curl) in enumerate(TENTACLES):
        last_y = BODY_AT[1] + by
        for seg in range(1, TENTACLE_LENGTH + 1):
            wave = math.sin(phase + seg * 1.2 + n * 1.6) * 0.9
            x = BODY_AT[0] + bx + out * seg
            y = BODY_AT[1] + by + round(curl * seg * 0.7 + wave * min(seg, 2) / 2)
            colour = VOIDLING["t"] if seg == TENTACLE_LENGTH else VOIDLING["T"]
            step = 1 if y >= last_y else -1
            cells = [(x, yy) for yy in range(last_y, y + step, step)]   # joined to the last bit (no gaps)
            if seg <= TENTACLE_THICK:
                cells += [(x, yy + 1) for _, yy in cells]               # thick near the body
            for cx, cy in cells:
                if 1 <= cx < VOIDLING_SIZE[0] - 1 and 1 <= cy < VOIDLING_SIZE[1] - 2:
                    im.putpixel((cx, cy), colour)
            last_y = y
    im = outlined(im, VOIDLING["O"])
    for x in range(BODY_AT[0] + 1, BODY_AT[0] + 10):         # its shadow
        im.putpixel((x, VOIDLING_SIZE[1] - 1), VOIDLING["#"])
    return im

# --- the Factory's Toy Soldier and Scrap Beetle, remembered wrong ---------------------------------------------------
VOID_RAMP = [rgb('#0a0716'), rgb('#241a52'), rgb('#3a2a6a'), rgb('#5e5878'), rgb('#8a84a0'), rgb('#d8cce8')]
REMEMBERED = {                   # the Factory's colours -> the Void's (the rest goes by brightness along VOID_RAMP)
    (26, 12, 16): rgb('#0a0716'), (42, 58, 138): rgb('#241a52'), (106, 110, 120): rgb('#5e5878'),   # soldier
    (200, 48, 42): rgb('#7a2a6a'), (232, 192, 64): rgb('#b07ac8'), (242, 200, 160): rgb('#8a84a0'),
    (244, 240, 232): rgb('#d8cce8'),
    (18, 19, 24): rgb('#0a0716'), (62, 65, 76): rgb('#2a1e4a'), (94, 98, 112): rgb('#4a3a8a'),
    (138, 143, 156): rgb('#7a6aa8'), (160, 96, 42): rgb('#c83aa8'), (224, 228, 236): rgb('#d8cce8'),   # beetle (violet veins)
}
GLITCH_SPLIT = (111, 242, 255, 200)   # the cyan sliver where a row tore off
GLITCH_ROWS = 2                       # rows shifted per picture

def remember(colour):
    if colour[3] < 255:
        return colour                                          # the shadow stays
    if colour[:3] in REMEMBERED:
        return REMEMBERED[colour[:3]]
    light = (colour[0] * 30 + colour[1] * 59 + colour[2] * 11) / 25500
    return VOID_RAMP[min(len(VOID_RAMP) - 1, int(light * len(VOID_RAMP)))]

def glitched(source, seed):
    """The picture recoloured, 1 px wider on both sides, a couple of its rows torn sideways."""
    w, h = source.size
    out = Image.new('RGBA', (w + 2, h))
    for y in range(h):
        for x in range(w):
            px = source.getpixel((x, y))
            if px[3]:
                out.putpixel((x + 1, y), remember(px))
    rng = random.Random(seed)
    solid = [y for y in range(h) if any(source.getpixel((x, y))[3] == 255 for x in range(w))]
    for y in rng.sample(solid, min(GLITCH_ROWS, len(solid))):
        shift = rng.choice((-1, 1))
        row = [out.getpixel((x, y)) for x in range(w + 2)]
        for x in range(w + 2):
            out.putpixel((x, y), (0, 0, 0, 0))
        for x, px in enumerate(row):
            if px[3] and 0 <= x + shift < w + 2:
                out.putpixel((x + shift, y), px)
        left = next(x for x, px in enumerate(row) if px[3])
        tear = left if shift > 0 else max(x for x, px in enumerate(row) if px[3])
        out.putpixel((tear, y), GLITCH_SPLIT)
    return out

FACTORY = {"void_soldier": ("toy_soldier", ("", "_walk1", "_walk2", "_shoot")),
           "void_beetle": ("scrap_beetle", ("", "_walk1", "_walk2"))}

def sprites(enemies_folder):
    made = {}
    for k in range(4):
        for kind in ("red", "purple", "blue"):
            made[f"{kind}_crystal_idle{k + 1}"] = crystal(kind, k)
    for kind in ("red", "purple", "blue"):
        made[f"{kind}_crystal"] = crystal(kind, 0)
    made["red_crystal_aim"] = crystal("red", 0, "_aim")
    made["red_crystal_shoot"] = crystal("red", 0, "_shoot")
    for tag in TENTACLE_PHASE:
        made[f"voidling{tag}"] = voidling(tag)
    for name, (source, tags) in FACTORY.items():
        for tag in tags:
            picture = Image.open(f"{enemies_folder}/{source}{tag}.png").convert('RGBA')
            made[f"{name}{tag}"] = glitched(picture, name + tag)
    return made

if __name__ == "__main__":
    for name, im in sprites(sys.argv[1]).items():
        im.save(f"{sys.argv[2]}/{name}.png"); print(name, im.size)
