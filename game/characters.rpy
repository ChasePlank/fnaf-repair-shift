## =============================================================================
## Characters, images, transforms and shared state
## To add a fan-made animatronic:
##   1. Add art: images/chars/<key>_broken.png, _arms.png, _legs.png, _fixed.png
##   2. Add an entry to ANIM below and a Character() for their dialogue
##   3. Write  label repair_<key>:  (copy routes_bonnie.rpy as a template)
##   4. Add <key> to REPAIR_ORDER so it appears in the night menu
## =============================================================================

## ---------------------------------------------------------------- speakers
define narrator = Character(None, what_italic=False)
define g = Character("[guard_name]", color="#9fc4ff")
define phone = Character("Phone Guy", color="#d9c27a", what_prefix="{i}", what_suffix="{/i}")
define fr = Character("Freddy", color="#c8874a")
define bo = Character("Bonnie", color="#8f86ff")
define ch = Character("Chica", color="#ffd23f")
define fo = Character("Foxy", color="#ff5a3c")
define gf = Character("Golden Freddy", color="#e2b84a", what_prefix="{b}", what_suffix="{/b}")
define unk = Character("???", color="#b0b0b0")
## Chapter 2
define tf = Character("Toy Freddy", color="#d89a5a")
define tb = Character("Toy Bonnie", color="#6fb6ff")
define tc = Character("Toy Chica", color="#ffe14d")
define mg = Character("Mangle", color="#ff8fc8", what_prefix="{i}", what_suffix="{/i}")
define wf = Character("Withered Freddy", color="#a8794a")
define wb = Character("Withered Bonnie", color="#8078c8")
define wc = Character("Withered Chica", color="#d8b840")
define wx = Character("Withered Foxy", color="#d8503a")
define pp = Character("The Puppet", color="#e8e8e8", what_prefix="{b}", what_suffix="{/b}")
## Chapter 3 — Fazbear's Fright. The phantoms are hallucinations; Springtrap is real.
define pdude = Character("Phone Dude", color="#d9c27a", what_prefix="{i}", what_suffix="{/i}")
define pf = Character("Phantom Freddy", color="#9aa58a", what_prefix="{i}", what_suffix="{/i}")
define pc = Character("Phantom Chica", color="#b8b47a", what_prefix="{i}", what_suffix="{/i}")
define px = Character("Phantom Foxy", color="#a8806a", what_prefix="{i}", what_suffix="{/i}")
define spt = Character("Springtrap", color="#9fae55", what_prefix="{b}", what_suffix="{/b}")
## Chapter 5 — Sister Location. HandUnit is out of the loop. Only Ennard knows the past.
define hu = Character("HandUnit", color="#7cc8ff", what_prefix="{i}", what_suffix="{/i}")
define cb = Character("Circus Baby", color="#ff5a6a")
define ff = Character("Funtime Freddy", color="#ff7ac8")
define bnb = Character("Bon-Bon", color="#6fa8ff")
define fx = Character("Funtime Foxy", color="#ff9ac0")
define bl = Character("Ballora", color="#9aa8ff", what_prefix="{i}", what_suffix="{/i}")
define en = Character("Ennard", color="#c8c8d0", what_prefix="{b}", what_suffix="{/b}")
## Chapter 6 — the new pizzeria. Management is an unnamed corporate voice.
define mgmt = Character("Management", color="#9aa0a6", what_prefix="{i}", what_suffix="{/i}")
define mf = Character("Molten Freddy", color="#ff9a3c")
define sb = Character("Scrap Baby", color="#ff7a4a")
define lf = Character("Lefty", color="#9a9aa8")
define sct = Character("Scraptrap", color="#c8843a", what_prefix="{b}", what_suffix="{/b}")
## Chapter 7 - the ruined Pizzaplex. In the ruin Scraptrap is burned: "Burntrap".
define gfr = Character("Glamrock Freddy", color="#e07a1a")
define gch = Character("Glamrock Chica", color="#e8cc1a")
define mon = Character("Monty", color="#3fa84a")
define rox = Character("Roxy", color="#b45cff")
define gbo = Character("Glamrock Bonnie", color="#3f8cff")
define mn = Character("Moon", color="#6a70e0", what_prefix="{b}", what_suffix="{/b}")
define sn = Character("Sun", color="#ffd36a", what_prefix="{b}", what_suffix="{/b}")
define ecl = Character("Eclipse", color="#ffb46a", what_prefix="{b}", what_suffix="{/b}")
define btr = Character("Burntrap", color="#d8641a", what_prefix="{b}", what_suffix="{/b}")

