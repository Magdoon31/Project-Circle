# PIXEL FONT (27.11, Filip): the fights' own pixel letters (assets/img/menu/pixel_font.png, tools/make_pixel_font.py)
# - for the boss's name over its HP bar, readable on any floor: a cream -> lavender gradient, a dark outline all
# round, a soft shadow down-right, bold (2 px strokes), made bigger by whole pixels. Capitals only (text is upper-cased).
#   text(words, scale, colours=None)   the words as a picture (kept: made once), or None without the sheet
import pygame

from game.lib import sprites as SPR

SHEET = "menu/pixel_font"
CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,:;!?'\"-+/()&%$#*= "   # the sheet's order (= tools/make_pixel_font.py)
CELL_W, CELL_H, PER_ROW = 8, 9, 16
GLYPH_H = 7
GAP = 1                          # file px between two letters
CREAM = [(255, 252, 240), (255, 248, 228), (250, 238, 226), (240, 222, 236), (222, 198, 236), (200, 170, 228),
         (180, 146, 216)]        # top -> bottom of a letter (one colour per row)
BOLD = True                      # every stroke 2 px wide (the sheet's letters are 1 px: thin when scaled up)
OUTLINE = (36, 16, 56)
SHADOW = (16, 6, 26, 150)

_glyphs = {}
_made = {}


def _glyph(ch):
    """(the letter's white pixels as a set of (x, y), its width) - read from the sheet once."""
    if ch not in _glyphs:
        sheet = SPR.load(SHEET)
        i = CHARS.find(ch)
        if sheet is None or i < 0:
            return None
        ox, oy = (i % PER_ROW) * CELL_W, (i // PER_ROW) * CELL_H
        pixels, width = set(), 0
        for y in range(CELL_H):
            for x in range(CELL_W):
                a = sheet.get_at((ox + x, oy + y)).a
                if a > 0:
                    width = max(width, x + 1)
                    if a > 127 and y < GLYPH_H:
                        pixels.add((x, y))
        _glyphs[ch] = (pixels, width)
    return _glyphs[ch]


def text(words, scale, colours=None):
    """The words in pixel letters, `scale` times bigger (a whole number) - or None when the sheet is missing."""
    colours = colours or CREAM
    key = (words, scale, tuple(colours))
    if key in _made:
        return _made[key]
    letters = [_glyph(ch) or _glyph("?") for ch in words.upper()]
    if not letters or any(g is None for g in letters):
        return None
    pixels, x = set(), 2                                  # 2 px margin: the outline + the shadow
    for glyph_pixels, width in letters:
        pixels |= {(x + px + bold, 2 + py) for px, py in glyph_pixels for bold in ((0, 1) if BOLD else (0,))}
        x += width + GAP + (1 if BOLD else 0)
    w, h = x - GAP + 3, GLYPH_H + 5
    art = pygame.Surface((w, h), pygame.SRCALPHA)
    ring = {(px + dx, py + dy) for px, py in pixels for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - pixels
    for px, py in {(px + 1, py + 1) for px, py in ring | pixels} - ring - pixels:
        art.set_at((px, py), SHADOW)                      # the shadow, down-right of the outline
    for px, py in ring:
        art.set_at((px, py), OUTLINE + (255,))
    for px, py in pixels:
        row = min(len(colours) - 1, (py - 2) * len(colours) // GLYPH_H)
        art.set_at((px, py), tuple(colours[row]) + (255,))
    picture = pygame.transform.scale(art, (w * scale, h * scale))
    _made[key] = picture
    return picture
