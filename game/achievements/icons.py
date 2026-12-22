# The achievements' icons (13.11): assets/img/menu/achievements/<id>.png (tools/make_achievement_icons.py),
# "locked.png" for a hidden one not reached yet. Loaded once per size; a missing file = a plain placeholder.
# (27.11, Filip) a hidden one is grey until reached; once reached its icon is in a pink -> light blue gradient
# (secret(name)) - a reward for finding it.

import os

import pygame

FOLDER = os.path.join("assets", "img", "menu", "achievements")
SECRET_PINK, SECRET_BLUE = (255, 156, 210), (150, 214, 255)     # top-left -> bottom-right
SECRET_MID = (206, 186, 236)                                   # the other two corners (a soft lilac between)
SECRET_GLOW = 128                                              # how much of the gradient shows even on dark pixels
_raw, _sized = {}, {}


def icon(name, size, dim=False):
    """The icon `name` at `size` px; dim = greyed out (not reached yet)."""
    key = (name, size, dim)
    if key not in _sized:
        picture = pygame.transform.smoothscale(raw(name), (size, size))
        if dim:
            picture = pygame.transform.grayscale(picture)
            picture.fill((90, 90, 90, 255), special_flags=pygame.BLEND_RGBA_MULT)
        _sized[key] = picture
    return _sized[key]


def secret(name, size):
    """(27.11) The achievement's icon tinted with a diagonal pink -> light blue gradient (a hidden one, reached)."""
    key = (name, size, "secret")
    if key not in _sized:
        grey = pygame.transform.grayscale(pygame.transform.smoothscale(raw(name), (size, size)))
        corners = pygame.Surface((2, 2), pygame.SRCALPHA)
        for xy, colour in (((0, 0), SECRET_PINK), ((1, 0), SECRET_MID), ((0, 1), SECRET_MID), ((1, 1), SECRET_BLUE)):
            corners.set_at(xy, (*colour, 255))
        gradient = pygame.transform.smoothscale(corners, (size, size))      # bilinear: a smooth diagonal blend
        glow = gradient.copy()
        glow.fill((SECRET_GLOW, SECRET_GLOW, SECRET_GLOW, 255), special_flags=pygame.BLEND_RGBA_MULT)
        picture = gradient.copy()
        picture.blit(grey, (0, 0), special_flags=pygame.BLEND_RGB_MULT)       # the icon's light and shade ...
        picture.blit(glow, (0, 0), special_flags=pygame.BLEND_RGB_ADD)        # ... over a base of the gradient
        shape = grey.copy()
        shape.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_MAX)  # white, the icon's own alpha
        picture.blit(shape, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        _sized[key] = picture
    return _sized[key]


def raw(name):
    if name not in _raw:
        path = os.path.join(FOLDER, name + ".png")
        try:
            _raw[name] = pygame.image.load(path).convert_alpha()
        except (pygame.error, FileNotFoundError):
            _raw[name] = placeholder()
    return _raw[name]


def placeholder():
    surface = pygame.Surface((96, 96), pygame.SRCALPHA)
    pygame.draw.rect(surface, (60, 50, 80), surface.get_rect(), 0, 18)
    pygame.draw.rect(surface, (160, 140, 200), surface.get_rect(), 4, 18)
    return surface
