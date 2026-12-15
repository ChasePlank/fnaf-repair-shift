## =============================================================================
## CHAPTER 6 — Freddy Fazbear's Pizzeria (FNAF 6)
## No fixed number of days. Fix all three salvages and buy every upgrade, then the finale.
## (old note: there were two more days than animatronics to fix,
## so you can build up money. Coins buy parts.
##
## DAY    One action: Work (earn coins) or Repair a failed salvage (4 skill checks,
##        failing means death, load a save). Retrying a salvage costs coins and
##        doesn't use up the day.
## NIGHT  Real time, 5 minutes (see pizzeria.rpy). Scraptrap is always there and
##        can never be fixed. Retry Night is offered if you die.
## SALVAGE After Nights 1, 2 and 3 something is dragged in at 6 AM. Pass the
##        salvage and it's gone for good. Fail and it attacks every night.
##        You can't abandon a salvage. Failing one is never death.
## This chapter is not the last one. The ending is still to be decided.
## =============================================================================

init python:
    SALV_ORDER = ["moltenfreddy", "scrapbaby", "lefty"]
    C6 = {
        "moltenfreddy": dict(cost=90,  diff=1.0,  speed=0.00),
        "scrapbaby":    dict(cost=110, diff=1.15, speed=0.05),
        "lefty":        dict(cost=130, diff=1.3,  speed=0.10),
    }
    C6_RETRY = 80
    C6_PREMIUM_MULT = 1.5
    C6_PREMIUM_ZONE = 12

    def helper_strength():
        ## Planned for the final battle: helpers come from Golden Freddy (Chapter 1),
        ## the Puppet (Chapter 2) and Circus Baby (Chapter 5). They are stronger
        ## when the player earned that chapter's good ending (1, 2 and 5).
        ## Nobody from Chapters 3 and 4 helps.
        ge = persistent.good_endings or set()
        return {"goldenfreddy": 2 if 1 in ge else 1,
                "puppet": 2 if 2 in ge else 1,
                "circusbaby": 2 if 5 in ge else 1}

    ## ---------------- the shop: each category is a ladder of purchases
    ## (name, cost, TOTAL passive income per night at this level, description)
    C6_STAGE = [("Small Stage", 40, 8, "A small stage. Holds 1 animatronic."),
                ("Medium Stage", 160, 20, "A bigger stage. Holds 2 animatronics."),
                ("Large Stage", 400, 40, "The big stage. Holds 4 animatronics.")]
    C6_BALL = [("Ball Pit", 60, 10, "A small, steady earner.")]
    C6_DECO = [("Basic Decorations", 50, 8, "Basic party decorations."),
               ("Colorful Decorations", 140, 20, "Colorful and bright. The kids love it.")]
    C6_ARC = [("Arcade (1 machine)", 80, 10, "One machine. Playable between purchases.")] + \
             [("Arcade: machine %d" % n, 70 + 30 * n, 10 * n, "Adds a machine. Every machine adds to the base income.") for n in range(2, 13)]
    C6_GANG = [("Trash Gang", 120, 15, "The whole gang counts as 1 animatronic. Needs a stage."),
               ("Trash Gang: Nedd Bear", 100, 25, "Adds Nedd Bear to the gang."),
               ("Trash Gang: the Frog", 120, 35, "Adds the frog to the gang."),
               ("Lefty", 200, 65, "Holds the second spot on stage."),
               ("Molten Freddy and Scrap Baby", 260, 95, "The third spot on stage."),
               ("Rockstar Freddy", 300, 135, "The rockstar band takes the fourth spot."),
               ("Rockstar Chica", 350, 175, "Adds Chica to the band."),
               ("Rockstar Bonnie", 400, 220, "Adds Bonnie to the band."),
               ("Rockstar Foxy", 450, 270, "Adds Foxy. The band is complete.")]
    ## (key, ladder, label)
    C6_CATS = [("stage", C6_STAGE, "Stage"), ("ball", C6_BALL, "Ball Pit"), ("deco", C6_DECO, "Decorations"),
               ("arcade", C6_ARC, "Arcade"), ("gang", C6_GANG, "Animatronics")]
    C6_ARC_CAP = 100         # most coins the arcade pays per day
    C6_LEFTY_BONUS = 20      # extra income once Lefty is salvaged
    C6_DUO_BONUS = 15        # extra income per salvaged member (Molten Freddy, Scrap Baby)

    def c6_done(k):
        return store.c6[k] in ("passed", "fixed")

    def c6_inc_total(over=None):
        lv = dict(store.c6_lv)
        lv.update(over or {})
        total = 0
        for cat, ladder, _l in C6_CATS:
            if lv[cat] > 0:
                total += ladder[lv[cat] - 1][2]
        if lv["gang"] >= 4 and c6_done("lefty"):
            total += C6_LEFTY_BONUS
        if lv["gang"] >= 5:
            total += C6_DUO_BONUS * len([k for k in ("moltenfreddy", "scrapbaby") if c6_done(k)])
        return total

    def c6_cost(cat, lv):
        ladder = dict((c, l) for c, l, _x in C6_CATS)[cat]
        base = ladder[lv][1]
        if cat == "gang" and lv == 3 and c6_done("lefty"):
            base = int(base * 1.5)
        if cat == "gang" and lv == 4:
            n = len([k for k in ("moltenfreddy", "scrapbaby") if c6_done(k)])
            base = int(base * (1 + 0.25 * n))
        return base

    def c6_lock(cat, lv):
        if cat != "gang":
            return None
        need = [1, 1, 2, 2, 3, 3, 3, 3, 3][lv]
        if store.c6_lv["stage"] < need:
            return "Needs the " + ["", "Small", "Medium", "Large"][need] + " Stage" + (" (stage maxed)" if lv == 7 else "")
        return None

    def c6_extra(cat, lv):
        if cat != "gang":
            return None
        if lv == 3:
            return ("Lefty is salvaged: +%d per night, and this costs more." % C6_LEFTY_BONUS) if c6_done("lefty") else \
                   ("Buy before the salvage: if you salvage Lefty, +%d per night." % C6_LEFTY_BONUS)
        if lv == 4:
            n = len([k for k in ("moltenfreddy", "scrapbaby") if c6_done(k)])
            return "%d of 2 salvaged: +%d per night each. Costs more once they're salvaged." % (n, C6_DUO_BONUS)
        return None

    def c6_rows():
        rows = []
        for cat, ladder, label in C6_CATS:
            lv = store.c6_lv[cat]
            if lv >= len(ladder):
                rows.append(dict(cat=cat, label=label, maxed=True, lvtxt="owned %d of %d" % (lv, len(ladder)), title=ladder[-1][0]))
                continue
            t = ladder[lv]
            cost = c6_cost(cat, lv)
            rows.append(dict(cat=cat, label=label, maxed=False, title=t[0], desc=t[3], cost=cost,
                             now=c6_inc_total(), new=c6_inc_total({cat: lv + 1}), why=c6_lock(cat, lv),
                             afford=store.coins >= cost, extra=c6_extra(cat, lv),
                             lvtxt="owned %d of %d" % (lv, len(ladder))))
        return rows

    def c6_buy(cat):
        lv = store.c6_lv[cat]
        cost = c6_cost(cat, lv)
        if store.coins >= cost and not c6_lock(cat, lv):
            store.coins -= cost
            store.c6_lv[cat] = lv + 1
            renpy.notify("Bought. Income per night: %d" % c6_inc_total())
            renpy.play("audio/chime.wav", channel="sound")

    def c6_ready():
        ## the finale: every salvage dealt with and every shop item bought
        if not all(c6_done(k) for k in SALV_ORDER):
            return False
        return all(store.c6_lv[cat] >= len(ladder) for cat, ladder, _l in C6_CATS)

    def c6_active():
        return ["scraptrap"] + [k for k in SALV_ORDER if store.c6[k] == "failed"]


