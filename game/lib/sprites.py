# SPRITES (13.11): the one place that loads pictures from assets/img (list and sizes: SPRITES.md).
# A picture is named by its path under assets/img without ".png", e.g. "combat/enemies/slime_small".
# A missing file is fine: you get None and the game draws its old shape instead - so sprites can come one by one.
# Pictures are loaded once and kept (also the scaled copies); clear() forgets them all (F5 in the game: new files
# show up without a restart).
# (02.12, Filip) Every enemy and boss has its own folder: combat/bosses/frost_golem/frost_golem_f2_walk1.png. The
# names stay the same ("combat/bosses/frost_golem_f2_walk1"): path_of finds the folder - the longest folder name the
# file's name starts with (milo_core_beat1 -> milo_core/, milo_fallen -> milo/). A picture still lying loose in
# combat/bosses or combat/enemies is found there too (tools/split_sprites.py moves them into their folders).
#   load(name)               the picture as it is (or None)
#   pixel(name, scale)       pixel art: bigger by a whole number, no smoothing (the fights: x2)
#   to_size(name, size, ...) a fixed size; smooth = False keeps the pixels hard
#   variants(name)           [name, name_2, name_3, ...] - those that exist (a missing name_2 ends the list)
#   pick(names, x, y)        always the same one for the same spot (so a floor doesn't flicker)
#   nine_slice(name, size, scale, corner, tile, tint)   (27.11) a stretchable panel: corners as drawn, the edges and
#                            the middle repeated in whole tiles; tint = a colour the picture is multiplied by
#   three_slice(name, width, scale, cap, tile, tint)    (27.11) the same along one row (a bar: two caps + a middle)

import os

import pygame

ROOT = os.path.join("assets", "img")
MAX_VARIANTS = 9
SPLIT = ("combat/bosses", "combat/enemies")   # (02.12) folders whose pictures sit in a folder per enemy / boss

_owners = {}                                  # (02.12) SPLIT folder -> its subfolders' names, longest first

_pictures = {}
_scaled = {}


def path_of(name):
    folder, _, file = name.rpartition("/")
    owner = _owner(folder, file) if folder in SPLIT else None
    if owner:
        path = os.path.join(ROOT, *folder.split("/"), owner, file + ".png")
        if os.path.exists(path):
            return path
    return os.path.join(ROOT, *name.split("/")) + ".png"


def _owner(folder, file):
    """(02.12) Whose folder a picture is in: the longest subfolder name that is the file's name or its start + "_"."""
    if folder not in _owners:
        path = os.path.join(ROOT, *folder.split("/"))
        names = [d for d in os.listdir(path) if os.path.isdir(os.path.join(path, d))] if os.path.isdir(path) else []
        _owners[folder] = sorted(names, key=len, reverse=True)
    return next((d for d in _owners[folder] if file == d or file.startswith(d + "_")), None)


def load(name):
    if name not in _pictures:
        _pictures[name] = _read(path_of(name))
    return _pictures[name]


def _read(path):
    if not os.path.exists(path):
        return None
    try:
        picture = pygame.image.load(path)
        return picture.convert_alpha() if pygame.display.get_surface() else picture
    except pygame.error:
        return None


def pixel(name, scale):
    """Pixel art `scale` times bigger with hard pixels (or None)."""
    picture = load(name)
    if picture is None:
        return None
    key = (name, "x", scale)
    if key not in _scaled:
        w, h = picture.get_size()
        _scaled[key] = pygame.transform.scale(picture, (round(w * scale), round(h * scale)))
    return _scaled[key]


def _tinted(picture, tint):
    if tint is not None:
        picture.fill(tuple(tint[:3]) + (255,), special_flags=pygame.BLEND_RGBA_MULT)
    return picture


def _spans(length, edge, middle_from, middle_to, source_length):
    """[(source start, target start, size)] along one side: the first `edge` px, then the middle tile again and
    again, then the last `edge` px (the target is `length` file px long)."""
    out = [(0, 0, edge)]
    x, tile = edge, middle_to - middle_from
    while x < length - edge:
        size = min(tile, length - edge - x)
        out.append((middle_from, x, size))
        x += size
    out.append((source_length - edge, length - edge, edge))
    return out


def nine_slice(name, size, scale, corner, tile, tint=None):
    """(27.11) The panel `name` (corner px corners, a tile px middle) built `size` (screen px) big - or None."""
    picture = load(name)
    if picture is None:
        return None
    w = max(2 * corner + 1, round(size[0] / scale))
    h = max(2 * corner + 1, round(size[1] / scale))
    key = ("nine", name, w, h, scale, tuple(tint) if tint else None)
    if key not in _scaled:
        pw, ph = picture.get_size()
        art = pygame.Surface((w, h), pygame.SRCALPHA)
        for sx, tx, sw in _spans(w, corner, corner, corner + tile, pw):
            for sy, ty, sh in _spans(h, corner, corner, corner + tile, ph):
                art.blit(picture, (tx, ty), pygame.Rect(sx, sy, sw, sh))
        art = _tinted(art, tint)
        _scaled[key] = pygame.transform.scale(art, (w * scale, h * scale))
    return _scaled[key]


def three_slice(name, width, scale, cap, tile, tint=None):
    """(27.11) The bar `name` (cap px caps, a tile px middle) built `width` screen px long - or None."""
    picture = load(name)
    if picture is None:
        return None
    w = max(2 * cap + 1, round(width / scale))
    key = ("three", name, w, scale, tuple(tint) if tint else None)
    if key not in _scaled:
        pw, ph = picture.get_size()
        art = pygame.Surface((w, ph), pygame.SRCALPHA)
        for sx, tx, sw in _spans(w, cap, cap, cap + tile, pw):
            art.blit(picture, (tx, 0), pygame.Rect(sx, 0, sw, ph))
        art = _tinted(art, tint)
        _scaled[key] = pygame.transform.scale(art, (w * scale, ph * scale))
    return _scaled[key]


def to_size(name, size, smooth=True, flip_x=False):
    """The picture at exactly `size` (w, h) - smooth (drawn art) or hard pixels (pixel art); flip_x = mirrored."""
    picture = load(name)
    if picture is None:
        return None
    size = (max(1, int(size[0])), max(1, int(size[1])))
    key = (name, size, smooth, flip_x)
    if key not in _scaled:
        scaled = (pygame.transform.smoothscale if smooth else pygame.transform.scale)(picture, size)
        _scaled[key] = pygame.transform.flip(scaled, True, False) if flip_x else scaled
    return _scaled[key]


def flipped(picture):
    """A mirrored copy (left <-> right), kept so it is made only once."""
    key = ("flip", id(picture))
    if key not in _scaled:
        _scaled[key] = (picture, pygame.transform.flip(picture, True, False))
    return _scaled[key][1]


def variants(name):
    found = [name] if load(name) is not None else []
    for k in range(2, MAX_VARIANTS + 1):
        if load(f"{name}_{k}") is None:
            break
        found.append(f"{name}_{k}")
    return found


def pick(names, x, y):
    """One of `names` for the spot (x, y) - random-looking, but always the same for the same spot."""
    if not names:
        return None
    return names[(x * 73856093 ^ y * 19349663) % len(names)]


def first(*names):
    """The first of these names that has a picture (or None)."""
    return next((n for n in names if load(n) is not None), None)


def clear():
    """Forget everything loaded (F5): the next draw reads the files again."""
    _pictures.clear()
    _scaled.clear()
    _owners.clear()
