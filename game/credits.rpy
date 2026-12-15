## Rolling credits. Add real credits by editing CREDITS below.
## Each section is (heading, [names or lines]). An empty list shows the placeholder line.
## When artists join, put them in "Art" (and e.g. "Music", "Voices") and they roll with the rest.

init python:
    CREDITS = [
        ("FIVE NIGHTS: REPAIR SHIFT", ["A fan-made visual novel"]),
        ("Game Design and Story", ["ChasePlank"]),
        ("Programming", ["ChasePlank"]),
        ("Original Characters and Designs", ["Scott Cawthon", "Five Nights at Freddy's series", "",
                                             "Steel Wool Studios", "Help Wanted, Security Breach and Ruin"]),
        ("Art", ["Some backgrounds are screenshots from the original games", "Everything else is placeholder art", "Artists will be credited here"]),
        ("Music and Sound", ["Some sounds are from the original games", "Everything else is placeholder"]),
        ("Voices", []),
        ("Special Thanks", ["Everyone who tested a night", "Everyone who survived Night 5"]),
        ("Made With", ["Ren'Py visual novel engine"]),
        ("Disclaimer", ["Five Nights at Freddy's, Security Breach and Ruin, and all their characters",
                        "belong to Scott Cawthon, Steel Wool Studios and their partners.",
                        "This is an unofficial, non-commercial fan game made for fun.",
                        "It is not affiliated with or endorsed by them."]),
        ("Thank you for playing", []),
    ]

    def credits_lines():
        out = []
        for head, names in CREDITS:
            out.append(("h", head))
            if not names:
                out.append(("n", "to be announced" if head not in ("Thank you for playing",) else ""))
            for n in names:
                out.append(("n", n))
            out.append(("s", ""))
        return out

    def credits_height():
        h = 0
        for kind, t in credits_lines():
            h += {"h": 110, "n": 56, "s": 120}[kind]
        return h

transform credits_scroll(total, h):
    ypos 1080
    linear total ypos -h

screen credits_roll():
    modal True
    zorder 300
    add Solid("#000000")
    $ _h = credits_height()
    $ _total = max(30.0, _h / 70.0)
    vbox:
        xalign 0.5
        xsize 1500
        at credits_scroll(_total, _h)
        for kind, t in credits_lines():
            if kind == "h":
                text t size 56 bold True color "#c8102e" xalign 0.5 text_align 0.5 yminimum 110
            elif kind == "n":
                text t size 36 color "#e8e8e8" xalign 0.5 text_align 0.5 yminimum 56
            else:
                null height 120
    timer _total + 1.0 action Return(True)
    textbutton "Skip" action Return(True) align (0.98, 0.97) text_size 34 text_color "#888888"

label show_credits:
    stop music fadeout 1.5
    $ quick_menu = False
    $ _x = renpy.call_screen("credits_roll") if not (config.developer and getattr(store, "_autohit", False)) else None
    $ quick_menu = True
    return


label credits_only:
    call show_credits
    return