label chapter6_start:
    $ reset_chapter_state(6)
    $ chapter_ease = 5 in persistent.good_endings
    $ guard_name = persistent.guard_name or "Mike"
    $ coins = 60
    $ c6_day = 0
    $ c6_lv = {"stage": 0, "ball": 0, "deco": 0, "arcade": 0, "gang": 0}
    $ c6_worked = False
    $ c6_arc_today = 0
    $ c6 = {"moltenfreddy": None, "scrapbaby": None, "lefty": None}
    scene black
    with dissolve
    show text "{size=90}{b}CHAPTER 6{/b}{/size}\n{size=40}Freddy Fazbear's Pizzeria{/size}" at truecenter
    with dissolve
    pause 2.0
    hide text
    if chapter_ease:
        "{i}(You earned the good ending in Chapter 5. Skill checks and the salvage are a little easier.){/i}"
    scene bg pz_day
    with slowfade
    "Fresh paint. Empty tables. A sign that says {b}FREDDY FAZBEAR'S PIZZA{/b}."
    "A tape recorder is sitting on the counter. The button says PLAY."
    mgmt "Welcome to your new position. Congratulations."
    mgmt "The location opens soon. Your job is simple. You'll work during the day, and you'll watch the building at night."
    mgmt "You'll be paid in coins. Spend them on parts. Parts are for repairs. Repairs are for anything that turns up."
    mgmt "Things do turn up. You'll understand. Please do not speak to the salvage."
    "The tape clicks off."
    "I check the building. Every door, every vent, every hall."
    "One of the halls has fresh scrapes on the floor. They go from the front door to my desk."
    "And back out."
    if not persistent.ch6_howto_seen:
        $ persistent.ch6_howto_seen = True
        call screen pz_intro
    jump c6_day_hub


