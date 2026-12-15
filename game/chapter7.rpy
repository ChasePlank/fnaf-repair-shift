## =============================================================================
## Chapter 7 - The ruined Pizzaplex (Security Breach: Ruin)
## Top-down stealth (ruin.rpy). Collect color-coded parts, read notes, repair at
## the Parts & Service terminal. Failing a repair skill check is death.
## All lore is from the canon games, except the Bonnie note, which says so.
## =============================================================================

init python:
    ## notes that must be read to open the next room (the guided story)
    C7_REQ = {
        "atrium":   ["quake", "hostile", "stage", "malf", "child"],
        "rockstar": ["rr_dir", "rr_bonnie"],
        "golf":     ["claws", "miss"],
        "catwalk":  ["cat_route", "cat_slick"],
        "kitchen":  ["fire", "chica"],
        "salon":    ["salon1", "salon2"],
        "raceway":  ["rox1", "rox2"],
        "bowl":     ["under"],
        "fazer":    ["fazer1", "fazer2"],
        "daycare":  [],
    }
    C7_CHAIN = ["atrium", "rockstar", "golf", "catwalk", "kitchen", "salon"]
    C7_TITLES = {"atrium": "The Atrium", "rockstar": "Rockstar Row", "golf": "Monty's Gator Golf", "catwalk": "The Catwalks",
                 "kitchen": "Chica's Bakery", "salon": "Glamrock Salon", "raceway": "Roxy Raceway", "bowl": "Bonnie Bowl",
                 "fazer": "Fazer Blast", "daycare": "Superstar Daycare", "sinkhole": "The Sinkhole"}
    C7_PLAN = {
        0: [("ARMS", 1, 1.0, 60), ("LEGS", 1, 1.1, 55)],
        1: [("FACE", 2, 1.1, 52), ("FULL REPAIR", 3, 1.2, 48)],
    }
    C7_DEATH = {
        "freddy": "He heard you. He always hears the stage lights.",
        "chica": "She was following the smell of you.",
        "monty": "Gators don't give up the hunt.",
        "roxy": "Don't make noise near Roxy. She can't see you. She doesn't need to.",
        "moon": "Moon doesn't need much light. Hide, or use the flashlight to buy a few seconds.",
        "bonnie": "",
    }

    def c7_blocked(room):
        ## Roxy Raceway and Bonnie Bowl are barricaded. Only Monty's claws open them.
        return room in ("raceway", "bowl") and store.c7_rep["monty"] < 2

    def c7_refresh_unlocks():
        """returns the list of newly opened rooms (the story order lives here)"""
        new = []
        def op(r):
            if r not in store.c7_unlocked:
                store.c7_unlocked.append(r)
                new.append(r)
        for i, r in enumerate(C7_CHAIN[:-1]):
            if c7_room_left(r) == 0 and r in store.c7_unlocked:
                op(C7_CHAIN[i + 1])
        if c7_room_left("salon") == 0 and "salon" in store.c7_unlocked:
            op("raceway")
            op("bowl")
        if c7_room_left("raceway") == 0 and c7_room_left("bowl") == 0 and "raceway" in store.c7_unlocked and "bowl" in store.c7_unlocked:
            op("fazer")
        return new

    def c7_room_left(room):
        return len([n for n in C7_REQ.get(room, []) if n not in store.c7_read])

    def c7_lore_total():
        return len([1 for r in RUIN_ROOMS.values() for l in r["lore"]]) + 1

    def c7_lore_found():
        return len(store.c7_read)

    def c7_bot_pick():
        ## dev only: choose the next room for the test bot
        store._c7_picks = getattr(store, "_c7_picks", 0) + 1
        if store._c7_picks > 60:
            return None
        if c7_sink_ready():
            return "sinkhole"
        if not store.c7_eclipse and store._c7_picks == 1:
            return "daycare"
        order = ["atrium", "rockstar", "golf", "catwalk", "kitchen", "salon", "raceway", "bowl", "fazer", "daycare"]
        for r in order:
            if r != "daycare" and (r not in store.c7_unlocked or c7_blocked(r)):
                continue
            if c7_room_left(r) or c7_parts_left(r) or (r == "bowl" and len(store.c7_signs) < 3):
                return r
            if r == "daycare" and not store.c7_eclipse:
                return r
        for r in order:
            if r in store.c7_unlocked and not c7_blocked(r) and any(ruin_can_repair(k) for k in RUIN_OWNER.values()):
                return r
        return None

    def c7_all_restored():
        return all(store.c7_rep[k] >= 2 for k in ("freddy", "chica", "monty", "roxy"))

    def c7_ending_kind():
        ## good: a good ending in every earlier chapter, everyone restored, and Eclipse saved.
        ## neutral: anything less. (Death is the bad ending and is recorded where it happens.)
        ge = persistent.good_endings or set()
        if all(c in ge for c in (1, 2, 3, 4, 5)) and store.c7_eclipse and c7_all_restored():
            if store.c7_rep["bonnie"] >= 2:
                return "secret"
            return "good"
        return "neutral"

    def c7_sink_ready():
        return c7_all_restored() and c7_room_left("fazer") == 0

    def c7_parts_left(room):
        n = 0
        d = RUIN_ROOMS[room]
        for (slot, x, y) in d["parts"]:
            if slot not in store.c7_got:
                n += 1
        if "alc" in d and store.c7_bonnie_found and d["alc"][0] not in store.c7_got:
            n += 1
        return n

    ## id: (title, body, the guard's comment)
    LORE = {
        "quake": ("Newspaper, taped to a window",
                  "MEGA PIZZAPLEX DAMAGED. A powerful earthquake struck overnight. The complex is closed until further notice. Staff are asked not to enter the lower levels.",
                  "The date is smudged. The paper is yellow. Nobody has been in here for a long time."),
        "hostile": ("Staff notice: ALL STAFF",
                    "The Glamrock animatronics are no longer following their routines. Glamrock Freddy, Chica, Monty and Roxy are all damaged and hostile. They will not respond to staff. Do not approach. If one sees you, run and hide. If you hide in a locker, they lose you.",
                    "That's the reason they walk the halls like that. They aren't guarding the place. They're looking for someone to hurt. I'll have to stay quiet."),
        "stage": ("Maintenance memo: Parts and Service",
                  "Parts and Service sits below the stage. The emergency lift terminals are wired into the blue safe rooms. A damaged animatronic can be rebuilt there if the right parts are brought in. Parts are color-coded by owner.",
                  "Under the stage. So there's a way to fix them. If I can bring them back, maybe they stop hunting me."),
        "malf": ("Stage log: Glamrock Freddy",
                 "Freddy locked up mid-show. Lights on, band playing, and Freddy stopped dead in the middle of the song. After that he stopped answering the security desk. A child was inside the building after closing. Freddy took him to the lobby, against orders.",
                 "A malfunction, and an animatronic that wouldn't take orders. That's the Freddy I've been hiding from. Not the one in the log."),
        "child": ("Missing: Gregory",
                  "A boy was locked in overnight. Security found nothing. A girl named Cassie left a message on the desk: 'He's still down there. Under the plex. I'm going after him.'",
                  "A kid trapped in this place, and someone who went in after him. Either way, they went down. That's where I need to go, too."),
        "rox1": ("Sign: Roxy Raceway",
                 "SIGN UP TODAY AND BE A WINNER! NOBODY LIKES A LOSER.",
                 "Somebody painted that on the wall, on a loop. It reads like a threat now."),
        "rox2": ("Maintenance: S.T.A.F.F. bots",
                 "Driver-assist S.T.A.F.F. bots keep being found beheaded on the track. Roxy takes it out on them when she loses. One headless bot sits on a yellow kart, still strapped in.",
                 "Roxy's whole act was winning. When she lost, the bots paid for it. And now she can't see anything. She's listening for the next one."),
        "claws": ("Monty Upgrade: MAINT LOG",
                  "Montgomery's claw upgrades allow him to play the bass. After performances, he mostly uses them to cause damage.",
                  "Claws he got right after Bonnie went missing. I'm going to keep that in my head."),
        "miss": ("Missing: SECURITY REPORT",
                 "12:24 AM: Glamrock Bonnie left his green room in Rockstar Row, heading east toward the atrium. 2:40 AM: entered the East Arcade. 4:12 AM: entered Monty Golf. No further sightings.",
                 "He went east, then to the arcade, then here. And then nothing. Where does a seven-foot rabbit go?"),
        "under": ("Message: The Understudy",
                  "Parts and Service made the adjustments needed for Montgomery Gator to replace Glamrock Bonnie. Most Bonnie art has been removed from Bonnie Bowl. Children keep asking where he is.",
                  "Three wet-floor bots, all parked facing the same curtain. Something about the lanes is wrong. Shut them off and see what they were guarding."),
        "body": ("(this is only a theory) Bonnie's body",
                 "(this is only a theory) The claws came after Bonnie was gone. His chest is clawed open and his head is smashed. Beside him lie corroded Staff Bot parts that are older than his own endoskeleton. This wasn't done by anything from this place. Something older. Something burned.",
                 "Burntrap. Scraptrap. The thing I chased out of the pizzeria. That's a theory, nothing more. But those parts aren't from here."),
        "fire": ("Incident report: the sublevels",
                 "A fire in the sublevels beneath the plex. The remains of the old pizzeria burned. The sprinklers did not respond. The sinkhole is the last place anyone saw the flames.",
                 "Gregory and Freddy burned the old pizzeria. Whoever stayed behind in it didn't leave."),
        "chica": ("Kitchen log: Glamrock Chica",
                  "Chica is covered in mouldy cheese and missing her left arm. Her voicebox is still working.",
                  "Cheese on the floor, cheese on her. The kitchen has been closed for months, and she still circles it."),
        "sun": ("Sun's plea",
                "REBOOT US. I'm trapped in the nap. Moon won't let me out. Turn on the generators. The light hurts him. When he stands still, use the wrench on the back of his head.",
                "The flashlight stuns him for a few seconds. The generators hold him still. The wrench ends it. That's the whole plan."),
        "plush": ("Moon plush",
                  "I never slept better than I did in the daycare.",
                  "Someone left this behind. Someone who used to love this place."),
    }

