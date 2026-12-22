import pygame

from game.menu.sprite_button import SpriteButton, load, scaled
from game.achievements.screen import AchievementsScreen
from game.lib import sprites as SPRITES

MENU_OPTIONS = ["return", "save", "settings", "stats", "achievements", "main menu", "quit game"]   # (13.11) Bestiary: a map button
MENU_FILES = {"settings": "btn_settings_esc", "achievements": "btn_achievements_esc"}   # (pictures shared with others)
MENU_BUTTON_H = 0.055             # (11.11) the menu's buttons are word pictures (game/menu/sprite_button.py), all as tall

# bright biomes: the text on the map (money, biome, quests) is drawn black there so it stays readable
BRIGHT_BIOMES = {"silverpine_tundra", "lunapark"}

# (22.12, Filip) the map's buttons (Inventory, Shop, Bestiary, Menu): (picture, plain box colour, text colour)
WHITE_BUTTON = ("menu/map_button_white", (244, 244, 248), (20, 20, 26))
BLACK_BUTTON = ("menu/map_button_black", (34, 34, 41), (245, 245, 250))
MAP_BUTTON_SCALE = 3              # one file pixel = 3 screen px (like the win screen's panel)
MAP_BUTTON_CORNER, MAP_BUTTON_TILE = 8, 8     # file px (tools/make_map_buttons.py)
MAP_BUTTON_ROWS = 18              # a button is this part of the screen's height
MAP_BUTTON_LIFT = 3               # px a button rises under the mouse
MAP_BUTTON_TEXT_DOWN = 3          # px: the font leaves room under its letters, so the word sits too high