## ------------------------------------------------------------------ DAYS
## No fixed number of actions. In the shop you can buy income, upgrades and
## retries in any combination, until you run out of coins or press Continue.
label c6_day_hub:
    $ c6_day += 1
    $ night = c6_day
    $ c6_worked = False
    $ c6_arc_today = 0
    $ quick_menu = True
    scene bg pz_day
    with dissolve
    $ renpy.notify("Good moment to save your game.")
    if c6_day == 1:
        "Day 1. Nothing's broken yet. Nothing has been salvaged yet."
        "Work first. Every coin counts, and then there's the shop."
    else:
        "Day [c6_day]."
    if c6_ready():
        "Everything is repaired. Everything is bought. There's only one thing left in this building."
label c6_shop:
    scene bg pz_day
    if c6_ready():
        $ renpy.notify("Everything is done. Press Continue.")
    $ _a = renpy.call_screen("pz_shop")
    if config.developer and getattr(store, "_salv_len", None):
        $ open("/tmp/devlog.txt", "a").write("ch6 day=%s coins=%s inc=%s act=%s\n" % (c6_day, coins, c6_inc_total(), _a))
    if _a == "go":
        if c6_ready():
            jump ch6_finale
        jump c6_night_play
    elif _a == "help":
        call screen pz_intro
    elif _a == "work":
        call c6_work
    elif _a == "arcade":
        call c6_arcade
    elif _a[0] == "buy":
        $ c6_buy(_a[1])
    elif _a[0] == "retry":
        $ coins -= C6_RETRY
        call c6_salvage(_a[1], True)
    elif _a[0] == "repair":
        call c6_repair(_a[1])
    jump c6_shop


label c6_arcade:
    scene bg pz_day
    python:
        _al = c6_lv.get("arcade", 0)
        _items = [("Flappy Parrot (1 coin per point)", "flap")]
        _items.append(("Afton Run (1 coin per 100 points)", "dino") if _al >= 2 else ("Afton Run (locked: Arcade upgrade 1)", "locked"))
        _items.append(("Fishing (1 coin per fish)", "fish") if _al >= 3 else ("Fishing (locked: Arcade upgrade 2)", "locked"))
        _items.append(("Duck Dive (pick 3 ducks, the number is your coins)", "duck") if _al >= 4 else ("Duck Dive (locked: Arcade upgrade 3)", "locked"))
        _items.append(("Leave the arcade", "back"))
        _g = renpy.display_menu(_items)
    if _g == "back":
        return
    if _g == "locked":
        "That cabinet isn't hooked up yet. Buy more arcade machines in the shop."
        jump c6_arcade
    $ _left = max(0, C6_ARC_CAP - c6_arc_today)
    if _g == "flap":
        $ _sc = renpy.call_screen("flappy_game")
        $ _won = int(_sc)
    elif _g == "duck":
        $ _sc = renpy.call_screen("duck_dive")
        $ _won = int(_sc)
    elif _g == "fish":
        $ _sc = renpy.call_screen("fishing_game")
        $ _won = int(_sc)
    else:
        $ _sc = renpy.call_screen("dino_game")
        $ _won = int(_sc) // 100
    $ _won = min(_won, _left)
    $ coins += _won
    $ c6_arc_today += _won
    if config.developer and getattr(store, "_autohit", False):
        $ config.skipping = "fast"
        $ open("/tmp/devlog.txt", "a").write("ch6 arcade %s score=%s coins=%s\n" % (_g, _sc, _won))
    if _won > 0:
        "That's [_won] coins from the machine. ([c6_arc_today] of [C6_ARC_CAP] today.)"
    else:
        "No coins from that one."
    return


