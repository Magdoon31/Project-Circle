# USER FILES (22.12): the saves, the settings and the achievements are kept in game/text. That folder is not in the
# repository (git doesn't keep empty folders), so a fresh copy of the game has none - and saving crashed with
# "No such file or directory: game/text/save1.json". Everything that writes there opens its file with this.

import os


def open_to_write(path):
    """The file opened for writing; its folder is made first if it is missing."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return open(path, "w", encoding="utf-8")
