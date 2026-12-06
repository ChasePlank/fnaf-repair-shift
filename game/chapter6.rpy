## =============================================================================
## CHAPTER 6 — Freddy Fazbear's Pizzeria (FNAF 6)
## Five days and five nights. There are two more days than animatronics to fix,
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

    def c6_active():
        return ["scraptrap"] + [k for k in SALV_ORDER if store.c6[k] == "failed"]


label chapter6_start:
    $ reset_chapter_state(6)
    $ chapter_ease = 5 in persistent.good_endings
    $ guard_name = persistent.guard_name or "Mike"
    $ coins = 60
    $ c6_day = 0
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
label c6_day_hub:
    $ c6_day += 1
    $ night = c6_day
    $ quick_menu = True
    scene bg pz_day
    with dissolve
    show screen pz_hud
    $ renpy.notify("Good moment to save your game.")
    if c6_day == 1:
        "Day 1. Nothing's broken yet. Nothing has been salvaged yet."
        "Work first. Coins will matter."
    elif c6_day == 5:
        "Day 5. The last day."
    else:
        "Day [c6_day]."
label c6_day_menu:
    python:
        items = [("Work a shift (earn coins)", "work")]
        for _k in SALV_ORDER:
            if c6[_k] == "failed":
                _n = ANIM[_k]["name"]
                _cost = C6[_k]["cost"]
                items.append(("Repair %s (parts: %d coins or more)" % (_n, _cost), ("repair", _k) if coins >= _cost else None))
                items.append(("Retry the salvage on %s (%d coins, no day used)" % (_n, C6_RETRY), ("retry", _k) if coins >= C6_RETRY else None))
        items.append(("How Chapter 6 works", "help"))
        _c = renpy.display_menu(items)
    if config.developer and getattr(store, "_salv_len", None):
        $ open("/tmp/devlog.txt", "a").write("ch6 day=%s coins=%s choice=%s\n" % (c6_day, coins, _c))
    if _c == "help":
        call screen pz_intro
        jump c6_day_menu
    elif _c == "work":
        call c6_work
    elif _c[0] == "retry":
        $ coins -= C6_RETRY
        call c6_salvage(_c[1], True)
        jump c6_day_menu
    else:
        call c6_repair(_c[1])
        if _return == "never":
            jump c6_day_menu
    hide screen pz_hud
    jump c6_night_play


label c6_work:
    scene bg pz_workshop
    with dissolve
    "I clock in. Boxes of parts, a soldering iron, a stack of paperwork."
    "The work is steady. Make a mistake and it costs time. Do it right and it pays."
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
    elif night == 5:
        "The last night. Something big is walking in the front hall."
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
    play sound "audio/chime.wav"
    show text "{size=110}{b}6:00 AM{/b}{/size}" at truecenter
    with dissolve
    pause 2.4
    hide text
    if night == 1:
        call c6_after_night1
    if night <= 3:
        call c6_salvage(SALV_ORDER[night - 1])
    if night >= 5:
        jump ch6_end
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
label ch6_end:
    $ _kept = len([k for k in SALV_ORDER if c6[k] in ("fixed", "passed")])
    scene bg pz_front
    with slowfade
    "Five nights. The building is quiet."
    "I walk to the front hall for the last time. The scrapes on the floor lead out the door."
    show scraptrap broken at sprite_pos(0.5):
        alpha 0.9
    with dissolve
    sct "...Hello again."
    "He's smiling. Or the jaw is hanging open."
    "I don't have a crowbar. I don't have anything."
    sct "Not tonight."
    hide scraptrap
    with dissolve
    "He's gone. The floor is quiet."
    "I know he'll be back. I just don't know when."
    $ persistent.endings.add("ch6_survived")
    if _kept == 3:
        $ persistent.endings.add("ch6_all")
    scene black
    with slowfade
    play sound "audio/chime.wav"
    show text "{size=80}{b}CHAPTER 6 COMPLETE{/b}{/size}\n{size=40}Salvages dealt with: [_kept] of 3 · Repaired: [persistent.ch6_fixed]{/size}" at truecenter
    with dissolve
    pause 3.0
    hide text
    show text "{size=60}{b}TO BE CONTINUED{/b}{/size}" at truecenter
    with dissolve
    pause
    return