## ---------------------------------------------------------------- data
init python:
    ANIM = {
        "freddy":   {"name": "Freddy",   "where": "Show Stage",  "bg": "stage"},
        "bonnie":   {"name": "Bonnie",   "where": "Show Stage",  "bg": "stage"},
        "chica":    {"name": "Chica",    "where": "Kitchen",     "bg": "kitchen"},
        "foxy":     {"name": "Foxy",     "where": "Pirate Cove", "bg": "cove"},
        "goldenfreddy": {"name": "Golden Freddy", "where": "Security Office", "bg": "office"},
        # Chapter 2
        "toyfreddy":      {"name": "Toy Freddy",      "where": "Show Stage",        "bg": "stage"},
        "toybonnie":      {"name": "Toy Bonnie",      "where": "Show Stage",        "bg": "stage"},
        "toychica":       {"name": "Toy Chica",       "where": "Party Room 3",      "bg": "partyroom"},
        "mangle":         {"name": "Mangle",          "where": "Kid's Cove",        "bg": "kidscove"},
        "witheredfreddy": {"name": "Withered Freddy", "where": "Parts & Service",   "bg": "parts"},
        "witheredbonnie": {"name": "Withered Bonnie", "where": "Parts & Service",   "bg": "parts"},
        "witheredchica":  {"name": "Withered Chica",  "where": "Parts & Service",   "bg": "parts"},
        "witheredfoxy":   {"name": "Withered Foxy",   "where": "Parts & Service",   "bg": "parts"},
        "puppet":         {"name": "The Puppet",      "where": "Prize Corner",      "bg": "prize",
                           "death": "You let the music stop."},
        "musicbox":       {"name": "Music Box",       "where": "Prize Corner",      "bg": "prize"},
        # Chapter 3
        "phantomfreddy":  {"name": "Phantom Freddy",  "where": "The Office window",  "bg": "fright_office"},
        "phantomchica":   {"name": "Phantom Chica",   "where": "The arcade screens", "bg": "fright_office"},
        "phantomfoxy":    {"name": "Phantom Foxy",    "where": "The office doorway", "bg": "fright_office"},
        "springtrap":     {"name": "Springtrap",      "where": "Everywhere",         "bg": "fright_hall"},
        # Chapter 4 (real time, no dialogue)
        "nightmarebonnie": {"name": "Nightmare Bonnie", "where": "Left door",  "bg": "bedroom", "death": "You shone the light on him. Or you didn't hold the door."},
        "nightmarechica":  {"name": "Nightmare Chica",  "where": "Right door", "bg": "bedroom", "death": "If you hear breathing, hold the door. Don't look."},
        "nightmarefoxy":   {"name": "Nightmare Foxy",   "where": "Closet",     "bg": "bedroom", "death": "Keep the closet shut. Never shine the light on him."},
        "nightmarefreddy": {"name": "Nightmare Freddy", "where": "Bed",        "bg": "bedroom", "death": "Don't let the Freddles pile up on the bed."},
        "fredbear":        {"name": "Fredbear",         "where": "Anywhere",   "bg": "bedroom", "death": "When he giggles, find him. Fast."},
        # Chapter 5 (Sister Location): arms, legs, FACE, full repair
        "circusbaby":    {"name": "Circus Baby",    "where": "Circus Gallery",     "bg": "sl_circus",     "death": "Her claw closed before you could pull your hand away."},
        "funtimefreddy": {"name": "Funtime Freddy", "where": "Parts and Service",  "bg": "sl_parts",      "death": "Bon-Bon couldn't calm him down."},
        "funtimefoxy":   {"name": "Funtime Foxy",   "where": "Funtime Auditorium", "bg": "sl_auditorium", "death": "He saw you. Move in the dark. Freeze in the light."},
        "ballora":       {"name": "Ballora",        "where": "Ballora Gallery",    "bg": "sl_gallery",    "death": "She heard you. Only move when the music is loud."},
        "ennard":        {"name": "Ennard",         "where": "Everywhere",         "bg": "sl_control",    "death": "He caught you. Lead him to the Scooping Room."},
        # Chapter 6 (the new pizzeria): days = repair, nights = real time
        "scraptrap":    {"name": "Scraptrap",     "where": "Front Hall",  "bg": "pz_front",    "tip": "He's always coming. Watch the motion detector, and hold the light on him at the front."},
        "scrapbaby":    {"name": "Scrap Baby",    "where": "Vents",       "bg": "pz_vent",     "tip": "Scraping in a vent means she's close. When she reaches the grate, play the audio lure.", "death": "Her claw closed before you could pull your hand away."},
        "moltenfreddy": {"name": "Molten Freddy", "where": "Vents",       "bg": "pz_vent",     "tip": "Hold the shutter at his vent. Never use the audio lure while he's near.", "death": "Something hot and wet closed around your arm."},
        "lefty":        {"name": "Lefty",         "where": "Front Hall",  "bg": "pz_front",    "tip": "The light does nothing to him. Hold shock until he backs off.", "death": "He was bigger than the doorway."},
    }
    ## The four selectable on Nights 1-4. Golden Freddy is always Night 5.
    REPAIR_ORDER = ["freddy", "bonnie", "chica", "foxy"]