label c6_work:
    scene bg pz_workshop
    with dissolve
    "I clock in. Boxes of parts, a soldering iron, a stack of paperwork."
    "The work is steady. Make a mistake and it costs time. Do it right and it pays."
    $ c6_worked = True
    python:
        _earn = 40 + 10 * c6_day
        for _i in range(2):
            _r = renpy.call_screen("skill_check", who="Work", part="WORK", hits=1, speed=1.0 + 0.05 * c6_day,
                                   zone=55, reverse=False, title="WORK: ASSEMBLE PARTS (%d of 2)" % (_i + 1))
            _earn += {"great": 70, "good": 45}.get(_r, 15)
        coins += _earn
        renpy.notify("Earned %d coins." % _earn)
    if config.developer and getattr(store, "_autohit", False):
        $ config.skipping = "fast"
    play sound "audio/chime.wav"
    "By the end of the shift I've made [_earn] coins."
    return


label c6_repair(key):
    $ _n = ANIM[key]["name"]
    $ _cost = C6[key]["cost"]
    $ _prem = int(_cost * C6_PREMIUM_MULT)
    $ current_anim = key
    scene bg pz_workshop
    with dissolve
    $ renpy.show(key + " broken", at_list=[twitch])
    with dissolve
    "[_n] is bolted to the workbench. Parts everywhere. Scorch marks. It's still looking at me."
    python:
        _items = [("Standard parts (%d coins)" % _cost, "std" if coins >= _cost else None),
                  ("Premium parts (%d coins, wider skill-check zones)" % _prem, "prem" if coins >= _prem else None),
                  ("Not now", "never")]
        _p = renpy.display_menu(_items)
    if _p == "never":
        $ renpy.hide(key)
        return "never"
    $ coins -= (_cost if _p == "std" else _prem)
    $ _zb = C6_PREMIUM_ZONE if _p == "prem" else 0
    $ _sp = C6[key]["speed"] * (0.92 if chapter_ease else 1.0)
    $ ch5_stage = "broken"
    if key == "moltenfreddy":
        mf "...Hot. Everything's hot..."
    elif key == "scrapbaby":
        sb "You can fix me. You're good at it. I've seen you."
    else:
        lf "...Don't. Touch. The arm."
    call c6_check("ARMS", 1, 0.9 + _sp, 52 + _zb, False, "arms", None)
    "The arms click into place."
    call c6_check("LEGS", 1, 1.0 + _sp, 50 + _zb, False, "legs", None)
    "The legs hold."
    call c6_check("FACE", 2, 1.05 + _sp, 46 + _zb, False, "face", None)
    "The face goes back on. For a second the eyes flicker on."
    if key == "moltenfreddy":
        mf "...Better."
    elif key == "scrapbaby":
        sb "Careful. That one's the face."
    else:
        lf "...Hmm."
    call c6_check("FULL REPAIR", 3, 1.15 + _sp, 42 + _zb, True, "fixed", "FULL REPAIR: [_n]")
    $ c6[key] = "fixed"
    $ repaired.append(key)
    $ persistent.ch6_fixed = len(repaired)
    if key == "moltenfreddy":
        mf "I remember... being put back together before. It didn't feel like this."
    elif key == "scrapbaby":
        sb "It's you. Aren't you the one who put us back together? Last time too."
    else:
        lf "...You fixed me. I won't hurt you. Not tonight."
    "[_n] won't come for me tonight. Or any night."
    $ renpy.hide(key)
    return "done"


label c6_check(part, hits, speed, zone, reverse, new_stage, title):
    call skill_check(current_anim, part, hits=hits, speed=speed, zone=zone, reverse=reverse, title=title)
    if new_stage == "fixed":
        play sound "audio/chime.wav"
        $ renpy.show(current_anim + " fixed", at_list=[repaired_glow])
    else:
        play sound "audio/servo.wav"
        $ renpy.show(current_anim + " " + new_stage, at_list=[twitch])
    with flash
    $ ch5_stage = new_stage
    return


