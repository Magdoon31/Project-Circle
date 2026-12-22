# (02.12, Filip) Moves every enemy's and boss's pictures into a folder of its own, once:
#   assets/img/combat/bosses/frost_golem_f2_walk1.png -> assets/img/combat/bosses/frost_golem/frost_golem_f2_walk1.png
# Whose picture it is: the longest enemy name (game/combat/enemy/enemy_database.py) the file's name is, or starts
# with + "_" (milo_core_beat1 -> milo_core, milo_fallen -> milo); a picture of no enemy there (mascot, robo-bomber...)
# goes to the shortest name of a picture beside it that its name starts with (mascot_dark_spin1 -> mascot).
# The game finds the pictures in their folders by the same names as before (game/lib/sprites.py, path_of).
# Run from the game's folder:  py tools/split_sprites.py        (--dry: only show what would move)
import os
import re
import sys

FOLDERS = [os.path.join("assets", "img", "combat", "bosses"), os.path.join("assets", "img", "combat", "enemies")]
DATABASE = os.path.join("game", "combat", "enemy", "enemy_database.py")


def enemy_names():
    with open(DATABASE, encoding="utf-8") as file:
        text = file.read()
    return sorted(set(re.findall(r'^\s*"([a-z0-9_\-]+)": \[', text, re.M)), key=len, reverse=True)


def owner(file, names, beside):
    for name in names:
        if file == name or file.startswith(name + "_"):
            return name
    starts = [other for other in beside if file == other or file.startswith(other + "_")]
    return min(starts, key=len) if starts else None


def split(folder, names, dry):
    files = sorted(f[:-4] for f in os.listdir(folder) if f.endswith(".png") and os.path.isfile(os.path.join(folder, f)))
    moved, left = 0, []
    for file in files:
        who = owner(file, names, files)
        if who is None:
            left.append(file)
            continue
        target = os.path.join(folder, who)
        if not dry:
            os.makedirs(target, exist_ok=True)
            os.replace(os.path.join(folder, file + ".png"), os.path.join(target, file + ".png"))
        moved += 1
    print(f"{folder}: {moved} moved" + (" (dry run)" if dry else "") + (f", left: {', '.join(left)}" if left else ""))


if __name__ == "__main__":
    dry = "--dry" in sys.argv
    names = enemy_names()
    for folder in FOLDERS:
        split(folder, names, dry)