## ---------------------------------------------------------------- state
default guard_name = "Mike"
default night = 0
default repaired = []          # keys of fully repaired animatronics
default trust = {k: 0 for k in ("freddy", "bonnie", "chica", "foxy", "goldenfreddy",
                                 "toyfreddy", "toybonnie", "toychica", "mangle",
                                 "witheredfreddy", "witheredbonnie", "witheredchica", "witheredfoxy", "puppet")}
default current_anim = None
default total_checks = 0
default perfect_checks = 0
default deaths_seen = set()
## Chapter 3
default calm = 0               # rises when you free phantoms quickly and kindly
default freed = []             # phantoms set free
default weakness_clues = []
default st_hits = 0            # Springtrap fight: knee hits landed
default st_fails = 0           # Springtrap fight: misses (3 = he has you)
default fight_round = 0
default _death_stage = "broken"
## Chapter 5
default meter = 0              # ANGER / SEEN / NOISE / CLOSE. 3 = death
default ch5_mistakes = 0       # wrong or late timed choices (decides the ending)
default ch5_hints = 0          # times you asked Circus Baby
default ch5_stage = "broken"
default ch5_key = None
default ch5_i = 0
## Chapter 6
default coins = 60
default c6_day = 0
default c6_lv = {"stage": 0, "ball": 0, "deco": 0, "arcade": 0, "gang": 0}
default c6_worked = False
default c6_arc_today = 0
default c6_tab = "income"
default c6 = {"moltenfreddy": None, "scrapbaby": None, "lefty": None}   # None / failed / passed / fixed
default persistent.ch6_fixed = 0
default persistent.ch6_salv_seen = False
default persistent.ch6_howto_seen = False
## Chapter 7. Repair stage per animatronic: 0 ruined, 1 shattered, 2 restored.
default persistent.c7_howto_seen = False
default c7_rep = {"freddy": 0, "chica": 0, "monty": 0, "roxy": 0, "bonnie": 0}
default c7_bag = {"orange": 0, "yellow": 0, "green": 0, "purple": 0, "blue": 0}
default c7_got = set()
default c7_read = set()
default c7_seen = set()
default c7_signs = set()
default c7_gens = set()
default c7_partmap = {}
default c7_unlocked = ["atrium"]
default c7_curtain = False
default c7_bonnie_found = False
default c7_eclipse = False
default c7_moon_lvl = 0
default c7_moon_down = False
default c7_moon_warned = False
default c7_fin_broken = False
default c7_fin_fuse = False
default c7_fin_phase = 0
default c7_fin_secret = False
default c7_fin_moon_t = 0.0
default c7_fin_moon_total = 0.0
default c7_fin_i = 0
default c7_fin_fails = 0
default c7_pos = None
default c7_pos_room = None
default c7_room = "atrium"
default c7_who = "freddy"
default c7_repair_key = "freddy"
default c7_in_repair = False
default c7_lore_id = "quake"

