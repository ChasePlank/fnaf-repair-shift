## =============================================================================
## Chapter 8 - Security Breach (the final chapter)
## Freddy's memory of the night Gregory was locked in the Pizzaplex.
## You stand where Gregory stood. Hide from the band, repair Freddy at the safe
## rooms, and get through to six in the morning. A failed repair is death, and
## so is a wrong hiding choice (the screen offers a retry for those).
## Art: the Glamrock sprites in images/gl are supplied renders (see docs/ASSET_SOURCES.md).
## =============================================================================

define gr = Character("Gregory", color="#7ad0ff")
define vne = Character("Vanessa", color="#ff8fc0")
define vny = Character("Vanny", color="#ff4fa0", what_prefix="{b}", what_suffix="{/b}")
define glt = Character("Glitchtrap", color="#8cff3c", what_prefix="{b}", what_suffix="{/b}")

image gfreddy idle = "images/gl/freddy_idle.png"
image gfreddy warm = "images/gl/freddy_warm.png"
image gfreddy wry = "images/gl/freddy_wry.png"
image gfreddy scare = "images/gl/freddy_scare.png"
image gmonty neutral = "images/gl/monty_neutral.png"
image gmonty quiet = "images/gl/monty_quiet.png"
image gmonty still = "images/gl/monty_still.png"
image gmonty tired = "images/gl/monty_tired.png"
image groxy cold = "images/gl/roxy_cold.png"
image groxy flat = "images/gl/roxy_flat.png"
image groxy happy = "images/gl/roxy_happy.png"
image groxy smirk = "images/gl/roxy_smirk.png"
image groxy warm = "images/gl/roxy_warm.png"
image gchica flat = "images/gl/chica_flat.png"
image glitchfx = Solid("#2aff0030")
image moondark = Solid("#0a0a3acc")

default c8_trusted = False
default c8_who = ""
default c8_line = ""
default c8_retry = "chapter8_start"

init python:
    C8_SCARE = {"Chica": "gchica flat", "Roxy": "groxy cold", "Monty": "gmonty neutral", "Freddy": "gfreddy scare"}

    def c8_ending_kind():
        ## good: you saw through Vanessa, and Chapter 7 ended well. neutral: anything else.
        e = persistent.endings or set()
        if (not store.c8_trusted) and ("ch7_good" in e or "ch7_secret" in e):
            return "good"
        return "neutral"


label c8_card(t, sub=""):
    scene black
    with dissolve
    show text "{size=70}{b}[t]{/b}{/size}\n{size=36}[sub]{/size}" at truecenter
    with dissolve
    pause 1.6
    hide text
    with dissolve
    return


## repair step: a failure is a bad ending, no retry
label c8_repair(part, hits=1, speed=1.0, zone=55):
    $ quick_menu = False
    play sound "audio/check_alert.wav"
    $ _sc = renpy.call_screen("skill_check", who="Freddy", part=part, hits=hits, speed=speed, zone=zone, reverse=False, title=None)
    $ quick_menu = True
    if config.developer and getattr(store, "_autohit", False):
        $ open("/tmp/devlog.txt", "a").write("c8 %s %s\n" % (part, _sc))
        $ config.skipping = "fast"
    if _sc == "fail":
        $ renpy.pop_call()
        jump c8_repair_fail
    play sound "audio/chime.wav"
    return _sc

label c8_repair_fail:
    window hide
    stop music
    play sound "audio/sb_jumpscare.mp3"
    scene black
    show redflash at flicker
    pause 1.0
    scene black
    with Dissolve(0.6)
    $ persistent.endings.add("ch8_bad")
    $ renpy.call_screen("ruin_death", "BAD ENDING: your hands slipped.", "Freddy's repair failed, and there was nobody to carry me. Load a previous save.", False)
    return