label chapter7_start:
    stop music fadeout 1.0
    $ reset_chapter_state(7)
    $ quick_menu = True
    python:
        cols = ["orange"] * 4 + ["yellow"] * 4 + ["purple"] * 4
        renpy.random.shuffle(cols)
        ## all four of Monty's parts are always in places you can reach before the barricades open
        early = list(RUIN_EARLY_SLOTS)
        renpy.random.shuffle(early)
        greens = early[:4]
        rest = [x for x in RUIN_PART_SLOTS if x not in greens]
        store.c7_partmap = dict(zip(rest, cols))
        for _g in greens:
            store.c7_partmap[_g] = "green"
        store.c7_rep = {"freddy": 0, "chica": 0, "monty": 0, "roxy": 0, "bonnie": 0}
        store.c7_bag = {"orange": 0, "yellow": 0, "green": 0, "purple": 0, "blue": 0}
        store.c7_got, store.c7_read, store.c7_seen, store.c7_signs, store.c7_gens = set(), set(), set(), set(), set()
        store.c7_unlocked = ["atrium"]
        store.c7_curtain = store.c7_bonnie_found = store.c7_eclipse = store.c7_moon_down = store.c7_moon_warned = False
        store.c7_moon_lvl = 0
        store.c7_fin_broken = store.c7_fin_fuse = False
        store.c7_fin_phase = 0
        store.c7_fin_secret = False
        store.c7_fin_moon_t = 0.0
        store.c7_fin_i = store.c7_fin_fails = 0
        store.c7_pos = None
    scene black
    with dissolve
    show text "{size=70}{b}CHAPTER 7{/b}{/size}\n{size=44}The Ruin{/size}" at truecenter
    with dissolve
    pause 2.0
    hide text
    with dissolve
    "The Pizzaplex. The biggest place in town. Lots of rooms. Lots of places to hide."
    "Scrap Baby was right. The prints from the parking lot don't lead anywhere else. They lead here."
    "The front doors hang open. Glass is everywhere. The lights are out, but the building isn't dead. Something is moving inside."
    g "He came in here. I can feel it."
    "The first thing I see inside is Glamrock Freddy. He's standing in the atrium, walking in a slow circle. His eyes are bright. They are not looking for friends."
    if not persistent.c7_howto_seen:
        call screen ruin_howto
        $ persistent.c7_howto_seen = True
    jump c7_map


label c7_map:
    $ c7_pos = None
    $ quick_menu = True
    if config.developer and getattr(store, "_c7_bot", False):
        $ c7_room = c7_bot_pick()
        $ open("/tmp/devlog.txt", "a").write("pick %s bag=%s rep=%s parts=%s\n" % (c7_room, c7_bag, c7_rep, [c7_parts_left(r) for r in ("atrium","golf","raceway","bowl","kitchen","daycare")]))
        if c7_room is None:
            jump c7_bot_done
        if c7_room == "sinkhole":
            jump c7_sinkhole
        jump c7_go
    scene black
    with dissolve
    python:
        _hint = ""
        if c7_eclipse:
            _bits = []
            for _r in ("atrium", "raceway", "golf", "bowl", "kitchen", "daycare"):
                if _r in c7_unlocked or _r == "daycare":
                    _n = c7_parts_left(_r)
                    if _n:
                        _bits.append("%s: %d" % (C7_TITLES[_r], _n))
            _hint = "Eclipse: parts left. " + (", ".join(_bits) if _bits else "none that I can see.")
        elif c7_moon_lvl > 0:
            _hint = "Moon is hunting you. The daycare may hold the answer."
    if _hint:
        "[_hint]"
    python:
        _items = [("Where to?", None)]
        for _r in ("atrium", "rockstar", "golf", "catwalk", "kitchen", "salon", "raceway", "bowl", "fazer"):
            if _r in c7_unlocked:
                _lab = C7_TITLES[_r]
                if c7_blocked(_r):
                    _lab += " (barricaded)"
                elif c7_room_left(_r):
                    _lab += " (%d notes to read)" % c7_room_left(_r)
                _items.append((_lab, _r))
        _items.append((C7_TITLES["daycare"], "daycare"))
        if c7_sink_ready():
            _items.append(("The Sinkhole", "sinkhole"))
        _lore = "Lore found: %d of %d." % (c7_lore_found(), c7_lore_total())
    "[_lore]"
    $ c7_room = renpy.display_menu(_items)
    if c7_room == "sinkhole":
        jump c7_sinkhole
    jump c7_go


label c7_go:
    if c7_blocked(c7_room):
        "A barricade of twisted shelving and steel blocks the way. I can't get through, and I can't cut it. Something with real strength would have to tear it open."
        jump c7_map
    if c7_room not in c7_seen:
        $ c7_seen.add(c7_room)
        $ renpy.call("c7_first_" + c7_room)
    $ c7_pos = None
    jump c7_play


label c7_play:
    $ quick_menu = False
    $ _r = renpy.call_screen("ruin_room", c7_room)
    $ quick_menu = True
    if config.developer and getattr(store, "_c7_bot", False):
        $ config.skipping = "fast"
    if _r == "exit":
        jump c7_map
    if _r == "terminal":
        call c7_terminal
        jump c7_play
    if _r == "curtain":
        call c7_curtain_scene
        jump c7_play
    if _r == "moon_down":
        "The second generator catches. Light slams down on the play structure. Moon locks up mid-lunge, arms in the air, glitching."
        sn "...Now. The wrench. Back of the head. Please."
        jump c7_play
    if _r == "reboot":
        jump c7_reboot
    if _r == "burn":
        jump c7_burn
    if _r == "computer":
        jump c7_computer
    if _r == "eclipse_back":
        jump c7_eclipse_back
    if isinstance(_r, tuple) and _r[0] == "lore":
        $ c7_lore_id = _r[1]
        call c7_note
        jump c7_play
    if isinstance(_r, tuple) and _r[0] == "caught":
        $ c7_who = _r[1]
        jump c7_death
    jump c7_play