default persistent.assist_mode = False
default persistent.guard_name = None
default persistent.ch4_deaths = 0
default persistent.endings = set()
## Highest chapter the player has unlocked (1 = FNAF 1, 2 = FNAF 2, 3 = FNAF 3)
default persistent.chapter_unlocked = 1
default chapter = 1
## Chapters whose GOOD ending the player has earned. A good ending makes the
## NEXT chapter's skill checks easier (see chapter_ease in skillcheck.rpy).
default persistent.good_endings = set()
default chapter_ease = False

## Rollback would let players undo a failed skill check for free.
## Saves are the retry system, so rollback is turned off.
define config.rollback_enabled = False
define config.has_autosave = True
define config.autosave_on_choice = False

## ---------------------------------------------------------------- images
image bg exterior = "images/bg/exterior.png"
image bg office   = "images/bg/office.png"
image bg dining   = "images/bg/dining.png"
image bg stage    = "images/bg/stage.png"
image bg cove     = "images/bg/cove.png"
image bg kitchen  = "images/bg/kitchen.png"
image bg parts    = "images/bg/parts.png"
image bg menu     = "images/bg/menu.png"
image bg kidscove = "images/bg/kidscove.png"
image bg office2 = "images/bg/office2.png"
image bg prize = "images/bg/prize.png"
image bg partyroom = "images/bg/partyroom.png"
image bg fright_office = "images/bg/fright_office.png"
image bg fright_hall = "images/bg/fright_hall.png"
image bg fright_arcade = "images/bg/fright_arcade.png"
image bg fright_storage = "images/bg/fright_storage.png"
image bg fright_vent = "images/bg/fright_vent.png"
image bg fright_attraction = "images/bg/fright_attraction.png"
image bg bedroom = "images/bg/bedroom.png"
image bg elevator = "images/bg/elevator.png"
image bg sl_control = "images/bg/sl_control.png"
image bg sl_vent = "images/bg/sl_vent.png"
image bg sl_circus = "images/bg/sl_circus.png"
image bg sl_parts = "images/bg/sl_parts.png"
image bg sl_auditorium = "images/bg/sl_auditorium.png"
image bg sl_gallery = "images/bg/sl_gallery.png"
image bg sl_breaker = "images/bg/sl_breaker.png"
image bg sl_scoop = "images/bg/sl_scoop.png"
image bg pz_day = "images/bg/pz_day.png"
image bg pz_workshop = "images/bg/pz_workshop.png"
image bg pz_office = "images/bg/pz_office.png"
image bg pz_front = "images/bg/pz_front.png"
image bg pz_vent = "images/bg/pz_vent.png"
image bg pz_vent_closed = "images/bg/pz_vent_closed.png"
image bg pz_salvage = "images/bg/pz_salvage.png"
image black = Solid("#000")
image redflash = Solid("#b0001a")