## a wrong hiding choice: the screen offers a retry of that area
label c8_caught:
    $ quick_menu = True
    window hide
    stop music
    play sound "audio/sb_jumpscare.mp3"
    scene black
    show redflash at flicker
    python:
        _img = C8_SCARE.get(c8_who)
        if _img:
            renpy.show(_img, at_list=[jumpscare_in])
    pause 1.2
    scene black
    with Dissolve(0.6)
    $ renpy.call_screen("ruin_death", "%s got you." % c8_who, c8_line, True)
    jump expression c8_retry


## ------------------------------------------------------------------ start
label chapter8_start:
    stop music fadeout 1.0
    $ reset_chapter_state(8)
    $ quick_menu = True
    $ c8_trusted = False
    scene black
    with dissolve
    show text "{size=70}{b}CHAPTER 8{/b}{/size}\n{size=44}Security Breach{/size}\n{size=28}The final chapter{/size}" at truecenter
    with dissolve
    pause 2.4
    hide text
    with dissolve
    play music "audio/ambience.wav" fadein 2.0 volume 0.4
    scene bg dining
    with dissolve
    "The Pizzaplex is whole again. Music, lights, kids' drawings on the walls. Glamrock Freddy is waiting for me by the stage."
    show gfreddy wry at sprite_pos(0.5)
    with dissolve
    gfr "[guard_name]. Before you go, there is one more thing."
    gfr "I keep a memory file that nobody has seen. Not Chica, not Monty, not Roxy. It's the night I met Gregory."
    gfr "You've put every one of us back together. I think you've earned the whole story."
    label c8_frame_menu:
    menu:
        "Plug into Freddy's memory drive.":
            pass
        "Not yet.":
            gfr "Take your time. I've waited this long."
            jump c8_frame_menu
    show gfreddy warm
    gfr "Thank you. It's not a pleasant night. But it's the one that made me who I am."
    play sound "audio/static.mp3"
    scene black
    with Dissolve(1.0)
    "Static. Then colour. I'm not in the lobby any more. I'm lower to the ground, and my hands are small."
    "This is Gregory's night. For the length of it, I'm standing where he stood."
    jump c8_daycare


## ------------------------------------------------------------------ 1. the daycare
label c8_daycare:
    call c8_card("12:03 AM", "Superstar Daycare") from _c8_c1
    play music "audio/musicbox.wav" fadein 1.5 volume 0.35
    scene bg kidscove
    with dissolve
    "The Pizzaplex closed at midnight. I hid in the daycare slide until the last staff member left, and then the doors locked."
    "There's no way out. I know, because I tried every door."
    gr "Hello? Is anyone here?"
    "A voice answers from the dark, bright and cheerful."
    sn "Hello, friend! You're a little late for the daycare. But I never close!"
    "A tall figure in sun rays lowers from the ceiling and hangs there, grinning at me. Sun. The Daycare Attendant."
    sn "Playtime! Story time! Snack time! And... later, nap time."
    gr "Nap time?"
    sn "When the lights go out, friend, I go to sleep. And Moon wakes up. Moon only plays in the dark. He does not play nicely."
    "Somewhere above me a switch clicks. The lights fade out, one panel at a time."
    play sound "audio/power_off.mp3"
    scene black
    show moondark
    with Dissolve(0.8)
    mn "Nap time."
    "A different voice. Lower. Slower. Two blue eyes open in the ceiling and turn toward me."
    label c8_daycare_pick:
    scene bg kidscove
    show moondark
    menu:
        "Stay still under the slide and hold my breath.":
            $ c8_who = "Moon"
            $ c8_line = "Moon plays in the dark. Waiting under a slide is waiting to be found."
            $ c8_retry = "c8_daycare_pick"
            jump c8_caught
        "Run for the panel by the door and slam the lights on.":
            pass
        "Dive into the ball pit.":
            $ c8_who = "Moon"
            $ c8_line = "Balls don't muffle a heartbeat. Moon only plays in the dark. Make it light."
            $ c8_retry = "c8_daycare_pick"
            jump c8_caught
    play sound "audio/running.mp3"
    "I run. The floor is soft and my feet slap on the mats. Something drops behind me. Claws on the ceiling rail."
    play sound "audio/light.mp3"
    scene bg kidscove
    with Dissolve(0.15)
    "The lights snap on. Moon freezes mid-air, arms outstretched, and slowly folds up like a toy that has run out of battery."
    sn "Oh! You found the switch. Clever friend!"
    sn "Moon is a little grumpy. But he can't catch you in the light. Go on, there's a big bear in the lobby who's been waiting for someone like you."
    "I don't wait for her to change her mind."
    jump c8_freddy


