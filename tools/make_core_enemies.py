# The Core enemies (pixel art 1:4, 24.11). Like the Core's obstacles: organic-mechanical - bones and flesh with metal
# plates, red cables and a red glow. Outline = a very dark shade; a black half-transparent shadow (the fly floats: its
# shadow lies apart); they face RIGHT (the game mirrors).
# Poses (sprites.py): skeleton _walk1/_walk2, guard (14 x 14) _walk1/_walk2 (a heavy step), fly (11 x 11) _idle1.._idle4
# (wings), generator (none), liche _shoot (the staff's orb flashes) + _spin1.._spin4 (turning round: right, back,
# left, front - while its sprinkler fires).
# Run: py tools/make_core_enemies.py <folder>
import sys
from PIL import Image

def rgb(h, a=255): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (a,)
SHADOW = (0, 0, 0, 90)
FLY_SHADOW = (0, 0, 0, 70)
# the Core's palette (tools/make_core_obstacles.py)
M_LIGHT, M_MID, M_DARK, M_DEEP, M_OUT = rgb('#8a8f9c'), rgb('#5e6270'), rgb('#3e414c'), rgb('#2a2c34'), rgb('#0c0d12')
RIVET = rgb('#b4b8c4')
FLESH_LIGHT, FLESH, FLESH_DARK = rgb('#d0566a'), rgb('#a8344a'), rgb('#6e1c2e')
GLOW, GLOW_CORE = rgb('#ff3a50'), rgb('#ffb0b8')
CABLE_RED = rgb('#b0283c')
BONE, BONE_SHADE, BONE_OUT = rgb('#d8d0c0'), rgb('#9a9282'), rgb('#1a1210')

def draw(rows, colours):
    h, w = len(rows), len(rows[0])
    im = Image.new('RGBA', (w, h))
    for y, row in enumerate(rows):
        assert len(row) == w, (y, row, len(row), w)
        for x, ch in enumerate(row):
            if ch != ".": im.putpixel((x, y), colours[ch])
    return im

def overlay(base, rows, colours):
    return Image.alpha_composite(base, draw(rows, colours))

# --- Skeleton (13 x 13): bones bolted with metal plates, a cable for a neck, a red glow in its chest -----------------
SKELETON = {"o": BONE_OUT, "B": BONE, "b": BONE_SHADE, "M": M_MID, "R": GLOW, "c": CABLE_RED, "#": SHADOW}
SKELETON_TOP = [
    "....ooooo....",
    "...oBBBBBo...",
    "..oMMBBBBBo..",
    "..oMBoRBoRo..",
    "..oBBBBBBBo..",
    "...oBoBoBo...",
    "..ooocccoo...",
    ".oBBoBMBoBBo.",
    ".oBoBoRoBoBo.",
    ".oboBoBoBobo.",
    "...oBMMBo....",
]
SKELETON_LEGS = {"": "...oBo.oBo...", "_walk1": "..oBo...oBo..", "_walk2": "....oBooBo..."}
SKELETON_SHADOW = "..#########.."

def skeleton(tag=""):
    return draw(SKELETON_TOP + [SKELETON_LEGS[tag], SKELETON_SHADOW], SKELETON)

# --- Guard (14 x 14, was 11 x 11 - width 28): a heavy armoured guard, a red visor and a red lamp on its chest ----------
GUARD = {"o": M_OUT, "L": M_LIGHT, "M": M_MID, "D": M_DARK, "R": GLOW, "c": CABLE_RED, "#": SHADOW}
GUARD_TOP = [
    ".....oooo.....",
    "....oLLLMo....",
    "....oLMMMo....",
    "....oMMRRo....",
    "....oDDDDo....",
    "..ooooMMoooo..",
    ".oLLMoMMoLMMo.",
    ".oMMDoRMoMDDo.",
    ".oDDooMMooDDo.",
    "..ooDcMMcDoo..",
    "...oDDDDDDo...",
]
GUARD_LEGS = {
    "": ["...oMMo.oMMo..", "..oDDDo.oDDDo."],
    "_walk1": ["..oMMo...oMMo.", ".oDDDo...oDDDo"],
    "_walk2": ["....oMMooMMo..", "...oDDDooDDDo."],
}
GUARD_SHADOW = "..##########.."

def guard(tag=""):
    return draw(GUARD_TOP + GUARD_LEGS[tag] + [GUARD_SHADOW], GUARD)

# --- Fly (11 x 11, was 9 x 9 - width 22): a metal fly with a fleshy, poison-green-spotted tail ----------------------
FLY = {"o": M_OUT, "M": M_LIGHT, "m": M_MID, "F": FLESH, "f": FLESH_DARK, "P": rgb('#7aff4a'), "E": GLOW,
       "W": (220, 230, 240, 140), "w": (255, 255, 255, 200), "#": FLY_SHADOW}