init python:
    for _k in ("freddy", "bonnie", "chica", "foxy", "goldenfreddy",
               "toyfreddy", "toybonnie", "toychica", "mangle",
               "witheredfreddy", "witheredbonnie", "witheredchica", "witheredfoxy", "puppet", "musicbox"):
        for _s in ("broken", "arms", "legs", "fixed"):
            renpy.image((_k, _s), "images/chars/%s_%s.png" % (_k, _s))
    ## Chapter 3: phantoms have a "broken" (haunting) and "fixed" (freed) look.
    ## Springtrap only has "broken" (and "hurt" for when he's hit).
    for _k in ("phantomfreddy", "phantomchica", "phantomfoxy"):
        for _s in ("broken", "fixed"):
            renpy.image((_k, _s), "images/chars/%s_%s.png" % (_k, _s))
    for _s in ("broken", "hurt"):
        renpy.image(("springtrap", _s), "images/chars/springtrap_%s.png" % _s)
    ## Chapter 4 nightmares (one look each)
    for _k in ("nightmarebonnie", "nightmarechica", "nightmarefoxy", "nightmarefreddy", "fredbear"):
        renpy.image((_k, "broken"), "images/chars/%s_broken.png" % _k)
    ## Chapter 5: scooped shells get a fifth stage, "face"
    for _k in ("circusbaby", "funtimefreddy", "funtimefoxy", "ballora"):
        for _s in ("broken", "arms", "legs", "face", "fixed"):
            renpy.image((_k, _s), "images/chars/%s_%s.png" % (_k, _s))
    renpy.image(("ennard", "broken"), "images/chars/ennard_broken.png")
    ## Chapter 6: salvaged animatronics are repaired like Chapter 5 (with a face stage).
    for _k in ("moltenfreddy", "scrapbaby", "lefty"):
        for _s in ("broken", "arms", "legs", "face", "fixed"):
            renpy.image((_k, _s), "images/chars/%s_%s.png" % (_k, _s))
    renpy.image(("scraptrap", "broken"), "images/chars/scraptrap_broken.png")

## ---------------------------------------------------------------- transforms
transform sprite_pos(x=0.5):
    xalign x yalign 1.0 zoom 0.8

transform twitch:
    xalign 0.5 yalign 1.0 zoom 0.8
    block:
        pause 1.6
        linear 0.04 xoffset 8 rotate 1.5
        linear 0.04 xoffset -8 rotate -1.5
        linear 0.04 xoffset 0 rotate 0
        pause 2.3
        linear 0.05 yoffset 6
        linear 0.05 yoffset 0
        repeat

transform jumpscare_in:
    xanchor 0.5 xpos 0.5 yanchor 0.24 ypos 0.42 zoom 0.5 alpha 1.0
    easein 0.12 zoom 1.9
    block:
        linear 0.03 xoffset 30 yoffset -20
        linear 0.03 xoffset -30 yoffset 20
        linear 0.03 xoffset 20 yoffset 30
        linear 0.03 xoffset -20 yoffset -30
        repeat

transform flicker:
    alpha 0.0
    linear 0.05 alpha 0.6
    linear 0.05 alpha 0.0
    linear 0.04 alpha 0.4
    linear 0.15 alpha 0.0

transform repaired_glow:
    xalign 0.5 yalign 1.0 zoom 0.8 alpha 0.0
    easein 1.0 alpha 1.0

## Phantoms flicker in and out. They aren't really there.
transform phantom_flicker(x=0.5):
    xalign x yalign 1.0 zoom 0.8 alpha 0.0
    linear 0.08 alpha 0.85
    linear 0.06 alpha 0.2
    linear 0.1 alpha 0.8
    block:
        linear 1.4 alpha 0.6
        linear 0.05 alpha 0.15
        linear 0.05 alpha 0.75
        linear 1.2 alpha 0.85
        repeat

transform ascend:
    xalign 0.5 yalign 1.0 zoom 0.8 alpha 1.0
    parallel:
        easeout 3.0 yoffset -260
    parallel:
        pause 0.8
        easeout 2.2 alpha 0.0

transform hit_shake:
    xalign 0.5 yalign 1.0 zoom 0.8
    linear 0.04 xoffset 30
    linear 0.04 xoffset -30
    linear 0.04 xoffset 18
    linear 0.04 xoffset 0

define flash = Fade(0.08, 0.0, 0.25, color="#fff")
define slowfade = Fade(1.0, 0.6, 1.0)