## ------------------------------------------------------------------ 2. freddy's chest
label c8_freddy:
    call c8_card("12:41 AM", "Freddy Fazbear's Mega Pizzaplex") from _c8_c2
    scene bg stage
    with dissolve
    "The lobby is empty. A single spotlight on the stage. In its circle: a bear in a top hat, sitting on a recharge pad with his head down."
    gr "Hello?"
    show gfreddy idle at sprite_pos(0.5)
    with dissolve
    gfr "Gregory. I thought you'd gone home with the others. Didn't you get my message?"
    gr "I got locked in. And there's a moon in the daycare that wants to eat me."
    gfr "Moon. Of course. And the building is locked down for the night. Everything is running on emergency code."
    gfr "Something is wrong with the Pizzaplex. The others aren't acting like themselves. Chica. Monty. Roxy. They hunt anything that moves."
    gfr "I'm your security guard tonight. I don't have much time before they find us. But there's a problem."
    gfr "My chest latch is stuck. There's a cavity inside me. If I can open it, you can ride in there and I can carry you."
    gfr "The tools are in Parts and Service. Could you...?"
    show gfreddy warm
    gr "Okay. Show me."
    scene bg parts
    with dissolve
    play sound "audio/fan.mp3" volume 0.5
    "Parts and Service. A bulb buzzes. Freddy sits on the table, and I climb up next to him with a screwdriver that's too big for my hand."
    call c8_repair("CHEST LATCH", 1, 1.0, 62) from _c8_r1
    play sound "audio/servo.wav"
    show gfreddy idle at sprite_pos(0.5)
    "The latch gives. The chest plate swings open, and there's a small, padded space inside, just big enough for me."
    gfr "Perfect. Climb in. Stay quiet, and I'll do the running."
    "I climb in. It smells of oil and warm metal. Freddy's chest plate closes with a click, and through a narrow gap in his eyes I see the world as he does."
    jump c8_chica


## ------------------------------------------------------------------ 3. chica
label c8_chica:
    call c8_card("1:58 AM", "Chica's Bakery") from _c8_c3
    play music "audio/ambience.wav" fadein 1.0 volume 0.4
    scene bg kitchen
    with dissolve
    "Freddy carries me through the kitchen, the only way to the east side. Ovens, mixers, cold storage. And something large circling in the dark, with a voice box that repeats the same word."
    show gchica flat at sprite_pos(0.8)
    with dissolve
    gch "Cheese. Cheese. Cheese."
    play sound "audio/pots.mp3"
    gfr "Chica follows smell, not sight. She's tracking the pizza on your sleeve, Gregory. We have to hide you from her nose."
    label c8_chica_pick:
    scene bg kitchen
    show gchica flat at sprite_pos(0.8)
    menu:
        "Hide in an oven. It's dark.":
            $ c8_who = "Chica"
            $ c8_line = "She follows smell. A warm oven smells like dinner."
            $ c8_retry = "c8_chica_pick"
            jump c8_caught
        "Freddy walks into the walk-in freezer and we wait for her to pass.":
            pass
        "Sprint out through the dining room.":
            $ c8_who = "Chica"
            $ c8_line = "She can hear running as well as she can smell. Hide, don't run."
            $ c8_retry = "c8_chica_pick"
            jump c8_caught
    play sound "audio/door.mp3"
    "Freddy pulls the heavy door shut behind us. The cold bites through the chest plate. Everything smells of frost and metal."
    "On the other side, Chica's feet slow. Stop. She sniffs, and moves on, muttering about cheese."
    gfr "The cold covers the scent. That was a good call, Gregory. We'll come out in one minute."
    hide gchica
    jump c8_roxy