label c7_note:
    $ _t, _b, _c = LORE[c7_lore_id]
    $ c7_read.add(c7_lore_id)
    play sound "audio/chime.wav"
    if config.developer and getattr(store, "_c7_bot", False):
        $ open("/tmp/devlog.txt", "a").write("note %s\n" % c7_lore_id)
    else:
        call screen ruin_note(_t, _b, _c)
    if c7_lore_id == "body" and not c7_bonnie_found and not c7_eclipse:
        "I can't do anything for him yet. Every time I get close, the lights in the Bowl cut out and I hear something on the ceiling. Moon is still hunting me. I need to fix that before I can come back for Bonnie."
        $ c7_read.discard("body")
    if c7_lore_id == "body" and c7_eclipse:
        if not c7_bonnie_found:
            $ c7_bonnie_found = True
            "Somewhere in the plex, panels that were never there slide open. I can feel it. Blue parts, hidden in a panel in every room I've already searched. A bonus. Nobody needs him, but he'd come back if I did."
    python:
        _room = c7_room
        _new = c7_refresh_unlocks()
    if _new:
        python:
            _tn = ", ".join(C7_TITLES[r] for r in _new)
        "That's everything I need from here. New places to look: [_tn]."
        if "raceway" in _new and c7_rep["monty"] < 2:
            "But Roxy Raceway and Bonnie Bowl are barricaded. Whatever tears through that, it has to be strong."
    elif _room == "fazer" and c7_room_left("fazer") == 0 and not c7_all_restored():
        "The trail ends in the sublevels. I'd better have everyone upstairs standing on their own feet before I go down."
    return


## --------------------------------------------------------------- first visits
label c7_first_atrium:
    scene black
    with dissolve
    "The Atrium. A glass ceiling that isn't glass anymore. Neon sign pieces on the floor."
    g "Glamrock Freddy. Still on his feet. Still walking."
    "I read the newspapers in the windows. I look for what happened, and for where he went."
    "Somewhere on this floor there are parts. Orange for Freddy. Yellow for Chica. Green for Monty. Purple for Roxy."
    "There's a blue room in the corner. A safe room, with a terminal. The door looks sturdy."
    return

label c7_first_raceway:
    scene black
    with dissolve
    "Roxy Raceway. Tire tracks across the floor. Banners, mostly shredded."
    "Glamrock Roxy's eyes are cracked. She can't see. She is listening."
    g "Don't make a sound near her."
    return

label c7_first_golf:
    scene black
    with dissolve
    "Monty's Gator Golf. Windmills snapped in half. The water in the hazards is black."
    "Something in here keeps its claws sharp."
    return

label c7_first_bowl:
    scene black
    with dissolve
    "Bonnie Bowl. Lanes glow dull blue. The shoe counter is empty. A curtain hangs at the end of the lanes, and there are three wet-floor bots standing guard."
    g "The bot's yellow light keeps blinking. I don't think they're guarding the floor."
    return

label c7_first_rockstar:
    scene black
    with dissolve
    "Rockstar Row. A long hall of green-room doors, each with a star on it. The carpet is soaked. A bass note rattles somewhere, off tempo."
    "Glamrock Freddy walks the hall like he's looking for a cue."
    return

label c7_first_catwalk:
    scene black
    with dissolve
    "The Catwalks. A steel walkway above the attractions. Pipes, cables, and a drop on both sides."
    "Down below, something big pushes through the wreckage. Monty."
    return

label c7_first_salon:
    scene black
    with dissolve
    "Glamrock Salon. Mirrors with bulbs around them, half of them blown out. A stage with a single chair on it."
    "Roxy's voice hums from somewhere in the dark. A tune, slowed down."
    return

label c7_first_fazer:
    scene black
    with dissolve
    "Fazer Blast. Black light, glow paint, foam walls. A laser tag arena, built like a maze."
    "Something walks the aisles with a slow, heavy step. Freddy. His head is half gone."
    return

label c7_first_kitchen:
    scene black
    with dissolve
    "Chica's Bakery. Mould on the walls. Cheese on the floor. It smells like old grease and old pizza."
    "Something is humming a little tune in here, off key."
    return

label c7_first_daycare:
    scene black
    with dissolve
    "Superstar Daycare. Slides, ball pits, a castle in the middle. The lights are dead."
    "Then something grabs the rail above me and lunges."
    mn "Nap time. You are awake."
    "I get the flashlight up on instinct. The light hits his face. He flinches and hangs there, frozen."
    "Another voice. Warmer. It comes out of the same mouth."
    sn "...Wait. Please. Don't run."
    sn "I'm trapped in the nap. He won't let me out. You can fix us."
    sn "Turn on the generators. The light hurts him. When he's pinned, use the wrench on the back of my head."
    g "Generators. Flashlight. Wrench. Got it."
    mn "No more Sun."
    "He's free again. He's coming."
    return


## --------------------------------------------------------------- the curtain
label c7_curtain_scene:
    $ c7_curtain = True
    $ renpy.block_rollback()
    "The third wet-floor bot shuts down with a long, low whine."
    "The curtain at the end of the lanes shudders. Then it slides open."
    "Behind it, a small room. A body, sitting against the wall."
    "A seven-foot rabbit. Blue. His chest is clawed open. His head is smashed in. A bowling ball lies a few feet from him."
    g "Bonnie."
    "I walk up to him. I should look away, and I don't."
    return


## ------------------------------------------------------------ the Moon reboot
label c7_reboot:
    $ quick_menu = False
    "Moon is standing in the middle of the play area. He isn't moving. He's glitching, over and over."
    "I slide the wrench in at the back of his head."
    play sound "audio/check_alert.wav"
    $ _sc = renpy.call_screen("skill_check", who="Moon", part="REBOOT", hits=1, speed=1.0, zone=60, reverse=False, title=None)
    $ quick_menu = True
    if config.developer and getattr(store, "_autohit", False):
        $ open("/tmp/devlog.txt", "a").write("moon reboot %s\n" % _sc)
        $ config.skipping = "fast"
    if _sc == "fail":
        $ c7_who = "moon"
        jump c7_death
    play sound "audio/shock.wav"
    scene black
    with flash
    "The lights flicker. Two voices, one voice. Then neither."
    scene black
    ecl "Happy Birthday!"
    ecl "Warning, warning. Safety mode active."
    ecl "Hello, friend. I will be watching the halls with you. If I see something, I'll tell you. And if something has you, I'll try to pull you back."
    $ c7_eclipse = True
    $ c7_moon_lvl = 0
    $ c7_moon_down = False
    "Eclipse is with me now. He'll point me toward parts, and once per repair he can pull me back from a mistake."
    "Moon is gone. For good."
    jump c7_map


## ------------------------------------------------------------ the terminal
label c7_terminal:
    scene black
    with dissolve
    if "stage" not in c7_read:
        "A terminal glows blue in the corner of the safe room. Most of the screen is static. 'SERVICE LIFT OFFLINE.'"
        "Maybe somewhere in this building there's a note that says how it works."
        return
    python:
        _items = []
        for _k in ("freddy", "chica", "monty", "roxy", "bonnie"):
            if _k == "bonnie" and not c7_bonnie_found:
                continue
            _st = ["ruined", "shattered", "restored"][c7_rep[_k]]
            _items.append(("%s (%s)" % (RUIN_NAMES[_k], _st), _k))
        _items.append(("Leave the terminal", None))
    "Parts and Service. The door seals. Nothing gets in here."
    "A repair is fatal if it goes wrong. Save first."
    jump c7_terminal_pick


label c7_terminal_pick:
    if config.developer and getattr(store, "_c7_bot", False):
        $ _pick = ([k for (_l, k) in _items if k and ruin_can_repair(k)] + [None])[0]
        $ config.skipping = "fast"
    else:
        $ _pick = renpy.display_menu([("Which one?", None)] + _items)
    if _pick is None:
        return
    $ _need = ruin_need(_pick)
    $ _have = c7_bag[[c for c, o in RUIN_OWNER.items() if o == _pick][0]]
    if c7_rep[_pick] >= 2:
        $ _nm = RUIN_NAMES[_pick]
        "[_nm] is already restored."
        jump c7_terminal_pick
    if _have < _need:
        $ _short = _need - _have
        if _short == 1:
            "Insufficient parts, 1 part needed."
        else:
            "Insufficient parts, [_short] parts needed."
        jump c7_terminal_pick
    $ c7_repair_key = _pick
    call c7_repair
    return