## ---------------------------------------------------------------- SALVAGE
label c6_salvage(key, retry=False):
    $ _n = ANIM[key]["name"]
    $ current_anim = key
    scene bg pz_salvage
    with dissolve
    $ renpy.show(key + " broken", at_list=[twitch])
    with dissolve
    if retry:
        "I drag [_n] back out. This time I'm ready."
    else:
        if key == "moltenfreddy":
            "Something wet slides across the floor and stops. It doesn't look like a body. It looks like a puddle that's learned to move."
        elif key == "scrapbaby":
            "A thin crate rattles. The lid slides open. Long, bent limbs, a cracked porcelain face."
        else:
            "The door is too small for what's behind it. It takes three tries to get him in."
        "{b}[_n].{/b} Salvaged. Bound. Not safe."
    if not persistent.ch6_salv_seen:
        $ persistent.ch6_salv_seen = True
        call screen salvage_intro
    $ quick_menu = False
    window hide
    play music "audio/ambience.wav" fadein 0.5 volume 0.25
    $ _res = renpy.call_screen("salvage_game", key=key, difficulty=C6[key]["diff"] * (1.0 if not chapter_ease else 0.92))
    $ quick_menu = True
    stop music fadeout 0.5
    if config.developer and getattr(store, "_autohit", False):
        $ config.skipping = "fast"
    if config.developer and getattr(store, "_salv_len", None):
        $ open("/tmp/devlog.txt", "a").write("ch6 salvage %s -> %s\n" % (key, _res))
    if _res == "pass":
        $ c6[key] = "passed"
        play sound "audio/chime.wav"
        "The lights on [_n] go out. Quiet."
        "It's done. It won't come after me. I think."
    else:
        $ c6[key] = "failed"
        play sound "audio/jumpscare.wav"
        with hpunch
        "It got loose. It's out there somewhere."
        "I'll see it again tonight."
        "Pay coins to try the salvage again, or repair it in the day. The only way to stop it is to deal with it."
    $ renpy.hide(key + " broken")
    return


## ----------------------------------------------------------------- NIGHTS
label c6_night_play:
    $ night = c6_day
    $ _active = c6_active()
    stop music fadeout 1.0
    scene black
    with dissolve
    show text "{size=90}{b}NIGHT [night]{/b}{/size}\n{size=40}12:00 AM{/size}" at truecenter
    with dissolve
    pause 1.6
    hide text
    scene bg pz_office
    with dissolve
    $ renpy.notify("Good moment to save your game.")
    if night == 1:
        "Night 1. Only the building. Only me."
    elif night >= 5:
        "Something big is walking in the front hall."
    menu:
        "Start Night [night]":
            pass
        "Review how to survive":
            call screen pz_controls
    play music "audio/ambience.wav" fadein 1.0 volume 0.25
    $ quick_menu = False
    window hide
    $ _nr = renpy.call_screen("pizzeria_night", night=night, active=_active)
    $ quick_menu = True
    stop music fadeout 0.5
    if config.developer and getattr(store, "_autohit", False):
        $ config.skipping = "fast"
    if config.developer and getattr(store, "_night_len", None):
        $ open("/tmp/devlog.txt", "a").write("ch6 night=%s active=%s result=%s\n" % (night, _active, _nr))
    if _nr != "win":
        $ current_anim = _nr.split(":", 1)[1]
        $ _death_stage = "broken"
        jump ch6_death
    scene black
    with dissolve
    play sound "audio/6am.mp3"
    show text "{size=110}{b}6:00 AM{/b}{/size}" at truecenter
    with dissolve
    pause 2.4
    hide text
    if night == 1:
        call c6_after_night1
    if night <= 3:
        call c6_salvage(SALV_ORDER[night - 1])
    $ _pay = c6_inc_total()
    if _pay > 0:
        $ coins += _pay
        play sound "audio/chime.wav"
        "The night's takings: [_pay] coins."
    jump c6_day_hub


label c6_after_night1:
    scene bg pz_front
    with dissolve
    "At six, the lights stop flickering. I walk to the front hall to see what was out there."
    "A figure at the far end. Rust-orange. A tall, hunched shape with a long jaw."
    "I know that posture. I know the way it holds its left arm."
    "I put a crowbar through his knees once. In a different building. I watched him go down."
    "He's still walking."
    "And he knows I know."
    return


label ch6_death:
    $ quick_menu = True
    hide screen pz_hud
    window hide
    stop music
    play sound "audio/jumpscare.wav"
    scene black
    show redflash at flicker
    $ renpy.show(current_anim + " broken", at_list=[jumpscare_in])
    pause 1.3
    scene black
    with Dissolve(0.6)
    $ deaths_seen.add(current_anim)
    $ _choice = renpy.call_screen("ch4_death_screen", ANIM[current_anim]["name"], ANIM[current_anim].get("tip"))
    jump c6_night_play