## ------------------------------------------------------------------ 4. roxy
label c8_roxy:
    call c8_card("3:07 AM", "Roxy Raceway") from _c8_c4
    scene bg stage
    with dissolve
    "The raceway is quiet. The karts sit in a line on the track. Painted on the wall in letters taller than me: NOBODY LIKES A LOSER."
    show groxy cold at sprite_pos(0.75)
    with dissolve
    rox "Sh. I heard that."
    gfr "Roxy can't see in the dark. Her eyes are damaged. She listens. Every sound she hears, she goes to."
    gfr "If she hears you, it's over. Think."
    label c8_roxy_pick:
    scene bg stage
    show groxy cold at sprite_pos(0.75)
    menu:
        "Whisper to Freddy to run for the exit.":
            $ c8_who = "Roxy"
            $ c8_line = "Roxy hears whispers. She hears footsteps. She doesn't need eyes."
            $ c8_retry = "c8_roxy_pick"
            jump c8_caught
        "Throw a kart horn across the track, far from us.":
            pass
        "Stay perfectly still, right where we are.":
            $ c8_who = "Roxy"
            $ c8_line = "She was already walking toward the sound of Freddy's servos. Stillness wasn't enough."
            $ c8_retry = "c8_roxy_pick"
            jump c8_caught
    play sound "audio/moving.mp3"
    "I toss the horn out of Freddy's chest hatch. It clatters off a kart on the far side of the track, and the horn blares."
    show groxy smirk
    rox "There you are."
    "Roxy's head snaps toward the noise. She runs, long strides, claws on the track, away from us. Freddy slips out the opposite side."
    hide groxy
    gfr "Quick thinking. Hold on, I'm taking a hit from the vibration. I need another repair before we go further. There's a safe room ahead."
    scene bg parts
    with dissolve
    play sound "audio/fan.mp3" volume 0.5
    "A blue-lit room. Freddy sits down on the maintenance bench, and I climb out with my screwdriver."
    call c8_repair("WIRING", 2, 1.0, 58) from _c8_r2
    "A bundle of wires goes back into his arm. His fingers close and open. He smiles."
    show gfreddy warm at sprite_pos(0.5)
    gfr "Better. Thank you, Gregory. I'd be stuck without you."
    jump c8_monty


## ------------------------------------------------------------------ 5. monty
label c8_monty:
    call c8_card("4:12 AM", "Monty's Gator Golf") from _c8_c5
    scene bg fright_arcade
    with dissolve
    "The golf course. Neon in the dark, a windmill, a plastic pond that bubbles. The floor is carpet, and I can hear something dragging across it."
    show gmonty neutral at sprite_pos(0.8)
    with dissolve
    mon "Heh. Little guard. Little bear. I'm gonna eat you both."
    gfr "Monty's claws scrape the carpet when he walks. When the scraping stops, it means he's looking. Listen. Then move."
    "I listen. Scrape. Scrape. Scrape. Then silence. Close."
    label c8_monty_pick:
    scene bg fright_arcade
    show gmonty neutral at sprite_pos(0.8)
    menu:
        "Run now, while he's quiet.":
            $ c8_who = "Monty"
            $ c8_line = "Silence means he's looking at you. It's the worst time to run."
            $ c8_retry = "c8_monty_pick"
            jump c8_caught
        "Freeze until the scraping starts again, then follow it from behind the windmill.":
            pass
        "Hide inside the plastic pond.":
            $ c8_who = "Monty"
            $ c8_line = "It's his pond. He's a gator. Think again."
            $ c8_retry = "c8_monty_pick"
            jump c8_caught
    "Freddy goes still. The silence lasts a long time. Then, slowly, the scraping begins again, moving away to our left."
    "We slip along behind the windmill's blades, step by step, matching the sound. Monty swings his head around twice, jaws open. He never finds us."
    show gmonty tired
    mon "Come back... I only want to... talk."
    hide gmonty
    gfr "Past the golf course is the security office. Vanessa should be there."
    gfr "She's the only staff left in the building. She might help us get out."
    jump c8_vanessa