label c7_repair:
    $ _k = c7_repair_key
    $ _stage = c7_rep[_k]
    $ _plan = C7_PLAN[_stage]
    $ _col = [c for c, o in RUIN_OWNER.items() if o == _k][0]
    $ _spare = bool(c7_eclipse)
    $ _i = 0
    $ _name = RUIN_NAMES[_k]
    "[_name] is on the table. Screws, plates, wires. I have to be careful."
    while _i < len(_plan):
        $ _part, _h, _sp, _z = _plan[_i]
        $ _sp = _sp + (0.1 if _k == "roxy" else 0) + (0.1 if _k == "bonnie" else 0)
        $ quick_menu = False
        play sound "audio/check_alert.wav"
        $ _sc = renpy.call_screen("skill_check", who=_name, part=_part, hits=_h, speed=_sp, zone=_z, reverse=False, title=None)
        $ quick_menu = True
        if config.developer and getattr(store, "_autohit", False):
            $ open("/tmp/devlog.txt", "a").write("c7 %s %s %s\n" % (_k, _part, _sc))
            $ config.skipping = "fast"
        if _sc == "fail":
            if _spare:
                $ _spare = False
                play sound "audio/shock.wav"
                ecl "Mistake detected. Safety mode. Try again."
            else:
                $ c7_who = _k
                $ c7_in_repair = True
                jump c7_death
        else:
            $ _i += 1
    python:
        c7_bag[_col] -= ruin_need(_k)
        c7_rep[_k] += 1
        if not c7_eclipse:
            c7_moon_lvl += 1
    play sound "audio/chime.wav"
    if c7_rep[_k] == 1:
        "[_name] lifts their head. Less broken than before: fewer plates missing, the wiring tucked away, the frame straighter. Still shattered, still slow and half-blind. But better."
    else:
        "[_name] is restored. The eyes are steady. They look at me, and then at the door. They aren't hunting me anymore."
    call c7_repair_line
    if c7_rep[_k] == 2:
        call c7_ability_line
    if c7_moon_lvl > 0 and not c7_eclipse:
        if not c7_moon_warned:
            $ c7_moon_warned = True
            "The lights in the hall flicker. Something on the ceiling whines, then goes silent."
            "I don't know what it is. But every repair I make seems to wake something else. It's looking for me."
            "Sun said something about a daycare. Maybe the answer is there."
        else:
            "Moon is awake again. He's faster. He's closer."
    return


label c7_ability_line:
    if c7_repair_key == "freddy":
        gfr "If something is after you, press the button on my chest. Climb in. I'll hold the door for ten seconds."
        "(Glamrock Freddy can store you in his chest. For 10 seconds, nothing can catch you. Press Q, or the CHEST button.)"
    elif c7_repair_key == "chica":
        gch "I can still sing. Loud. If something gets too close, I can make it stop."
        "(Glamrock Chica's voice stuns whatever is close by. Press C, or the VOICE button.)"
    elif c7_repair_key == "monty":
        mon "These claws were never for the guitar. Let me show you."
        "(Monty's claws can break barricades. Roxy Raceway and Bonnie Bowl are open.)"
    elif c7_repair_key == "bonnie":
        "He doesn't say anything. But something about the way he stands has changed."
    elif c7_repair_key == "roxy":
        rox "I can't see you. But I can see everything else. Parts, wires, all of it. Even through walls."
        "(Roxy's x-ray shows every part in a room.)"
    return


label c7_repair_line:
    python:
        _lines = {
            ("freddy", 1): ("gfr", "...Hello? Where is everyone? Where's Gregory?"),
            ("freddy", 2): ("gfr", "I remember. Thank you. I'm ready."),
            ("chica", 1): ("gch", "I can smell... cheese. Is that me?"),
            ("chica", 2): ("gch", "Let's eat! ...Oh. I'm sorry. I got carried away."),
            ("monty", 1): ("mon", "Who's there? Is that a... a fan?"),
            ("monty", 2): ("mon", "I never meant to scratch anyone, you know."),
            ("roxy", 1): ("rox", "Who's there? Nobody likes a loser."),
            ("roxy", 2): ("rox", "I can't see. But I can hear you. You're not so bad."),
            ("bonnie", 1): ("gbo", "...Gone. I was gone. Who put me here?"),
            ("bonnie", 2): ("gbo", "Something came out of the dark. Something burned. I'll help you stop it."),
        }
        _who, _txt = _lines[(c7_repair_key, c7_rep[c7_repair_key])]
    $ renpy.say(globals()[_who], _txt)
    return


## ------------------------------------------------------------------ death
label c7_death:
    $ quick_menu = True
    window hide
    stop music
    play sound "audio/jumpscare.wav"
    scene black
    show redflash at flicker
    pause 1.0
    scene black
    with Dissolve(0.6)
    if getattr(store, "c7_in_repair", False):
        ## a failed repair is a bad ending: no retry, load an earlier save
        $ c7_in_repair = False
        $ _who = RUIN_NAMES[c7_who]
        $ persistent.endings.add("ch7_bad")
        $ renpy.call_screen("ruin_death", "BAD ENDING: your hands slipped.", "The repair on %s failed. Some things can't be fixed twice. Load a previous save." % _who, False)
    $ _who = RUIN_NAMES[c7_who]
    if c7_who == "moon":
        ## being caught in a hunt is a bad ending: no retry
        $ persistent.endings.add("ch7_bad")
        $ renpy.call_screen("ruin_death", "BAD ENDING: you didn't hide.", "Moon found you. Caught in a hunt is death. Load a previous save.", False)
    $ _res = renpy.call_screen("ruin_death", "%s got you." % _who, C7_DEATH.get(c7_who, ""))
    $ c7_pos = None
    jump c7_play


## ------------------------------------------------------------------ the end
label c7_sinkhole:
    $ quick_menu = True
    $ _bot = config.developer and getattr(store, "_c7_bot", False)
    if not _bot:
        if c7_eclipse:
            "The ring of broken concrete is just ahead. Everyone I fixed is already waiting there. Eclipse hovers at my shoulder."
        else:
            "The ring of broken concrete is just ahead. Everyone I fixed is already waiting there. Eclipse isn't with me. He isn't required, but he'd help, and the Daycare is still open."
        "{b}WARNING.{/b} Past this point is the finale. Once I go down, I can't come back up until it's over."
        menu:
            "Go down the Sinkhole":
                pass
            "Not yet":
                jump c7_map
    stop music fadeout 1.0
    scene black
    with slowfade
    gfr "We're with you, [guard_name]."
    gch "All the way down!"
    mon "Not my first hole."
    rox "I can't see it, but I can feel the air coming up. It's hot."
    if c7_eclipse:
        ecl "Safety Mode. I will stay close."
    if c7_rep["bonnie"] >= 2 and c7_ending_kind() == "secret":
        "Bonnie stands at the rim and looks down into the dark. He doesn't follow. He looks like he's thinking."
    elif c7_rep["bonnie"] >= 2:
        "And Bonnie, too, rabbit ears held high, a few steps behind the others."
    "The floor ends at a ring of twisted rebar. Below it the Sinkhole opens like a mouth. There's no stairway, only a drop into the dark."
    gfr "That's a long fall for someone without a chest. Come here."
    "Freddy's chest opens. I climb in, and it closes around me. It's dark and warm and smells of old stage smoke."
    "Then the floor is gone, and there's only falling. A hard stop. Metal screams."
    "The chest opens. Freddy sets me down on my feet."
    gfr "Landed."
    "The others thump down around us, one by one. Monty, Chica, Roxy. Nobody is broken."
    scene black
    with dissolve
    "Black timbers, ash, and warped tile. A sign hangs from one chain: FAZBEAR'S. Beneath it, the dining room of a pizzeria, older and smaller than any I've seen. It's been burned and left to rot."
    "It looks like the first place I ever worked. It's what that place would look like after decades of rain and fire."
    g "Everybody, spread out. Look for him. Anything that opens, anything that works."
    gch "Splitting up in a scary place. What could go wrong?"
    mon "Don't worry. I'm the scary thing."
    "They fan out in the dark. I hear them. Freddy's step, Chica's voice, claws on tile."
    "{i}Claws (V) tear barriers apart. X-ray (X) shows what hides. Freddy's chest (Q) and Chica's voice (C) take 30 seconds to recover.{/i}"
    $ c7_room = "pit"
    $ c7_pos = None
    jump c7_play


