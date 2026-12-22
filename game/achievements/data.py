# ACHIEVEMENTS (13.11) - the list (ACHIEVEMENTS.md in the game folder: how to get each one, in Polish).
# Unlocked ones are GLOBAL (game/text/achievements.json - every save sees them); the progress towards one (kills,
# spins...) is counted on each save separately (Game's counters, "ach"). tracker.py decides when each is reached.
#   id:     the icon is assets/img/menu/achievements/<id>.png (tools/make_achievement_icons.py)
#   group:  story / world / minigames / combat / nohit / modes / weird (the icon's colour, the screen's order)
#   hidden: shown as "???" until reached (the weird ones)
#   goal:   (counter, number) - the screen shows the progress on this save (e.g. 312 / 1000)

from game.inventory.sigils import ALL_SIGILS

ACHIEVEMENTS = [
    # --- the story ---------------------------------------------------------------------------------------------
    {"id": "new_in_town", "name": "New in Town", "group": "story", "text": "Talk to Milo for the first time."},
    {"id": "royal_flush", "name": "Royal Flush", "group": "story", "text": "Defeat the Slime King."},
    {"id": "shattered_expectations", "name": "Shattered Expectations", "group": "story", "text": "Defeat the Prism."},
    {"id": "mother_knows_less", "name": "Mother Knows Less", "group": "story", "text": "Defeat the Shroom Mother."},
    {"id": "chill_out", "name": "Chill Out", "group": "story", "text": "Defeat the Frost Golem."},
    {"id": "quality_control", "name": "Quality Control", "group": "story", "text": "Defeat the Assembly Line."},
    {"id": "lights_out", "name": "Lights Out", "group": "story", "text": "Defeat the Night Bloom."},
    {"id": "showtime", "name": "Showtime", "group": "story", "text": "Finish the Mascot's song."},
    {"id": "every_beat", "name": "Every Beat", "group": "story", "text": "Defeat Milo."},
    {"id": "remembered", "name": "Remembered", "group": "story", "text": "Defeat the Void."},
    {"id": "round_and_round", "name": "Round and Round", "group": "story", "text": "Reach the Main ending."},
    {"id": "almost_the_truth", "name": "Almost the Truth", "group": "story", "text": "Reach the Extra ending."},
    {"id": "a_world_that_lives", "name": "A World That Lives", "group": "story", "text": "Reach the Secret ending."},
    # --- the world and its people ----------------------------------------------------------------------------
    {"id": "off_the_hook", "name": "Off the Hook", "group": "world", "text": "Bring the Angler his Hook."},
    {"id": "can_you_hear_me_now", "name": "Can You Hear Me Now?", "group": "world", "text": "Fix Hal's antennas."},
    {"id": "things_that_dont_fit", "name": "Things That Don't Fit", "group": "world", "text": "Finish Wren's investigation."},
    {"id": "overtime", "name": "Overtime", "group": "world", "text": "Finish the Foreman's job."},
    {"id": "feeling_a_bit_pale", "name": "Feeling a Bit Pale", "group": "world", "text": "Step into the Pale World."},
    {"id": "peacekeeper", "name": "Peacekeeper", "group": "world", "text": "Find the Peace Gun."},
    {"id": "behind_the_wall", "name": "Behind the Wall", "group": "world", "text": "Find the hidden hall in the Factory."},
    {"id": "keeper_of_memories", "name": "Keeper of Memories", "group": "world", "text": "Carry all 3 lore items at once."},
    {"id": "sticker_album", "name": "Sticker Album", "group": "world", "text": "Collect every sigil.",
     "goal": ("sigils", len(ALL_SIGILS))},
    {"id": "cartographer", "name": "Cartographer", "group": "world", "text": "Explore 100% of the Underground Garden."},
    {"id": "mind_the_gap", "name": "Mind the Gap", "group": "world", "text": "Explore 100% of the Void."},
    {"id": "tourist", "name": "Tourist", "group": "world", "text": "Explore 100% of the Surface."},
    {"id": "been_there_done_that", "name": "Been There, Done That", "group": "world",
     "text": "Explore 100% of every place (the Surface, the Cellar, the Core and the Void)."},
    # --- minigames ------------------------------------------------------------------------------------------
    {"id": "memory_like_an_elephant", "name": "Memory Like an Elephant", "group": "minigames",
     "text": "Win Dot's memory with at least 14 seconds left."},
    {"id": "number_cruncher", "name": "Number Cruncher", "group": "minigames", "text": "Win Bramble's thinking sudoku."},
    {"id": "the_big_one", "name": "The Big One", "group": "minigames", "text": "Catch the pearl."},
    {"id": "gamble_addict", "name": "Gamble Addict", "group": "minigames", "text": "Spin Lucky's wheel 50 times.",
     "goal": ("wheel_plays", 50)},
    {"id": "sudoku_addict", "name": "Sudoku Addict", "group": "minigames", "text": "Win 10 sudoku.",
     "goal": ("sudoku_wins", 10)},
    {"id": "encore", "name": "Encore!", "group": "minigames", "text": "Get an A from the Mascot."},
    # --- fights ----------------------------------------------------------------------------------------------
    {"id": "untouchable", "name": "Untouchable", "group": "combat", "text": "Win a normal fight without being hit."},
    {"id": "close_shave", "name": "Close Shave", "group": "combat", "text": "Win a fight with 5% HP or less."},
    # (26.11) instead of Window Shopper, Small Talk Champion and Skill Issue
    {"id": "domino_effect", "name": "Domino Effect", "group": "combat",
     "text": "Kill 5 enemies with one explosion (enemies made during the fight don't count)."},
    {"id": "bodyguard", "name": "Bodyguard", "group": "combat",
     "text": "Defeat a boss in a fight of 30+ seconds with the Mascot Plush still standing."},
    {"id": "fortress", "name": "Fortress", "group": "combat",
     "text": "Win a fight in a room with a small room in the middle without ever leaving it."},
    {"id": "pest_control", "name": "Pest Control", "group": "combat", "text": "Defeat 1,000 enemies.",
     "goal": ("kills", 1000)},
    {"id": "is_this_your_job_now", "name": "Is This Your Job Now?", "group": "combat", "text": "Defeat 7,500 enemies.",
     "goal": ("kills", 7500)},
    {"id": "dragon_hoard", "name": "Dragon Hoard", "group": "combat", "text": "Have 50,000$ at once."},
    {"id": "shopaholic", "name": "Shopaholic", "group": "combat", "text": "Buy 50 things in the shop.",
     "goal": ("purchases", 50)},
    {"id": "pacifist", "name": "Pacifist (Mostly)", "group": "combat", "text": "Win a fight without firing a shot."},
    {"id": "know_thy_enemy", "name": "Know Thy Enemy", "group": "combat",
     "text": "Fill the whole Bestiary (everything about every enemy and boss)."},
    {"id": "side_effects", "name": "Side Effects May Vary", "group": "combat",
     "text": "Have 6 effects on you at once."},
    {"id": "old_faithful", "name": "Old Faithful", "group": "combat", "text": "Defeat the Prism with the Simple Blaster or the Simple Pistol."},
    # --- no hit, hard mode -----------------------------------------------------------------------------------
    {"id": "slippery", "name": "Slippery", "group": "nohit", "text": "Defeat the Slime King on Hard without being hit."},
    {"id": "light_footed", "name": "Light Footed", "group": "nohit", "text": "Defeat the Prism on Hard without being hit."},
    {"id": "allergy_free", "name": "Allergy Free", "group": "nohit", "text": "Defeat the Shroom Mother on Hard without being hit."},
    {"id": "ice_skater", "name": "Ice Skater", "group": "nohit", "text": "Defeat the Frost Golem on Hard without being hit."},
    {"id": "zero_defects", "name": "Zero Defects", "group": "nohit", "text": "Defeat the Assembly Line on Hard without being hit."},
    {"id": "sixth_sense", "name": "Sixth Sense", "group": "nohit", "text": "Defeat the Night Bloom on Hard without being hit."},
    {"id": "heartless", "name": "Heartless", "group": "nohit", "text": "Defeat Milo on Hard without being hit."},
    {"id": "nothing_left_to_lose", "name": "Nothing Left to Lose", "group": "nohit", "text": "Defeat the Void on Hard without losing a life."},
    {"id": "untouched_by_the_void", "name": "Untouched by the Void", "group": "nohit", "text": "Defeat the Void on Hard without being hit."},
    # --- difficulty ------------------------------------------------------------------------------------------
    {"id": "i_have_a_life_too", "name": "I Have a Life Too", "group": "world", "text": "Reach an ending on I Have a Job."},
    {"id": "unemployed", "name": "Unemployed", "group": "combat", "text": "Reach an ending on Hard Mode."},
    # --- weird (hidden) --------------------------------------------------------------------------------------
    {"id": "fell_for_it", "name": "Fell for It", "group": "weird", "hidden": True, "text": "Fall into the abyss 10 times.",
     "goal": ("falls", 10)},
    {"id": "speedrunner", "name": "Speedrunner", "group": "weird", "hidden": True,
     "text": "Defeat Milo in less than 90 minutes of play."},
    {"id": "the_house_always_wins", "name": "The House Always Wins", "group": "weird", "hidden": True,
     "text": "Lose 10 spins of the wheel in a row."},
    {"id": "tactical_retreat", "name": "Tactical Retreat", "group": "weird", "hidden": True,
     "text": "Run away from a fight with less than 5% HP."},          # (26.11) was: run away from 100 fights
    {"id": "bullet_sponge", "name": "Bullet Sponge", "group": "weird", "hidden": True,
     "text": "Win a fight after being hit 50 times in it."},
    {"id": "zero_balance", "name": "Zero Balance", "group": "weird", "hidden": True,
     "text": "Spend your money down to exactly 0$."},
    {"id": "just_one_more_reroll", "name": "Just One More Reroll", "group": "weird", "hidden": True,
     "text": "Pay for 5 rerolls of one shop."},
    {"id": "pearl_diver", "name": "Pearl Diver", "group": "weird", "hidden": True,
     "text": "Catch the pearl 5 times in a row."},           # (26.11) replaces Small Fry
    {"id": "deja_vu", "name": "Deja Vu", "group": "weird", "hidden": True, "text": "Get rewound by Milo 10 times in one fight."},
    {"id": "fashionably_late", "name": "Fashionably Late", "group": "weird", "hidden": True,
     "text": "Defeat the Slime King after 3 hours of play."},
]
BY_ID = {a["id"]: a for a in ACHIEVEMENTS}
GROUP_ORDER = ["story", "world", "minigames", "combat", "nohit", "weird"]