## ------------------------------------------------------------------ 6. vanessa
label c8_vanessa:
    call c8_card("5:03 AM", "Security Desk") from _c8_c6
    stop music fadeout 1.0
    scene bg office
    with dissolve
    play sound "audio/typing.mp3"
    "A small office. Monitors showing every room we've crossed. A woman sits at the desk with her back to us, typing."
    vne "Gregory? Oh, thank goodness. I've been watching you on the cameras all night. I'm Vanessa, I work security here."
    vne "I can get you out. The main doors only open from my terminal. But I need your Fazwatch to authorise the release."
    "Her voice is warm. The monitors behind her show the daycare, the kitchen, the raceway. Every one of the rooms we crossed. Every time, a few seconds before we arrived, the lights flickered. Doors unlocked."
    "She was never watching us. She was watching where we were going."
    label c8_vanessa_pick:
    menu:
        "Give her the Fazwatch. She's the only adult here.":
            $ c8_trusted = True
            "She takes it with both hands and a grateful smile, and slots it into the terminal. The door doesn't open. Every monitor in the room turns green."
            vne "Thank you, Gregory. That's all I needed."
        "Keep it. \"Why did the lights flicker before we got there?\"":
            $ c8_trusted = False
            "Her smile stays where it is, but her hands go still on the keys."
            vne "...What a clever boy. Yes. That was me."
    play sound "audio/static.mp3"
    show glitchfx at flicker
    "She stands up. She's holding a mask with long ears, the white bleached out of it. Green light crawls across the screen of every monitor."
    vne "I didn't want you to find out like this."
    "She puts the mask on."
    vny "{size=50}Now I'm Vanny.{/size}"
    glt "{b}Hello, Gregory.{/b}"
    gfr "Gregory. Hold on to something. We're going down."
    "Freddy turns and smashes through the glass wall of the office. Vanny's laugh follows us. Then the elevator door opens, and it's the only direction left."
    jump c8_pizzeria


## ------------------------------------------------------------------ 7. the old pizzeria
label c8_pizzeria:
    call c8_card("5:34 AM", "Below the Pizzaplex") from _c8_c7
    play music "audio/musicbox.wav" fadein 1.0 volume 0.4
    scene bg fright_hall
    show glitchfx
    with dissolve
    "The elevator takes us to the sublevels. A hall of old green carpet and dust. And past it, a doorway to the first pizzeria, the one that was supposed to have been torn down."
    "Cables run along the floor. All of them lead into a figure in the middle of the old dining room, a burnt-orange shape sitting very still. Glitchtrap."
    glt "{b}Everyone I ever hurt is still down here, Gregory. And every light in the Pizzaplex runs through me.{/b}"
    gfr "He's using the building to push his code into us. Into the band. Into me. If I go down now, you're alone."
    gfr "I need to reboot. A full one, and it'll hurt. Can you do it?"
    show gfreddy idle at sprite_pos(0.3)
    gr "I'll do it."
    "I climb out onto a pile of old tables. Freddy kneels, and I open the panel on the back of his neck. Green static runs along every wire."
    call c8_repair("REBOOT", 2, 1.15, 52) from _c8_r3
    play sound "audio/servo.wav"
    show gfreddy warm
    gfr "It's gone. He's out of my head. Now we make sure he stays out."
    "On the wall, behind a safety cage, a red lever with a sign: EMERGENCY FUEL FLUSH. FOR FIRE SUPPRESSION ONLY. Next to it, a row of old pizzeria candles."
    gr "What does a fuel flush do?"
    gfr "It floods the lines with gas. A spark, and everything down here burns."
    gr "Everything?"
    gfr "Him. His cables. The Pizzaplex code he's using. The first pizzeria, and everything in it."
    "I look at the figure in the dining room. He's smiling at us. Waiting."
    menu:
        "Pull the lever.":
            pass
    play sound "audio/shock.wav"
    "I yank the lever with both hands. Valves hiss, somewhere behind the walls. The smell of gas floods the hall."
    gfr "Candle. Now!"
    "I throw one. It lands on the carpet and the whole floor goes up in a ring of fire."
    play sound "audio/rumble.wav"
    scene black
    show redflash at flicker
    glt "{size=60}NO.{/size}"
    "The scream climbs through every speaker in the building. Green light snaps off the cables, one by one. Then there's only fire."
    gfr "Climb in, Gregory. Now. I'll get us out."
    jump c8_dawn