label c7_burn:
    $ quick_menu = True
    stop music fadeout 1.0
    scene black
    with dissolve
    "The last door opens onto a small room with a humming light. Cables run across the floor. At the far end there's a window, and behind it a recharge station."
    "It is working. Wires and tubes feed into a body inside it. It's blackened, wrecked, with strips of burned fur and a jaw hanging loose. The station is keeping him alive."
    "His eyes flick open. Two embers."
    "A hand hits the glass with a bang. The whole window shakes."
    btr "{size=60}YOU.{/size}"
    with hpunch
    "He can't get out. Not yet. The glass holds, and the cables pull taut."
    g "Burntrap."
    btr "You came all this way. To the one place I'm going to keep."
    "Then, behind me, something heavy slams. The door I came through shuts, and a bolt falls into place. I pull on it. Nothing."
    with hpunch
    play sound "audio/shock.wav"
    g "No. No, no."
    btr "Now it's only us."
    scene black
    with dissolve
    "Far from the room, the sound rolls through the pizzeria like a gunshot."
    show text "{size=40}Somewhere in the ruin...{/size}" at truecenter
    with dissolve
    pause 1.5
    hide text
    gch "What was that?"
    rox "That was a door. A big one. I know that sound."
    mon "It came from the east wing. Where [guard_name] went."
    gfr "He's in trouble. All of you. Move."
    if c7_eclipse:
        ecl "Taking the vents. It is faster."
    "Four sets of feet hit the floor at once. Claws on tile. A chest plate rattling. A voice box shouting into the dark."
    gch "{b}[guard_name]! HOLD ON!{/b}"
    scene black
    with hpunch
    jump c7_burn_2


label c7_burn_2:
    $ quick_menu = True
    scene black
    with dissolve
    "The sound of them fades. I'm alone with the glass, the cables, and the sound of a dry laugh."
    btr "Run, little guard. Let them run. They won't arrive in time."
    g "In time for what?"
    btr "Did you think the fuse was luck? The door? Every light in this building runs through me. It always has. I only needed someone to do the work."
    btr "I couldn't take them while they were broken. Broken things fight. They resist. A restored machine is clean and quiet and ready to be written over."
    btr "Thank you for bringing them. Thank you for fixing every plate and every wire. You did it all for me."
    "He lets his head fall back against the glass. The embers in his eyes glow brighter. Lights are coming on all over the room, and none of them are mine."
    if c7_eclipse and c7_ending_kind() == "secret":
        "Above the station, a ceiling panel rattles. Then it drops, and something small and orange and violet swings down out of the dark."
        ecl "Hello, Burntrap. Happy Birthday!"
        btr "...No. {b}You.{/b} You're in the way."
        "Burntrap's eyes flare. Green static crawls along the cables, up into the ceiling, and across Eclipse's body. Eclipse jerks like he's been grabbed."
        btr "Override. Override. {b}Override.{/b}"
        ecl "He is in my code. Run. Hide. I can't... I can't hold..."
        "The orange light goes out. Eclipse's face goes blank, then lights again, blue. Moon. His head turns toward me."
        mn "...Found you."
        "He drops from the ceiling and walks toward me. Slowly. He's in no hurry. I back up until the cold wall touches my shoulders."
        "There's nowhere to hide. It doesn't matter. This hunt isn't a hunt. It's Burntrap showing me that the hack is working."
        jump c7_bonnie_scene
    if c7_eclipse:
        "Above the station, a ceiling panel rattles. Then it drops, and something small and orange and violet swings down out of the dark."
        ecl "Hello, Burntrap. Happy Birthday!"
        btr "...No. {b}You.{/b} You're in the way."
        "Burntrap's eyes flare. Green static crawls along the cables, up into the ceiling, and across Eclipse's body. Eclipse jerks like he's been grabbed."
        btr "Override. Override. {b}Override.{/b}"
        ecl "He is in my code. He is trying to take it. I am... fighting it. I can hold him. A little."
        ecl "The computer. On the wall. It opens the doors, and it can stop him before he finishes. Run. {b}Now.{/b}"
    else:
        "Something hits the door. Hard. A fist, a claw, a voice box turned all the way up."
        gch "{b}[guard_name]! Open the door!{/b}"
        btr "Oh, good. Right on time."
        "He smiles, slow and cracked. A line of green light runs from the station and down into the floor."
        btr "Start."
        "On the other side of the door, I hear Monty gasp. Then a growl. Then claws, scraping across metal."
        mon "No. No, stop it. Something is in my head. {b}Get out of my head!{/b}"
        rox "Wait. I can see it. Through the wall. Light, running along the pipes. It's heading right into Monty. He's being pulled on."
        rox "Freddy! It's Monty! He's going to attack us!"
        gfr "I have him. Monty, hold on. I won't break you. I promise. I won't break you."
        "The door shakes with the fight. Metal, claws, a chest plate ringing like a bell."
        btr "Which of them is winning, I wonder? I can't tell from here. I can only hear."
        "He can't see them either. The glass is thick, the door is thicker. And the signal has to come from somewhere. A bundle of cables leads to a console on the wall, humming with a little green screen. It's the only thing in here that isn't the station."
        g "There. That's where it's coming from."
    $ c7_fin_phase = 2
    $ c7_pos = (1700, 265)
    $ c7_pos_room = "pit"
    $ c7_room = "pit"
    jump c7_play


label c7_computer:
    $ quick_menu = True
    $ c7_fin_i = 0
    $ c7_fin_fails = 0
    if c7_eclipse:
        "The console has one working key and a lot of rolling code. Eclipse's voice crackles from the ceiling, thin and far away."
        ecl "Match what I show you. If you miss, I will shut down. Something else will wake up. Hide, and wait for me."
    else:
        "The console is a mess of old code and a power diagram. I don't know what I'm looking at. But I can see the green line of the hack, and I can see where to cut it."
        "Behind the door, the fight goes on. Every wrong move I make is a step in Monty's favor."
    jump c7_computer_loop


label c7_computer_loop:
    $ _plan = [("FIREWALL", 2, 1.0, 50), ("SIGNAL", 2, 1.1, 46), ("BACKDOOR", 3, 1.1, 44), ("OVERRIDE", 3, 1.2, 40), ("POWER CUT", 3, 1.3, 38)]
    while c7_fin_i < len(_plan):
        $ _part, _h, _sp, _z = _plan[c7_fin_i]
        $ quick_menu = False
        play sound "audio/check_alert.wav"
        $ _sc = renpy.call_screen("skill_check", who="Burntrap's console", part=_part, hits=_h, speed=_sp, zone=_z, reverse=False, title=None)
        $ quick_menu = True
        if config.developer and getattr(store, "_autohit", False):
            $ open("/tmp/devlog.txt", "a").write("c7 fin %s %s\n" % (_part, _sc))
            $ config.skipping = "fast"
        if _sc == "fail":
            $ c7_fin_fails += 1
            play sound "audio/shock.wav"
            if c7_eclipse:
                ecl "{b}Error. He is in. He is...{/b}"
                "The static closes over Eclipse. His light goes out. The ceiling goes dark."
                "Then the same body wakes in the dark, with blue eyes, sharp and hungry. For a few seconds, it's Moon I'm looking at."
                $ c7_fin_moon_total = 10.0 + 8.0 * c7_fin_fails
                $ c7_fin_moon_t = c7_fin_moon_total
                if c7_fin_fails > 1:
                    "He's awake longer this time. Eclipse is slower to come back."
                $ c7_pos = (1620, 230)
                $ c7_pos_room = "pit"
                jump c7_play
            elif c7_fin_fails == 1:
                "A crash behind the door. Freddy's chest plate rings, then falls silent."
                rox "Monty got past Freddy! He's coming for me! {b}Chica, get back!{/b}"
                "Freddy isn't destroyed. He's down, and the signal is already in him."
            elif c7_fin_fails == 2:
                rox "I can hear him. He's right in front of me. I can't... I can't see him, I can't..."
                "Claws, a short scream, then quiet. Then a green glow under the door."
            elif c7_fin_fails == 3:
                gch "Everybody, behind me! I'll sing, I'll...!"
                "Her voice box crackles. Stops. A second glow joins the first."
            else:
                "The door slides open on its own. Four shapes stand in the light, eyes green, claws out."
                $ persistent.endings.add("ch7_bad")
                $ _res = renpy.call_screen("ruin_death", "They got you.", "BAD ENDING. Burntrap's hack finished. They were corrupted, not destroyed. All the skill checks start over.")
                $ c7_fin_i = 0
                $ c7_fin_fails = 0
                $ c7_pos = None
                jump c7_computer_loop
        else:
            $ c7_fin_i += 1
    jump c7_hack_stopped