FLY_BODY = [
    "...........",
    "...........",
    "...........",
    "...........",
    "..ooo..ooo.",
    ".oFFFoommEo",
    "oFPFFomMMmo",
    "oFfPFommmo.",
    "..ooo..o.o.",
    "...........",
    "...#####...",
]
FLY_WINGS = [                    # up, middle, down (then middle again)
    ["...ww......", "..wWWw.....", "..wWWw.....", "...wWw.....", "....w......"],
    ["...........", "...........", "..wwww.....", ".wWWWWw....", "..wwww....."],
    ["...........", "...........", "...........", "...wwwww...", "..wWWWWw...", ".wWWWw....."],
]
WING_ORDER = (0, 1, 2, 1)

def fly(frame):
    wings = FLY_WINGS[WING_ORDER[frame]]
    return overlay(draw(FLY_BODY, FLY), wings + ["." * 11] * (11 - len(wings)), FLY)

# --- Generator (15 x 15): a metal box with a beating flesh core behind a frame, red cables, dripping glue -------------
GENERATOR = {"o": M_OUT, "L": M_LIGHT, "M": M_MID, "D": M_DARK, "F": FLESH, "f": FLESH_DARK, "R": GLOW, "W": GLOW_CORE,
             "c": CABLE_RED, "V": RIVET, "Y": rgb('#ffd23a'), "#": SHADOW}
GENERATOR_ROWS = [
    "....ooooooo....",
    "...oLLLLLLLo...",
    "..oMMMMMMMMMo..",
    ".oMDoooooooDMo.",
    ".oMofFFFFFfoMo.",
    ".oMoFFRRRFFoMo.",
    ".oMoFRWRRRFoMo.",
    ".oMoFFRRRFFoMo.",
    ".oMofFFFFFfoMo.",
    ".oMDoooooooDMo.",
    ".oMMcMMMMMcMMo.",
    ".oDDcDDVDDcDDo.",
    "..oocooooocoo..",
    "...oc..Y..co...",
    ".#############.",
]

def generator():
    return draw(GENERATOR_ROWS, GENERATOR)

# --- Liche (15 x 15): a skull in a dark hood, a robe with red trims, a metal staff with a ghostly orb ----------------
LICHE = {"o": rgb('#0c0a12'), "H": rgb('#3e3a4c'), "h": rgb('#2a2634'), "T": CABLE_RED, "B": BONE, "E": GLOW,
         "S": M_MID, "G": rgb('#d8b8ff'), "g": (190, 140, 255, 150), "W": rgb('#ffffff'), "#": SHADOW}
LICHE_BODY = [                   # 12 wide; the staff (3 wide) goes on the right
    "....ooooo...",
    "...oHHHHHo..",
    "..oHHhhhHHo.",
    "..oHhBBBhHo.",
    "..oHhEBEBHo.",
    "..oHhBoBoHo.",
    "...oHhBBHo..",
    "..oHHToTHHo.",
    ".oHHhHTHhHHo",
    ".oHhHHTHHhHo",
    ".oHhHHTHHhHo",
    "oHhHHHTHHhHo",
    "oTTTTTTTTTTo",
    ".oooooooooo.",
    ".##########.",
]
LICHE_HEADS = {                  # rows 3..6 when it turns away / to the front
    "back": ["..oHhhhhhHo.", "..oHhhhhhHo.", "..oHhhhhhHo.", "...oHhhhHo.."],
    "front": ["..oHhBBBhHo.", "..oHhEBEhHo.", "..oHhBoBhHo.", "...oHBBBHo.."],
}
STAFF = [".o.", "oGo", "oWo", ".o.", ".S.", ".S.", ".S.", ".S.", "BS.", ".S.", ".S.", ".S.", ".S.", ".o.", "##."]
STAFF_FLASH = ["gWg", "WWW", "WWW", "gWg"]                   # the orb's top 4 rows when it shoots
SPIN = ("side", "back", "left", "front")                      # right, back, left (mirrored), front

def liche(pose="", view="side"):
    body = list(LICHE_BODY)
    if view in LICHE_HEADS:
        body[3:7] = LICHE_HEADS[view]
    staff = list(STAFF)
    if pose == "_shoot":
        staff[0:4] = STAFF_FLASH
    im = draw([b + s for b, s in zip(body, staff)], LICHE)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if view == "left" else im

SPRITES = {}
for tag in SKELETON_LEGS:
    SPRITES[f"skeleton{tag}"] = (lambda t: lambda: skeleton(t))(tag)
for tag in GUARD_LEGS:
    SPRITES[f"guard{tag}"] = (lambda t: lambda: guard(t))(tag)
SPRITES["fly"] = lambda: fly(1)
for k in range(4):
    SPRITES[f"fly_idle{k + 1}"] = (lambda f: lambda: fly(f))(k)
SPRITES["generator"] = generator
SPRITES["liche"] = lambda: liche()
SPRITES["liche_shoot"] = lambda: liche("_shoot")
for k, view in enumerate(SPIN):
    SPRITES[f"liche_spin{k + 1}"] = (lambda v: lambda: liche(view=v))(view)

if __name__ == "__main__":
    for name, make in SPRITES.items():
        im = make(); im.save(f"{sys.argv[1]}/{name}.png"); print(name, im.size)