## ------------------------------------------------------------------- END
define hen = Character("Henry", color="#d9c27a", what_prefix="{i}", what_suffix="{/i}")

label ch6_finale:
    stop music fadeout 1.0
    $ quick_menu = True
    scene black
    with dissolve
    "The shelves are full. The stage is lit. The gang is loud in the back room, and the band is tuning up."
    "Nothing is broken. For the first time since I took this job, nothing is broken."
    "Then the scrapes start again. Slow. From the front door, down the hall, toward my desk."
    scene bg pz_front
    with slowfade
    show scraptrap broken at sprite_pos(0.5):
        alpha 0.95
    with dissolve
    sct "...Hello again."
    sct "I remember you. The crowbar. The knees."
    sct "You're lucky you survived last time. I won't make the same mistake twice."
    "He straightens up. The jaw clicks open. He takes a step."
    "Behind me, something heavy shifts on the floor."
    "Then another sound. A servo. A hiss of vents. Footsteps, one pair, then more."
    show moltenfreddy fixed at sprite_pos(0.12)
    with dissolve
    show scrapbaby fixed at sprite_pos(0.3)
    with dissolve
    show lefty fixed at sprite_pos(0.88)
    with dissolve
    "Molten Freddy. Scrap Baby. Lefty. Everyone I put back together."
    "And behind them, in the doorway to the main room, the whole trash gang. And the rockstar band, instruments still in hand."
    "They're not looking at me. They're looking at him. They stand at my back, shoulder to shoulder."
    sct "..."
    sct "No. No, no. That's not..."
    "He takes a step back. The jaw closes. His good arm twitches."
    sct "Not tonight."
    hide scraptrap
    with vpunch
    "He turns and goes for the front door. Faster than he has any right to be."
    scene bg pz_front
    with hpunch
    "I run after him. Down the hall, past the stage, through the dark dining room."
    scene bg exterior
    with dissolve
    "The front door is swinging. The parking lot is empty. Cold air. Gravel."
    "Footprints end at the road. No taillights. No sound."
    "I stand there, breathing hard. He's gone."
    g "Where did he go?"
    scene bg pz_front
    with dissolve
    show scrapbaby fixed at sprite_pos(0.5)
    with dissolve
    sb "...Maybe the Pizzaplex."
    sb "It's the biggest place in town. Lots of rooms. Lots of places to hide."
    "I look at them. Molten Freddy. Lefty. The gang. The band."
    g "Thank you. All of you."
    "Nobody says anything. Lefty tips his head toward the door."
    scene bg pz_office
    with dissolve
    "Back at my desk, a click. A cassette player I don't remember seeing, with a tape I never put in. The label is handwritten: the last one."
    play sound "audio/select.mp3"
    hen "Hello. If you're hearing this, the work is done, and I owe you more than I can put into words."
    hen "I lost my daughter a very long time ago. For years I thought grief was the only thing of hers I had left."
    hen "Then I learned she wasn't the only one. Children who never got to go home, still held in machines that were built to make people smile."
    hen "I tried patience, and then I tried being clever. Neither of them worked on its own."
    hen "You did it the way it should be done. One repair at a time, with your own hands, without asking for anything back."
    hen "Some things can't be fixed with fire or force. They need someone to sit with them and put the pieces back together."
    hen "When you leave this place, don't carry all of it with you. Rest. You've earned it more than anyone."
    hen "And if you ever meet a child who is afraid of the dark, tell them it ends in the morning. It always does."
    "The tape clicks off. The room is quiet. In the back, the band starts up, softly, as if they're afraid to wake someone."
    $ persistent.endings.add("ch6_survived")
    $ persistent.endings.add("ch6_all")
    $ persistent.endings.add("ch6_confronted")
    $ persistent.chapter_unlocked = max(persistent.chapter_unlocked, 7)
    scene black
    with slowfade
    play sound "audio/chime.wav"
    show text "{size=80}{b}CHAPTER 6 COMPLETE{/b}{/size}\n{size=40}Repaired: [persistent.ch6_fixed]{/size}" at truecenter
    with dissolve
    pause 3.0
    hide text
    show text "{size=60}{b}NEXT: THE PIZZAPLEX{/b}{/size}" at truecenter
    with dissolve
    pause
    return