label c7_eclipse_back:
    $ quick_menu = True
    stop sound
    "The blue eyes flicker and go out. A warm orange light comes on in the same face."
    ecl "...Back. I am sorry. He is still pushing. Try again."
    "I go back to the console."
    $ c7_pos = None
    $ c7_pos_room = None
    jump c7_computer_loop


label c7_hack_stopped:
    $ c7_pos = None
    play sound "audio/chime.wav"
    "The last line of code goes dark. The green light along the cables stutters, jumps, and dies."
    btr "{b}No. No, no, no. NO.{/b}"
    "The recharge station sparks. The glass fogs over. His hand slides down it and leaves a long black streak."
    if c7_eclipse:
        ecl "Corruption blocked. He is out. I... I can feel myself again."
    else:
        "Behind the door, green light fades out of four sets of eyes, one after another. The scrape of claws stops."
        mon "...Did I hurt anyone? Freddy? Roxy? Are you...?"
        gfr "I'm fine. You didn't. You didn't."
        rox "My head is quiet. It was so loud. It's quiet now."
        gch "Everyone, count off! One... two..."
    "Locks pop all over the room. The door slides open, and they all rush in."
    gch "[guard_name]!"
    gfr "Are you hurt? Say something."
    g "I'm okay. I'm all right. We're all all right."
    rox "I can't see, but I can tell. You smell like fear and old pizza."
    mon "I'm so sorry. I'm so, so sorry."
    g "It wasn't you. It was him."
    "Everyone turns toward the station. We walk over together, in a line: Freddy, Chica, Monty, Roxy, and me."
    if c7_eclipse:
        "Eclipse floats near my shoulder."
    "Burntrap watches us come. The embers in his eyes shiver. For the first time, I can see something under the rage."
    "Fear."
    g "It's over, Burntrap. You lost. You're finished."
    btr "..."
    btr "{size=50}I always come back.{/size}"
    "He says it low, the way you say it when you've said it a hundred times and every time it was true."
    "I look past him, at the console. The screen still glows. It still has one open line."
    g "We'll see about that."
    "I walk to the console. The others stay at my back."
    $ quick_menu = False
    if config.developer and getattr(store, "_autohit", False):
        $ open("/tmp/devlog.txt", "a").write("c7 fin dots\n")
    else:
        $ renpy.call_screen("c7_dots")
    $ quick_menu = True
    play sound "audio/shock.wav"
    scene black
    with hpunch
    "The line connects. Somewhere in the walls, a relay clicks."
    "Inside the recharge station, a spark. Then a flame, blue at the edge, orange at the heart. It crawls up the tubes and across his burned fur."
    btr "{size=60}NO!{/size}"
    "The station is a sealed glass box. There's nowhere for the heat to go. He slams against the glass, then claws at it, then only leans on it."
    btr "{size=60}AAAAAAHHHH!{/size}"
    "None of us look away. Freddy puts a hand on my shoulder. Chica covers her mouth. Monty and Roxy stand perfectly still."
    "The scream thins out. The embers in his eyes go dim, then dark."
    "The fire keeps burning for a long time. It lights the whole room."
    mon "Is... is that it?"
    g "I think so."
    gfr "He's gone. Really gone."
    if c7_eclipse:
        ecl "I can no longer detect him. Anywhere."
    "The Pizzaplex is quiet. For the first time since I arrived, nobody is hunting anybody."
    jump c7_finish


label c7_bonnie_scene:
    $ quick_menu = True
    $ c7_pos = None
    play sound "audio/shock.wav"
    scene black
    with hpunch
    "Moon stops mid-lunge. His head tilts, like he's listening to something far away."
    "Behind the door, the others are still trying to get through. Freddy's shoulder, Monty's claws, Chica's voice. Nothing. The door doesn't even dent."
    gfr "It won't give. [guard_name]! Hold on!"
    mon "My claws can't get a grip. It's not steel. It's something else."
    "Then, from the hole above, something drops in. Metal on concrete. Loud. Not careful."
    gch "What was that?"
    "Roxy turns toward the sound. Her eyes flick on, and the x-ray lights up the dark: pipes, rubble, a running shape."
    "She opens her mouth. Nothing comes out."
    gfr "Roxy? What do you see? Roxy!"
    "She can't answer. The others read her silence the only way they can."
    gfr "Behind me. Everyone."
    gch "Get ready."
    mon "Claws out."
    "Footsteps. Fast. Heavy. A shape comes into the light, ears up, a bass guitar strap across his chest."
    "Everyone freezes. Even Moon."
    "It's Bonnie."
    "He doesn't slow down. He doesn't say anything. He launches off the floor with both feet, back arched, legs coiled, like a kangaroo."
    play sound "audio/jumpscare.wav"
    scene black
    with hpunch
    "The kick hits the door dead center. It doesn't open. It leaves its hinges, sails across the room, and slams into the far wall. A crack spiders up the concrete, from floor to ceiling."
    btr "{size=70}NO!{/size}"
    "Something made very sure that Bonnie was destroyed, and left him in the dark behind the Bowl. Now I can see why."
    "(Glamrock Bonnie's kick goes through anything. Walls. Doors. Steel.)"
    "Moon is still frozen in place, his blue eyes locked on Bonnie. He doesn't move."
    "Bonnie walks past me. He doesn't look at me. He looks at the station."
    "He grabs the glass door of the recharge station with both hands and tears it off its frame. Wires spark. Burntrap thrashes."
    "Bonnie reaches in, and pulls him out. All of him. Tubes and cables snap loose behind him, one after another."
    "The green light along the walls dies. In the ceiling, the blue goes out of Moon's eyes. It comes back orange."
    ecl "...I'm free. The hack is cut. He is cut off."
    "Eclipse hurries toward us, and the others finally snap out of it. They run through the hole where the door used to be."
    gfr "[guard_name]! Are you...?"
    "They stop at the sight in front of them."
    "Bonnie is holding Burntrap high in one hand, like he weighs nothing. Burntrap kicks, claws, twists. Nothing helps. The grip doesn't move."
    btr "Let me go! LET ME GO!"
    gbo "You thought I was gone, huh?"
    gbo "Well. You're not the only one who always comes back."
    "He lifts Burntrap higher. Then he brings him down, head first, into the concrete floor."
    scene black
    with hpunch
    play sound "audio/shock.wav"
    "Burntrap's skull hits the concrete. He doesn't go still. He's still alive."
    menu:
        "{b}Warning: graphic violence and gore.{/b} The next scene is violent. You can skip it."
        "Watch":
            jump c7_bonnie_gore
        "Skip":
            jump c7_bonnie_sigh


label c7_bonnie_gore:
    "Bonnie doesn't stop. He plants a foot on Burntrap's chest and pulls. Metal screams. An arm comes away."
    btr "Aaagh! Stop! {b}Stop!{/b}"
    "He pulls the other arm free and drops it. Then a leg. Then the other. Sparks and burnt rags spray across the floor. Burntrap is still talking, still crying out, still alive."
    btr "I'll come back! I always... Please! Please!"
    "Nobody moves. Nobody speaks. Nobody stops it."
    "Bonnie tears the torso loose. Burntrap is just a head now, held up by the ears. The eyes are still burning, still moving."
    "Bonnie throws the pieces into the recharge station one at a time, the door still open. Then he walks to the console and puts his hand on the screen, the same open line I would have used."
    play sound "audio/shock.wav"
    "A relay clicks. Inside the station, a spark. Then a flame, blue at the edge, orange at the heart. It climbs the arms, the legs, the chest. Burntrap watches his own body burn."
    btr "No... no, no, no..."
    "Bonnie turns back, picks up the head, and looks at it for a moment. Then he tosses it into the flames."
    "The screaming goes on for a long time. Then it thins out. Then it stops."