## ------------------------------------------------------------------ 8. dawn
label c8_dawn:
    scene black
    with Dissolve(0.8)
    play sound "audio/running.mp3"
    "Freddy runs. I can feel every step through the metal. Smoke, heat, the roar of the fire, an alarm that doesn't stop."
    "Up the stairs. Past a wall of flame. The lift. The lobby."
    play sound "audio/6am.mp3"
    show text "{size=110}{b}6:00 AM{/b}{/size}" at truecenter
    with dissolve
    pause 2.4
    hide text
    scene bg dining
    with dissolve
    "The lobby is dark and still. Fire alarms sound far below. For one moment, it feels like we've made it."
    gfr "We're out. The doors will open at six. Gregory, you can go home."
    gr "You did it, Freddy."
    gfr "We did it."
    play sound "audio/rumble.wav"
    "Then the floor shakes."
    scene black
    with hpunch
    "A deep sound, from far under the Pizzaplex. The windows crack. The ceiling lights swing. A second tremor, and a third."
    gfr "An earthquake. Hold on to me!"
    "Cracks race across the lobby tiles. The big stage tilts. A section of floor goes dark and falls away, and Freddy's chest plate rattles as we fall with it."
    "Down through the dark. Down, past the stage, past the daycare. The sound of metal and glass and Freddy's voice saying my name."
    gfr "Gregory! Gregory, I have you. I have..."
    scene black
    with Dissolve(1.5)
    "Then the memory stops."
    jump c8_back


## ------------------------------------------------------------------ the present
label c8_back:
    stop music fadeout 1.0
    scene bg dining
    with Dissolve(1.0)
    show gfreddy wry at sprite_pos(0.5)
    "I'm in the lobby again. The Pizzaplex is whole. Freddy has his hands folded in his lap."
    gfr "That's where it ends. Every time I play it back. A floor opening, a boy's name, and then nothing. I spent a very long time looking for the rest."
    $ _end = c8_ending_kind()
    if _end == "good":
        show gfreddy warm
        gfr "But you found it. You fixed every one of us, and you saw through everyone who tried to use us."
        gfr "The Pizzaplex was the last place I thought I'd feel safe. And here I am. In the lobby, in the light, and in one piece."
        gfr "Thank you, [guard_name]. For every part you put back."
    else:
        gfr "I never found the end of it. Maybe nobody does."
        gfr "But you put every one of us back together, [guard_name]. That's more than I could do alone."
    "The others come through the doors one at a time. Chica with her flour-dusted apron. Roxy, her eyes bright and wide. Monty, not quite looking at anyone, a little embarrassed."
    "They stand beside Freddy, four of them, and the lights above the stage come up."
    jump c8_finish


label c8_finish:
    $ persistent.endings.add("ch8_" + c8_ending_kind())
    if c8_ending_kind() == "good":
        $ persistent.good_endings.add(8)
    $ persistent.chapter_unlocked = max(persistent.chapter_unlocked, 8)
    $ persistent.endings.add("game_complete")
    scene black
    with dissolve
    play sound "audio/chime.wav"
    $ _ek = c8_ending_kind()
    show text "{size=80}{b}THE END{/b}{/size}\n{size=40}[_ek!u] ENDING{/size}\n{size=32}Security Breach{/size}" at truecenter
    with dissolve
    if "ch7_explore" in persistent.endings:
        menu:
            "Continue":
                hide text
                jump c7_explore
    else:
        pause
    hide text
    call show_credits
    return