class MapUI:
    def __init__(self, screen, sfx):
        self.screen = screen
        self.font_light = {"small" : pygame.font.Font("assets/font/Nexa-ExtraLight.ttf",18),
                            "mid" : pygame.font.Font("assets/font/Nexa-ExtraLight.ttf",36),
                            "large" : pygame.font.Font("assets/font/Nexa-ExtraLight.ttf",64)}
        self.font_heavy = {"small" : pygame.font.Font("assets/font/Nexa-Heavy.ttf",18),
                            "mid" : pygame.font.Font("assets/font/Nexa-Heavy.ttf",36),
                            "large" : pygame.font.Font("assets/font/Nexa-Heavy.ttf",64)}
        self.buttons = []
        self.selected_btn = -1
        self.player = None
        self.page = "map"
        self.sfx = sfx
        self.message = ""        # short info on the map, e.g. "Inventory full - item sold"
        self.message_timer = 0
        self.quests = None       # Game's QuestLog - short list under the Menu button
        self.font_quest = (pygame.font.Font("assets/font/Nexa-Heavy.ttf", max(14, screen.get_height() // 52)),
                           pygame.font.Font("assets/font/Nexa-ExtraLight.ttf", max(13, screen.get_height() // 58)))
        self.quest_note = ""     # "New Quest: ..." at the bottom of the screen
        self.quest_timer = 0
        self.saved_text = ""     # small autosave note in the bottom-left corner
        self.saved_timer = 0
        h = screen.get_height()
        self.menu_buttons = [SpriteButton(name, h * MENU_BUTTON_H, "esc", MENU_FILES.get(name)) for name in MENU_OPTIONS]
        self.achievements_progress = None   # (13.11) Game: counter -> this save's number
        self.achievements_screen = None
        self.make_bestiary = None           # (13.11) Game: () -> a BestiaryScreen (it needs the save's numbers)
        self.bestiary_screen = None
        self.make_stats = None              # (13.11) Game: () -> a StatsScreen with this save's numbers
        self.stats_screen = None
        self.settings_screen = None   # (11.11) Game's Settings screen (the same as in the main menu)
        self.back_button = SpriteButton("back", h * 0.05)
        self.menu_titles = {"menu": scaled(load("esc/title_paused"), h * 0.1),
                            "stats": scaled(load("esc/title_stats"), h * 0.1)}
        

        

    def draw(self):
        if self.page != "map":
            self.screen.fill((0, 0, 0))
        self.buttons = []
        if self.page == "map":
            menu_btn_rect = self.draw_map_buttons()

            text_color = (0, 0, 0) if self.player.biome in BRIGHT_BIOMES else (255, 255, 255)
            money_text = self.font_heavy["large"].render(f"{self.player.money}$", True, text_color)
            self.screen.blit(money_text, (self.screen.get_width()//50,self.screen.get_height()//50))
            name = self.player.biome.replace("_", " ").title()
            if getattr(self.player.map, "world", None) is not None and getattr(self.player.map.world, "pale", False):
                from game.world.pale_world import distort      # Pale World: the name is a little broken
                name = distort(name)
            biome_text = self.font_heavy["mid"].render(name, True, text_color)
            self.screen.blit(biome_text, (self.screen.get_width()//50, self.screen.get_height()//50 + money_text.get_height()))

            self.draw_quest_list(menu_btn_rect, text_color)

            if self.message_timer > 0:
                self.message_timer -= 1
                message_text = self.font_heavy["mid"].render(self.message, True, (255,255,255))
                message_text.set_alpha(min(255, self.message_timer * 6))   # fades out at the end
                self.screen.blit(message_text, (self.screen.get_width()//2 - message_text.get_width()//2, self.screen.get_height()//1.25))

            if self.quest_timer > 0:
                self.quest_timer -= 1
                note = self.font_heavy["mid"].render(self.quest_note, True, (255, 230, 60))
                plate = pygame.Rect(0, 0, note.get_width() + 40, note.get_height() + 16)
                plate.midbottom = (self.screen.get_width() // 2, self.screen.get_height() - self.screen.get_height() // 40)
                panel = pygame.Surface(plate.size, pygame.SRCALPHA)
                panel.fill((0, 0, 0, 170))
                panel.set_alpha(min(255, self.quest_timer * 6))
                note.set_alpha(min(255, self.quest_timer * 6))
                self.screen.blit(panel, plate.topleft)
                self.screen.blit(note, note.get_rect(center=plate.center))

            if self.saved_timer > 0:
                self.saved_timer -= 1
                saved = self.font_light["mid"].render(self.saved_text, True, (230, 230, 230))
                saved.set_alpha(min(255, self.saved_timer * 6))
                self.screen.blit(saved, (self.screen.get_width()//50, self.screen.get_height() - saved.get_height() - self.screen.get_height()//40))

        if self.page in ("menu", "stats"):
            self.draw_menu_page()
        elif self.page == "settings":
            self.settings_screen.draw()
        elif self.page == "achievements":
            self.achievements_view().draw()
        elif self.page == "bestiary":
            self.bestiary_screen.draw()

    def draw_menu_page(self):
        """(11.11) ESC / the Menu button: the options as word pictures (Stats: only Back)."""
        w, h = self.screen.get_size()
        title = self.menu_titles[self.page]
        title_y = 0.2 if self.page == "menu" else 0.09                  # (13.11) Stats: room for its cards
        self.screen.blit(title, title.get_rect(center=(w // 2, int(h * title_y))))
        if self.page == "stats" and self.stats_screen:
            self.stats_screen.draw()
        if self.page == "menu":
            for i, button in enumerate(self.menu_buttons):
                button.draw(self.screen, (w // 2, int(h * 0.33 + i * h * MENU_BUTTON_H * 1.1 + h * MENU_BUTTON_H / 2)))
                self.buttons.append(button.rect)
        else:
            self.back_button.draw(self.screen, (w - w // 10, h - h // 14))
            self.buttons.append(self.back_button.rect)

    def draw_quest_list(self, below, color):
        # active quests, small, without a background, right under the Menu button (right-aligned)
        if not self.quests or not self.quests.active:
            return
        title_font, text_font = self.font_quest
        right = below.right
        y = below.bottom + self.screen.get_height() // 60
        accent = (150, 110, 0) if color == (0, 0, 0) else (255, 230, 60)
        max_width = self.screen.get_width() // 7
        for name, step in self.quests.entries():
            img = title_font.render(name, True, accent)
            self.screen.blit(img, (right - img.get_width(), y))
            y += img.get_height() + 2
            # every sentence starts on a new row, long sentences are wrapped
            sentences = [p.strip() + ("." if not p.strip().endswith((".", "!", "?")) else "") for p in step.split(". ") if p.strip()]
            for line in (row for sentence in sentences for row in self._wrap(sentence, text_font, max_width)):
                img = text_font.render(line, True, color)
                self.screen.blit(img, (right - img.get_width(), y))
                y += img.get_height()
            y += self.screen.get_height() // 90

    def _wrap(self, text, font, width):
        lines, current = [], ""
        for word in text.split(" "):
            test = word if not current else current + " " + word
            if font.size(test)[0] <= width or not current:
                current = test
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines

    def show_quest_note(self, text, frames=240):
        self.quest_note = text
        self.quest_timer = frames

    def show_saved(self, text="Saving...", frames=100):
        self.saved_text = text
        self.saved_timer = frames

    def toggle_menu(self):
        """(11.11) ESC on the map: the map -> the menu -> the map; from Stats back to the menu (Settings: its own)."""
        self.page = {"map": "menu", "menu": "map", "stats": "menu"}.get(self.page, self.page)   # (achievements: its own Esc)
        self.selected_btn = -1

    def show_message(self, text, frames=180):
        self.message = text
        self.message_timer = frames

    def achievements_view(self):
        if self.achievements_screen is None:
            self.achievements_screen = AchievementsScreen(self.screen, self.sfx, self.achievements_progress)
        return self.achievements_screen

    def map_button_rects(self):
        """(22.12) Where the map's buttons are, in the order handle_click counts them."""
        w, h = self.screen.get_size()
        height, gap = h // MAP_BUTTON_ROWS, w // 80
        inventory = pygame.Rect(0, 0, w // 7, height)
        inventory.bottomright = (w - w // 6 + w // 7, h - h // 16 + h // 20)
        shop = pygame.Rect(0, inventory.y, w // 10, height)
        shop.right = inventory.left - gap
        bestiary = pygame.Rect(0, inventory.y, w // 9, height)               # (13.11) left of the Shop button
        bestiary.right = shop.left - gap
        menu = pygame.Rect(0, h // 25, w // 12, height)
        menu.right = w - w // 10 + w // 14
        return [("Inventory", inventory), ("Menu", menu), ("Shop", shop), ("Bestiary", bestiary)]

    def draw_map_buttons(self):
        """-> the Menu button's rect (the quest list hangs under it)"""
        rects = self.map_button_rects()
        for label, rect in rects:
            self.buttons.append(rect)
            self.draw_map_button(label, rect)
        return dict(rects)["Menu"]

    def draw_map_button(self, label, rect):
        """(22.12, Filip) A framed button like the win screen's panel: white, in bright biomes black; it rises a
        little under the mouse. Without its picture: the plain box."""
        look, fill, ink = BLACK_BUTTON if self.player.biome in BRIGHT_BIOMES else WHITE_BUTTON
        lifted = rect.move(0, -MAP_BUTTON_LIFT) if rect.collidepoint(pygame.mouse.get_pos()) else rect
        picture = SPRITES.nine_slice(look, rect.size, MAP_BUTTON_SCALE, MAP_BUTTON_CORNER, MAP_BUTTON_TILE)
        if picture is None:
            pygame.draw.rect(self.screen, fill, lifted, 0, 5)
        else:
            self.screen.blit(picture, picture.get_rect(center=lifted.center))
        text = self.font_heavy["mid"].render(label, True, ink)
        self.screen.blit(text, text.get_rect(center=(lifted.centerx, lifted.centery + MAP_BUTTON_TEXT_DOWN)))

    def open_bestiary(self):
        """(13.11) Made fresh each time - the save (and what it knows) may have changed."""
        self.bestiary_screen = self.make_bestiary()
        self.bestiary_screen.open()
        self.page = "bestiary"

    def handle_click(self,pos,events):
        if self.page == "settings":
            if self.settings_screen.handle(events, pos) == "back":
                self.page = "menu"
            return None
        if self.page == "achievements":                  # (13.11)
            if self.achievements_view().handle(events, pos) == "back":
                self.page = "menu"
            return None
        if self.page == "bestiary":                      # (13.11)
            if self.bestiary_screen.handle(events, pos) == "back":
                self.page = "map"                         # opened from the map's button
            return None
        for event in events:
            for i, btn in enumerate(self.buttons):
                if btn.collidepoint(pos):
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        self.sfx.play("use")
                        if self.page == "map":
                            if i == 0:
                                return "inventory"
                            elif i == 1:
                                self.page = "menu"
                            elif i == 2:
                                return "shop"
                            elif i == 3:
                                self.open_bestiary()
                        elif self.page == "menu":
                            if i == 0:
                                self.page = "map"
                            elif i == 1:
                                return "save"
                            elif i == 2:
                                self.page = "settings"
                                self.settings_screen.open(in_game=True)
                            elif i == 3:
                                self.page = "stats"
                                self.stats_screen = self.make_stats() if self.make_stats else None
                            elif i == 4:
                                self.page = "achievements"
                            elif i == 5:
                                return "menu"
                            elif i == 6:
                                return "quit"
                        elif self.page == "stats":
                            if i == 0:
                                self.page = "menu"
                    self.selected_btn = i
            if self.selected_btn in range(len(self.buttons)) and not self.buttons[self.selected_btn].collidepoint(pos):
                self.selected_btn = -1
                            
                        