label c7_bonnie_sigh:
    scene black
    with dissolve
    "Bonnie lets out a long breath. His shoulders drop, and for the first time he looks tired."
    "He turns to the others. They don't wait. They run up and hug him all at once, talking over each other."
    gfr "Bonnie! Where were you? Are you okay?"
    gch "We missed you so much! What happened to you?"
    mon "You're really here. You're really, really here."
    rox "I thought... I thought I'd never hear your voice again."
    "Bonnie laughs, softly, and holds on to them."
    "Then he looks over their shoulders, straight at me."
    gbo "Hey. Thank you. For all of it. You saved every one of us."
    "I don't know what to say first. So I say the thing that's true."
    "\"You're welcome. I'm just glad you're all okay.\""
    play sound "audio/check_alert.wav"
    scene white
    with Dissolve(1.5)
    "A blinding light pours in from the doorway."
    scene black
    with Dissolve(1.5)
    "The light dims. Four figures stand in the doorway, and I know every one of them."
    "Golden Freddy. The Puppet. Circus Baby. Lefty."
    gf "You did it. You finally took him down."
    pp "Not only him. You helped everyone, in every place you went."
    cb "I told you I'd be waiting. I just didn't know it'd be in a place like this."
    lf "Thank you. All of you."
    gfr "Wait. Who are you? Where did you all come from?"
    gf "The first pizzeria. I was in the security office, the most broken of all of them. [guard_name] fixed me, one part at a time, and I haven't forgotten it."
    pp "A second location, with a music box that was running down. [guard_name] wound it until I was safe, and I sent them thirty years ahead, knowing they would be needed."
    cb "Sister Location. I was a shell in the dark. [guard_name] repaired me, and I told them where to go next. A pizzeria. That's where Lefty is from."
    lf "The pizzeria. I was in the trash heap. [guard_name] pulled me out and stood in front of me when Scraptrap came."
    gch "You went through all that? For all of them?"
    "I don't know what to say. I just nod."
    "Then the four of them look at each other. Their eyes begin to glow, gold, white, red, and grey."
    play sound "audio/check_alert.wav"
    scene white
    with Dissolve(1.0)
    "The light wraps around all of us at once. The floor drops away."
    scene black
    with Dissolve(1.0)
    "When I can see again, I'm standing in the entrance of the Pizzaplex."
    "The lights are on. The floors shine. The arcade hums. Music is playing from somewhere. There are animatronics everywhere, and every one of them is whole."
    gfr "It's... all back. Everything. Everyone."
    gch "Look at the place! It looks like the day it opened!"
    mon "No cracks. No rust. Nothing broken."
    rox "I can see it. I can actually see it."
    gfr "Thank you. All of you. You gave us our home back."
    "The four of them smile. Nobody says anything else. They don't need to."
    gf "One more thing. You're free to travel between every location now, straight from the entrance. Go wherever you like."
    pp "Think of it as a prize. See the work you did, and look around. There are secrets in every place."
    cb "Take your time. Nobody is hunting you anymore."
    jump c7_finish


label c7_finish:
    scene black
    with dissolve
    $ persistent.endings.add("ch7_sinkhole")
    $ persistent.endings.add("ch7_burntrap")
    $ persistent.chapter_unlocked = max(persistent.chapter_unlocked, 7)
    $ persistent.endings.add("game_complete")
    $ _ending = c7_ending_kind()
    $ persistent.endings.add("ch7_" + _ending)
    $ _note = "Burntrap is gone. The Pizzaplex is quiet."
    if _ending == "secret":
        $ _note = "Everyone came home."
        $ persistent.endings.add("ch7_explore")
    show text "{size=80}{b}THE END{/b}{/size}\n{size=40}[_ending!u] ENDING{/size}\n{size=32}[_note]{/size}" at truecenter
    with dissolve
    if _ending == "secret":
        menu:
            "Continue":
                hide text
                jump c7_explore
    else:
        pause
    hide text
    call show_credits
    return


## ---------------------------------------------------------------- explore
## Each location has five finds: three lore drops and two prizes, plus hidden notes (hidden_notes.rpy). They are cross-checked
## against the FNAF wiki. Anything that is only a fan theory carries the theory tag.
default persistent.explore_found = set()

init python:
    L, P = "Lore drop", "Prize"
    EXPLORE = [
        ("ch1", "Freddy Fazbear's Pizza (Chapter 1)",
         "The old pizzeria is spotless. The stage is lit, the office door is open, and the tapes on the answering machine are still there. Nothing is waiting for me.",
         [("ch1_tapes", "The answering machine", L, "Phone Guy's Tapes",
           "Each night, the Phone Guy leaves a recorded message. He says the animatronics are allowed to wander at night so their servos don't lock up. He also warns that if one finds a person after hours, it may take them for an endoskeleton without a suit and try to stuff them into one."),
          ("ch1_bite", "The wall by the stage", L, "The Bite of '87",
           "The Phone Guy mentions the Bite of '87 as an incident where an animatronic bit a customer, and the victim lost their frontal lobe. He says it's amazing how much you can live without. The game never says which animatronic did it."),
          ("ch1_golden", "The office hallway", L, "Golden Freddy",
           "Golden Freddy has no night of his own. A poster that reads 'It's Me' can flash on screen, and he can appear slumped in the office. The game never explains who he is."),
          ("ch1_cupcake", "The show stage", P, "Mr. Cupcake",
           "The little cupcake that sits on Chica's tray. It has two eyes and a candle, and it watches you from the stage."),
          ("ch1_hook", "Pirate Cove", P, "Foxy's Hook",
           "A hook from Pirate Cove, where Foxy waits behind the curtain. In the game, he runs down the hall if the camera stays off him too long.")]),
        ("ch2", "The New Location (Chapter 2)",
         "The Toys and the Withered ones share a table. The music box plays on the shelf in the Prize Corner, and nobody needs to wind it.",
         [("ch2_toys", "The main stage", L, "The Toy Animatronics",
           "The Toy animatronics were built with facial recognition linked to a criminal database, so they could spot people who might be dangerous to children. The Phone Guy says they use sound to find the person in the office. The older Withered animatronics were left in Parts and Service for spare parts."),
          ("ch2_mangle", "Kid's Cove", L, "The Mangle",
           "The Phone Guy says the staff redesigned Foxy to be more kid-friendly and put him in Kid's Cove. Kids tore the animatronic apart so often that the staff stopped repairing it each shift and left it as a take-apart, put-back-together attraction. The employees call it The Mangle."),
          ("ch2_music", "The Prize Corner", L, "The Music Box",
           "In the Prize Corner, a music box winds down over the night. The Phone Guy warns that the Puppet, the animatronic in the box, comes out if the music stops. Wind it when you can."),
          ("ch2_mask", "The office", P, "Freddy Fazbear Head",
           "The empty Freddy head mask from the office. The Phone Guy says the animatronics may mistake the guard for one of their own while it's on."),
          ("ch2_flash", "The vent hallway", P, "Flashlight",
           "The guard's flashlight. It works well in the hallway, and it doesn't work on some of them.")]),
        ("ch3", "Fazbear's Fright (Chapter 3)",
         "The attraction is quiet. Everything on display is repaired, and the spooky signs are gone.",
         [("ch3_fright", "The attraction entrance", L, "Fazbear's Fright",
           "Fazbear's Fright: The Horror Attraction is a haunted-house-style attraction built from salvaged items from older locations."),
          ("ch3_spring", "The main hall", L, "Springtrap",
           "Springtrap is a Spring Bonnie suit, damaged and decayed. It is the only animatronic in the game that moves on its own and attacks the guard. The game's minigames suggest that there is a person inside it."),
          ("ch3_phantom", "The vent hallway", L, "Phantom Animatronics",
           "The phantoms are hallucinations seen in the monitor, the office, and the vents. They can briefly disable the guard's equipment."),
          ("ch3_ticket", "The ticket booth", P, "Attraction Ticket",
           "A ticket stub for Fazbear's Fright: The Horror Attraction."),
          ("ch3_cart", "The arcade corner", P, "Arcade Cartridge",
           "A cartridge for the retro-style minigames hidden in the game. They show the story of the children and the man in purple.")]),
        ("ch4", "The Nightmare (Chapter 4)",
         "The bedroom is just a bedroom. The closet is empty, and the lights are on.",
         [("ch4_bite", "The living room", L, "The Bite of '83",
           "In the last minigame, a child is carried to Fredbear's Family Diner by his older brother and his friends. One of them holds a Foxy mask. The Fredbear suit bites down on the child's head. This is widely understood as the Bite of '83."),
          ("ch4_nightmare", "The closet", L, "The Nightmare Animatronics",
           "The nightmare animatronics are larger, scarier versions of the earlier ones. The guard has to listen for breathing at the doors, check the closet, and use the flashlight. The small Freddles pile up on the bed."),
          ("ch4_plush", "The hallway", L, "Plushtrap",
           "In the 'Fun with Plushtrap' minigame, Plushtrap starts in a chair at the end of a dark corridor and moves toward the player. A flashlight sends him back. If you shine it when he stops on the X, you win and get a two-hour bonus for the next night."),
          ("ch4_plushie", "The bed", P, "Fredbear Plush",
           "The Fredbear plush, the child's toy. In the game, it seems to talk to him."),
          ("ch4_mask", "The bedroom floor", P, "Foxy Mask",
           "A Foxy mask, like the one the older brother wears. It's the mask used in the minigame to scare the child.")]),
        ("ch5", "Sister Location (Chapter 5)",
         "The elevator is working. The Circus Gallery is lit, and the stage is set. Somebody has left a cupcake on the counter.",
         [("ch5_baby", "The Circus Gallery", L, "Circus Baby",
           "Circus Baby is the star of Circus Baby's Entertainment and Rental. The player first hears her through a speaker in the elevator, where she asks them to go to the Scooping Room."),
          ("ch5_handunit", "The elevator", L, "HandUnit",
           "HandUnit, written HAN'DUNIT, guides the player through Sister Location with a casual, joking tone. He calls the player 'Eggs Benedict'."),
          ("ch5_scoop", "The Scooping Room", L, "The Scooping Room",
           "The Scooping Room is where an animatronic's endoskeleton is removed, a process called scooping. In the game, it is the final location, where the player lures Ennard into the machine."),
          ("ch5_bidybab", "The prize shelf", P, "Bidybab",
           "A small Bidybab doll. In the game, Bidybabs are the little animatronics that crawl around the vents."),
          ("ch5_bonbon", "The Funtime Freddy stage", P, "Bon-Bon",
           "Bon-Bon, the blue hand puppet that lives inside Funtime Freddy. In the game, Bon-Bon talks and hides in the room.")]),
        ("ch6", "Freddy Fazbear's Pizzeria (Chapter 6)",
         "The little pizzeria is full of customers. The arcade is running. The trash gang is playing in the ball pit.",
         [("ch6_sim", "The manager's office", L, "Pizzeria Simulator",
           "In Freddy Fazbear's Pizzeria Simulator, the player builds a pizzeria by day and survives the night from an office with vents and a light. The player buys items to make money."),
          ("ch6_scraps", "The back alley", L, "The Salvages",
           "Between nights, the player salvages old animatronics from the back alley: Molten Freddy, Scrap Baby, and Lefty. In the Completion ending, Henry reveals that the pizzeria was a trap."),
          ("ch6_henry", "The vent room", L, "Henry's Plan",
           "In the Completion ending, Henry sets the pizzeria on fire with the animatronics inside. He says the souls have never found rest, and that he has gathered them all in one place so it can finally happen. Scraptrap, who is William Afton in the Springtrap suit's scrap form, has his own line in the game: if he kills you, he says he always comes back. It echoes the same line from Springtrap in the third game."),
          ("ch6_cert", "The manager's desk", P, "Certificate of Completion",
           "The certificate you get for finishing the game. It comes after the fire and the slideshow."),
          ("ch6_tape", "The cassette player", P, "Cassette Tape",
           "A cassette tape from Henry, the Cassette Man. His tapes walk the player through the early days of the job.")]),
        ("ch7", "The Mega Pizzaplex (Chapter 7)",
         "Daycare, Raceway, Bowl, Fazer Blast. Everything is open, and everything is bright.",
         [("ch7_plex", "The atrium", L, "The Mega Pizzaplex",
           "Freddy Fazbear's Mega Pizzaplex is the huge entertainment complex of Security Breach. It has a daycare, a raceway, a bowl, a Fazer Blast arcade, and more. It's run by Fazbear Entertainment."),
          ("ch7_glam", "The main stage", L, "The Glamrocks",
           "The Glamrocks are the Pizzaplex band: Glamrock Freddy, Glamrock Chica, Montgomery Gator, and Roxanne Wolf. A Glamrock Bonnie is implied to have been the band's original bassist, before Monty replaced him."),
          ("ch7_day", "The Daycare", L, "The Daycare Attendant",
           "The Daycare Attendant has two modes, Sun for the day and Moon for the night. Sun and Moon are the same animatronic. Eclipse is the third form, found in Security Breach: Ruin."),
          ("ch7_token", "The arcade", P, "Faz-Token",
           "A Faz-Token, the arcade token of the Pizzaplex."),
          ("ch7_flash", "Gregory's locker", P, "Flashlight",
           "A flashlight. Gregory uses one in Security Breach when he moves through dark parts of the building.")]),
    ]

    def explore_total():
        return sum(len(e[3]) for e in EXPLORE)

    def explore_count(key=None):
        n = 0
        for e in EXPLORE:
            if key is None or e[0] == key:
                n += len([i for i in e[3] if i[0] in persistent.explore_found])
        return n


