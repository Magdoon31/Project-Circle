# The Void fight's parts (pixel art 1:4, 24.11) -> assets/img/combat/objects:
#   milo_memory.png + _idle1.._idle4 (11 x 12): Milo's memory - a little see-through ghost orb with eyes, floating
#       up and down (void_parts.MiloMemory; the ring round him - ready / getting ready - stays drawn by the game)
#   void_hand.png (16 x 12): the shot that knocks your weapon away - a black clawed hand of nothing reaching right,
#       a violet edge (the game turns it the way it flies)
# Run: py tools/make_void_parts.py <folder>
import sys
from PIL import Image

def rgb(h, a=255): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (a,)

def draw(rows, colours, size=None, at=(0, 0)):
    im = Image.new('RGBA', size or (len(rows[0]), len(rows)))
    for y, row in enumerate(rows):
        assert len(row) == len(rows[0]), (y, row)
        for x, ch in enumerate(row):
            if ch != ".":
                im.putpixel((x + at[0], y + at[1]), colours[ch])
    return im

# --- Milo's memory ---------------------------------------------------------------------------------------------------
MILO = {"o": (60, 110, 170, 220), "B": (170, 210, 255, 170), "L": (220, 240, 255, 200), "W": (255, 255, 255, 230),
        "e": rgb('#1e3260')}
MILO_ROWS = [
    "...ooooo...",
    ".ooBBBBBoo.",
    ".oBLLBBBBo.",
    "oBLWLBBBBBo",
    "oBLLBBBBBBo",
    "oBBeBBBeBBo",
    "oBBeBBBeBBo",
    "oBBBBBBBBBo",
    ".oBBBBBBBo.",
    ".ooBBBBBoo.",
    "...ooooo...",
]
BOB = (1, 0, 0, 1)               # px down per frame (the picture is 1 px taller than him)

def milo(frame):
    return draw(MILO_ROWS, MILO, (11, 12), (0, BOB[frame]))

# --- the void hand ---------------------------------------------------------------------------------------------------
HAND = {"K": rgb('#0a0716'), "k": rgb('#1e1236'), "W": rgb('#f0e0ff'), "P": rgb('#a050e0'),
        "s": (160, 80, 224, 110)}
HAND_ROWS = [                    # (16 x 12) claws to the right, a violet rim light on its edges
    "......PPPPP.....",
    ".....PKKKKKKW...",
    "....PKKP........",
    "...PKKPPPPPP....",
    "..PKKKKKKKKKKW..",
    ".PKKKKkPPPPPPP..",
    "sPKKKkKKKKKKKKKW",
    ".PKKKKkPPPPPPP..",
    "..PKKKKKKKKKKW..",
    "...PKKPPPPPP....",
    "....PKKKKKKW....",
    "s....PPPPP......",
]

def hand():
    return draw(HAND_ROWS, HAND)

SPRITES = {"milo_memory": lambda: milo(1), "void_hand": hand}
for k in range(4):
    SPRITES[f"milo_memory_idle{k + 1}"] = (lambda f: lambda: milo(f))(k)

if __name__ == "__main__":
    for name, make in SPRITES.items():
        im = make(); im.save(f"{sys.argv[1]}/{name}.png"); print(name, im.size)