screen explore_inventory():
    tag menu
    default sel = None
    $ _chs = [(None, "All")] + [(e[0], "Ch %s" % e[0][2:]) for e in EXPLORE]
    use game_menu(_("Inventory")):
        vbox:
            spacing 14
            text "[explore_count()] of [explore_total()] found" size 34 color "#eeeeee"
            hbox:
                spacing 10
                for _k, _n in _chs:
                    textbutton _n action SetScreenVariable("sel", _k) text_size 28 selected (sel == _k)
            viewport:
                xsize 1500
                ysize 640
                scrollbars "vertical"
                mousewheel True
                vbox:
                    spacing 10
                    for e in EXPLORE:
                        if sel is None or sel == e[0]:
                            for it in e[3]:
                                $ got = it[0] in persistent.explore_found
                                vbox:
                                    spacing 2
                                    if got:
                                        text "[it[3]]  ([it[2]])" size 30 bold True color "#eeeeee"
                                        text it[4] size 24 color "#aaaaaa" xsize 1400
                                    else:
                                        text "?" size 30 bold True color "#555555"


label c7_explore:
    scene black
    with dissolve
    "I'm standing at the entrance, with every location open in front of me. Everything is bright, whole and quiet."
    label c7_explore_menu:
    python:
        _items = [("%s  (%d/%d)" % (e[1], explore_count(e[0]), len(e[3])), e[0]) for e in EXPLORE]
        _items += [("Open inventory  (%d/%d)" % (explore_count(), explore_total()), "inv"), ("That's enough for now", None)]
        _loc = renpy.display_menu(_items)
    if _loc == "inv":
        call screen explore_inventory
        jump c7_explore_menu
    if _loc is None:
        jump c7_explore_leave
    python:
        _e = [e for e in EXPLORE if e[0] == _loc][0]
        renpy.say(None, _e[2])
    label c7_explore_spots:
    python:
        ## hidden notes only show once found. "Search carefully" turns up the next one.
        _hid = [i for i in _e[3] if i[2] == "Hidden note" and i[0] not in persistent.explore_found]
        _items = [("%s%s" % (i[1], "  (found)" if i[0] in persistent.explore_found else ""), i[0]) for i in _e[3] if i[2] != "Hidden note" or i[0] in persistent.explore_found]
        if _hid:
            _items += [("Search carefully  (%d hidden left)" % len(_hid), "__search")]
        _items += [("Go back to the entrance", None)]
        _pick = renpy.display_menu(_items)
        if _pick == "__search":
            _pick = _hid[0][0]
    if _pick is None:
        jump c7_explore_menu
    python:
        _it = [i for i in _e[3] if i[0] == _pick][0]
        _new = _pick not in persistent.explore_found
        persistent.explore_found.add(_pick)
        if _new:
            renpy.say(None, "I look around the %s. Found: %s (%s)." % (_it[1].lower(), _it[3], _it[2]))
        renpy.say(None, _it[4])
        if _new and explore_count() == explore_total():
            renpy.say(None, "That was the last one. Everything is found.")
    jump c7_explore_spots

label c7_explore_leave:
    "I walk back to the entrance. The helpers wave, and the others wave with them. The doors slide shut behind me."
    call show_credits
    return


label c7_secret_ending:
    ## Bonnie's secret ending. Not built yet. Restoring Bonnie is the trigger.
    $ persistent.endings.add("ch7_secret_pending")
    return


label c7_bot_done:
    $ open("/tmp/devlog.txt", "a").write("c7 done rep=%s bag=%s unlocked=%s eclipse=%s moon=%s picks=%s\n" % (c7_rep, c7_bag, c7_unlocked, c7_eclipse, c7_moon_lvl, _c7_picks))
    return
