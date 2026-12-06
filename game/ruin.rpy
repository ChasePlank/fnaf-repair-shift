## =============================================================================
## Chapter 7 engine: the ruined Pizzaplex. A small top-down stealth game.
## Walk (WASD / arrows / press-and-hold or tap on the floor), hide in the
## purple lockers, collect color-coded parts, read notes, and use the Parts &
## Service terminal in the blue safe room. Enemies never enter the safe room.
## All art is drawn from plain shapes, so it can be restyled later.
## =============================================================================

init -4 python:
    import math
    import pygame_sdl2 as pygame

    ## ---- BEGIN DATA (no renpy objects in here: tools check it outside the engine)
    RUIN_BORDER = [(0, 0, 1920, 60), (0, 1020, 1920, 60), (0, 0, 60, 1080), (1860, 0, 60, 1080)]
    RUIN_SAFE = (1650, 60, 210, 220)
    RUIN_TERM = (1755, 170)
    RUIN_EXIT = (60, 440, 60, 200)
    RUIN_START = (240, 540)
    RUIN_ALC = (1660, 420, 200, 300)          # the hidden pocket (a wall until it opens)
    RUIN_ALC_PART = (1760, 600)
    RING_A = [(220, 150), (1580, 150), (1580, 930), (220, 930)]
    RING_B = [(400, 300), (1480, 300), (1480, 780), (400, 780)]

    RUIN_COLORS = {"orange": "#ff8a1a", "yellow": "#ffe21a", "green": "#3fd04a", "purple": "#b45cff", "blue": "#3f8cff"}
    RUIN_OWNER = {"orange": "freddy", "yellow": "chica", "green": "monty", "purple": "roxy", "blue": "bonnie"}
    RUIN_NAMES = {"freddy": "Glamrock Freddy", "chica": "Glamrock Chica", "monty": "Monty", "roxy": "Roxy", "bonnie": "Glamrock Bonnie", "moon": "Moon"}
    RUIN_FOES = {
        "freddy": dict(col="#e07a1a", mode="sight"),
        "chica":  dict(col="#e8cc1a", mode="sight"),
        "monty":  dict(col="#3fa84a", mode="sight"),
        "roxy":   dict(col="#9a4fd8", mode="hear"),
        "moon":   dict(col="#3a3f9a", mode="both"),
    }
    ## index 0 = ruined, 1 = shattered. Speeds are pixels per second (the player moves at 250).
    RUIN_FORM = {
        "freddy": [dict(pat=100, chase=215, rad=300, fov=36), dict(pat=60, chase=130, rad=200, fov=40)],
        "chica":  [dict(pat=95,  chase=205, rad=290, fov=40), dict(pat=60, chase=125, rad=200, fov=42)],
        "monty":  [dict(pat=115, chase=232, rad=250, fov=55), dict(pat=70, chase=140, rad=180, fov=55)],
        "roxy":   [dict(pat=110, chase=225, rad=330, fov=0),  dict(pat=65, chase=140, rad=220, fov=0)],
    }
    RUIN_ORDER = ["atrium", "rockstar", "golf", "catwalk", "kitchen", "salon", "raceway", "bowl", "fazer"]   # guided story. The daycare is open from the start.
    RUIN_EARLY = ["atrium", "rockstar", "golf", "catwalk", "kitchen", "salon", "daycare"]    # rooms open before Monty's claws
    RUIN_ROOMS = {
        "atrium": dict(
            title='The Atrium', floor='#20202a', wall='#3a3a4c',
            blocks=[(560, 400, 150, 150), (1000, 520, 180, 170), (1250, 400, 110, 110)],
            hides=[(70, 700, 70, 110), (700, 62, 120, 66), (1400, 880, 120, 70)],
            lore=[('quake', 1290, 850), ('hostile', 1450, 740), ('stage', 1750, 920), ('malf', 610, 260), ('child', 1510, 190), ('gift', 540, 930), ('cds', 300, 210)],
            parts=[('atrium_1', 750, 900)],
            alc=('bl1', ),
            foes=[('freddy', 'A', 2, 1)]),
        "rockstar": dict(
            title='Rockstar Row', floor='#241c2c', wall='#54406a',
            blocks=[(480, 380, 100, 330), (760, 380, 100, 330), (1040, 380, 100, 330)],
            hides=[(70, 250, 70, 110), (1250, 940, 120, 70), (900, 62, 120, 66)],
            lore=[('rr_dir', 970, 700), ('rr_bonnie', 1460, 430), ('rr_chica', 1410, 140), ('rr_disc', 350, 720)],
            parts=[('rockstar_1', 1550, 240)],
            alc=('bl2', ),
            foes=[('freddy', 'A', 1, 1), ('monty', 'B', 0, -1)]),
        "golf": dict(
            title="Monty's Gator Golf", floor='#14281a', wall='#2f5a3a',
            blocks=[(540, 380, 120, 120), (900, 560, 130, 130), (1260, 380, 120, 120)],
            hides=[(70, 760, 70, 110), (800, 62, 120, 66), (1300, 880, 120, 70)],
            lore=[('claws', 790, 540), ('miss', 720, 790), ('g_poster', 310, 860), ('g_comic', 410, 650), ('g_tragedy', 1120, 220)],
            parts=[('golf_1', 180, 140), ('golf_2', 1100, 640)],
            alc=('bl3', ),
            foes=[('monty', 'A', 2, 1), ('roxy', 'B', 0, -1)]),
        "catwalk": dict(
            title='The Catwalks', floor='#1c2228', wall='#44505c',
            blocks=[(480, 400, 380, 60), (1000, 400, 400, 60), (600, 640, 700, 60)],
            hides=[(70, 250, 70, 110), (1100, 940, 120, 70), (1400, 200, 70, 110)],
            lore=[('cat_route', 1210, 230), ('cat_slick', 830, 570), ('cat_comic', 990, 150), ('cat_sunpin', 390, 150)],
            parts=[('catwalk_1', 1570, 380), ('catwalk_2', 620, 300)],
            alc=('bl4', ),
            foes=[('monty', 'A', 0, 1), ('chica', 'B', 2, -1)]),
        "kitchen": dict(
            title="Chica's Bakery", floor='#26261c', wall='#5a5a3a',
            blocks=[(520, 360, 300, 90), (1000, 360, 300, 90), (640, 620, 500, 90)],
            hides=[(70, 700, 70, 110), (1300, 880, 120, 70), (900, 62, 120, 66)],
            lore=[('fire', 1210, 630), ('chica', 430, 640), ('k_cupcake', 1680, 870), ('k_foxy', 390, 190), ('k_lunch', 160, 920), ('k_voice', 1120, 230)],
            parts=[('kitchen_1', 670, 880)],
            alc=('bl5', ),
            foes=[('chica', 'A', 2, 1), ('freddy', 'B', 0, -1)]),
        "salon": dict(
            title='Glamrock Salon', floor='#2a1c26', wall='#6a4a60',
            blocks=[(500, 380, 140, 140), (900, 380, 140, 140), (1240, 380, 140, 140), (700, 560, 140, 140)],
            hides=[(70, 250, 70, 110), (1250, 940, 120, 70), (1000, 62, 120, 66)],
            lore=[('salon1', 170, 900), ('salon2', 1080, 610), ('salon_plush', 460, 890), ('salon_sewer', 480, 630)],
            parts=[('salon_1', 1750, 840)],
            alc=('bl6', ),
            foes=[('roxy', 'A', 2, 1), ('freddy', 'B', 0, -1)]),
        "raceway": dict(
            title='Roxy Raceway', floor='#2a1e28', wall='#5a3a58',
            blocks=[(520, 420, 260, 90), (1020, 420, 260, 90), (760, 600, 400, 80)],
            hides=[(70, 250, 70, 110), (900, 940, 120, 70), (1400, 700, 70, 110)],
            lore=[('rox1', 640, 630), ('rox2', 1370, 910), ('rox_head', 260, 270), ('rox_gregory', 410, 180), ('rox_moon', 1450, 460), ('rox_baby', 890, 800)],
            parts=[('raceway_1', 580, 220), ('raceway_2', 1710, 920)],
            alc=('bl7', ),
            foes=[('roxy', 'A', 2, 1), ('chica', 'B', 0, -1)]),
        "bowl": dict(
            title='Bonnie Bowl', floor='#1a1d2e', wall='#3c4670',
            blocks=[(560, 380, 100, 300), (800, 380, 100, 300), (1040, 380, 100, 300)],
            hides=[(70, 250, 70, 110), (1250, 940, 120, 70), (1250, 62, 120, 66)],
            lore=[('under', 1280, 450), ('bowl_bots', 290, 190), ('bowl_ticket', 490, 710), ('bowl_gold', 980, 800), ('bowl_mask', 180, 740)],
            parts=[('bowl_1', 480, 230), ('bowl_2', 1530, 610)],
            signs=[(420, 880), (1180, 880), (1480, 300)],
            foes=[('freddy', 'A', 2, 1), ('monty', 'B', 0, -1)]),
        "fazer": dict(
            title='Fazer Blast', floor='#101c2a', wall='#2a5a7a',
            blocks=[(500, 400, 60, 280), (760, 400, 60, 280), (1020, 400, 60, 280), (1280, 400, 60, 280)],
            hides=[(70, 250, 70, 110), (1250, 940, 120, 70), (900, 62, 120, 66)],
            lore=[('fazer1', 250, 300), ('fazer2', 210, 770), ('fazer_lunch', 1110, 880), ('fazer_comic', 1520, 240), ('fazer_plush', 1460, 790)],
            parts=[('fazer_1', 1370, 160), ('fazer_2', 910, 320)],
            alc=('bl8', ),
            foes=[('freddy', 'A', 0, 1), ('chica', 'B', 2, -1)]),
        "daycare": dict(
            title="Superstar Daycare", floor="#2a1a3a", wall="#6a4a8a",
            blocks=[(780, 430, 360, 220), (500, 400, 100, 100), (1320, 560, 100, 100)],
            hides=[(70, 700, 70, 110), (1100, 940, 120, 70), (500, 62, 120, 66)],
            lore=[("sun", 330, 250), ("plush", 1250, 800), ("d_sunplush", 700, 860), ("d_pinata", 1400, 300)],
            parts=[("daycare_1", 300, 880), ("daycare_2", 1500, 620)],
            gens=[(300, 320), (1500, 860)],
            foes=[]),
    }
    ## the finale: the run-down pizzeria at the bottom of the Sinkhole
    RUIN_FINALE = dict(
        title="The Pit", floor="#1c1410", wall="#4a3a30",
        blocks=[(400, 300, 200, 100), (400, 680, 200, 100), (800, 300, 200, 100), (800, 680, 200, 100),
                (1280, 60, 60, 380), (1280, 640, 60, 380), (1520, 60, 40, 280), (1560, 300, 80, 40), (1760, 300, 100, 40)],
        hides=[], lore=[("pit1", 260, 340), ("pit2", 700, 540), ("pit3", 1000, 880), ("pit4", 1500, 560)],
        parts=[], foes=[],
        barrier=(1280, 440, 60, 200),      # rubble. Monty's claws tear it open.
        door=(1640, 300, 120, 40),         # the recharge room door. It opens when the fuse is in.
        fuse=(1500, 880),                  # hidden. Only Roxy's x-ray shows it.
        window=(1700, 220), capsule=(1760, 110),
        ## second half: the recharge hall is sealed (the rubble falls back) and Moon can hunt in it
        blocks2=[(1280, 60, 60, 380), (1280, 440, 60, 200), (1280, 640, 60, 380), (1560, 560, 120, 120)],
        hides2=[(1380, 880, 120, 70), (1750, 640, 70, 110), (1400, 70, 120, 66)],
        moon_ring=[(1400, 170), (1800, 170), (1800, 900), (1400, 900)])
    RUIN_COMPUTER = (1620, 140)          # the console in Burntrap's room (the second half of the finale)
    RUIN_BODY = ("body", 1730, 500)   # Bonnie's lore piece, in the Bowl pocket
    RUIN_PART_SLOTS = [p[0] for _r in RUIN_ROOMS.values() for p in _r["parts"]]
    RUIN_EARLY_SLOTS = [p[0] for _n in RUIN_EARLY for p in RUIN_ROOMS[_n]["parts"]]
    ## ---- END DATA

    def ruin_ring(name, start, step):
        pts = RING_A if name == "A" else RING_B
        n = len(pts)
        return [pts[(start + step * i) % n] for i in range(n)]

    def ruin_moon_form(lvl, gens=0):
        ## Moon gets faster and sharper after every repair. A generator makes him angrier.
        k = 1.0 + 0.12 * gens
        return dict(pat=int((115 + 3 * lvl) * k), chase=int(min(246, 188 + 8 * lvl) * k), rad=int(min(430, 270 + 14 * lvl)), fov=60)

    def ruin_part_color(slot):
        if slot.startswith("bl"):
            return "blue"
        return store.c7_partmap[slot]

    def ruin_need(key):
        ## parts needed for the next repair. Bonnie takes 4 per repair, everyone else 2.
        return 4 if key == "bonnie" else 2

    def ruin_can_repair(key):
        col = [c for c, o in RUIN_OWNER.items() if o == key][0]
        if store.c7_rep[key] >= 2:
            return False
        if key == "bonnie" and not store.c7_bonnie_found:
            return False
        return store.c7_bag[col] >= ruin_need(key)

    class RuinRoom(renpy.Displayable):
        W, H = 1920, 1080
        PH = 16
        FH = 22

        def __init__(self, room, **kw):
            super(RuinRoom, self).__init__(**kw)
            self.room = room
            self.fin = (room == "pit")
            self.d = RUIN_FINALE if self.fin else RUIN_ROOMS[room]
            self.fuse_t = 0.0
            self.p2 = self.fin and store.c7_fin_phase >= 2
            self.hides = (self.d["hides2"] if self.p2 else self.d["hides"])
            self.blocks = (self.d["blocks2"] if self.p2 else self.d["blocks"])
            self.px, self.py = RUIN_START
            if store.c7_pos and store.c7_pos_room == room:
                self.px, self.py = store.c7_pos
            store.c7_pos = None
            self.t = 0.0
            self.last_st = None
            self.result = None
            self.keys = set()
            self.goto = None
            self.drag = False
            self.hidden = False
            self.moving = False
            self.msg = ""
            self.msg_t = 0.0
            self.term_armed = False
            self.bot_t = 0.0
            self.bot_term = False
            self.texts = {}
            self.solids = {}
            self.foes = []
            for (key, ring, start, step) in self.d["foes"]:
                form = store.c7_rep[key]
                if form >= 2:
                    continue
                wps = ruin_ring(ring, start, step)
                self.foes.append(dict(key=key, form=form, x=float(wps[0][0]), y=float(wps[0][1]), wp=wps, wi=1,
                                      state="patrol", ang=0.0, notice=0.0, lost=0.0, last=None, search=0.0))
            self.flash_cd = 0.0
            self.flash_fx = 0.0
            self.chest_t = 0.0
            self.chest_cd = 0.0
            self.voice_cd = 0.0
            self.voice_fx = 0.0
            if (room == "daycare" or store.c7_moon_lvl > 0) and not store.c7_eclipse and not self.fin:
                lvl = max(1, store.c7_moon_lvl)
                if room == "daycare" and store.c7_moon_down:
                    self.foes.append(dict(key="moon", form=0, x=960.0, y=700.0, wp=[(960, 700)], wi=0, state="down",
                                          ang=-1.57, notice=0.0, lost=0.0, last=None, search=0.0, stun=0.0,
                                          prm=ruin_moon_form(lvl)))
                else:
                    wps = ruin_ring("B", 2, 1)
                    self.foes.append(dict(key="moon", form=0, x=float(wps[0][0]), y=float(wps[0][1]), wp=wps, wi=1,
                                          state="patrol", ang=0.0, notice=0.0, lost=0.0, last=None, search=0.0, stun=0.0,
                                          prm=ruin_moon_form(lvl, len(store.c7_gens) if room == "daycare" else 0)))
            if self.p2 and store.c7_fin_moon_t > 0:
                wps = list(self.d["moon_ring"])
                self.foes.append(dict(key="moon", form=0, x=float(wps[2][0]), y=float(wps[2][1]), wp=wps, wi=3,
                                      state="patrol", ang=0.0, notice=0.0, lost=0.0, last=None, search=0.0, stun=0.0,
                                      prm=ruin_moon_form(2)))
            self._bot = config.developer and getattr(store, "_c7_bot", False)
            self._nofoes = self._bot and not getattr(store, "_c7_bot_foes", False)

        ## ------------------------------------------------------------ helpers
        def _s(self, color):
            if color not in self.solids:
                self.solids[color] = Solid(color)
            return self.solids[color]

        def _rect(self, rv, color, x, y, w, h, st, at):
            if w <= 0 or h <= 0:
                return
            rv.blit(renpy.render(self._s(color), int(w), int(h), st, at), (int(x), int(y)))

        def _text(self, rv, s, size, color, x, y, st, at, center=True):
            k = (s, size, color)
            if k not in self.texts:
                self.texts[k] = Text(s, size=size, bold=True, color=color, outlines=[(2, "#000", 0, 0)])
            r = renpy.render(self.texts[k], self.W, 200, st, at)
            rv.blit(r, (int(x - r.width / 2) if center else int(x), int(y)))

        def _walls(self):
            w = list(RUIN_BORDER) + list(self.blocks)
            if self.fin and self.p2:
                return w
            if self.fin:
                if not store.c7_fin_broken:
                    w.append(self.d["barrier"])
                if not store.c7_fin_fuse:
                    w.append(self.d["door"])
                return w
            if not self._alc_open():
                if self.room == "bowl" or "alc" in self.d:
                    w.append(RUIN_ALC)
            return w

        def _alc_open(self):
            if self.room == "daycare":
                return True
            if self.room == "bowl":
                return store.c7_curtain
            return store.c7_bonnie_found

        def _hit(self, x, y, h, rects):
            for (rx, ry, rw, rh) in rects:
                if x + h > rx and x - h < rx + rw and y + h > ry and y - h < ry + rh:
                    return True
            return False

        def _los(self, x1, y1, x2, y2, walls):
            d = math.hypot(x2 - x1, y2 - y1)
            n = int(d / 24) + 1
            for i in range(1, n):
                x = x1 + (x2 - x1) * i / float(n)
                y = y1 + (y2 - y1) * i / float(n)
                for (rx, ry, rw, rh) in walls:
                    if rx <= x <= rx + rw and ry <= y <= ry + rh:
                        return False
            return True

        def _in(self, x, y, r):
            return r[0] <= x <= r[0] + r[2] and r[1] <= y <= r[1] + r[3]

        def _near_rect(self, r, pad=0):
            return self.px + self.PH > r[0] - pad and self.px - self.PH < r[0] + r[2] + pad and \
                   self.py + self.PH > r[1] - pad and self.py - self.PH < r[1] + r[3] + pad

        def _say(self, s, t=2.5):
            self.msg, self.msg_t = s, t

        def _finish(self, res, keep=True):
            if keep:
                store.c7_pos = (self.px, self.py)
                store.c7_pos_room = self.room
            self.result = res

        ## ------------------------------------------------------------ input
        def event(self, ev, x, y, st):
            if self.result is not None:
                return self.result
            if ev.type == pygame.KEYDOWN:
                k = ev.key
                if k in (pygame.K_w, pygame.K_UP, pygame.K_a, pygame.K_LEFT, pygame.K_s, pygame.K_DOWN, pygame.K_d, pygame.K_RIGHT):
                    self.keys.add(k)
                    raise renpy.IgnoreEvent()
                if k in (pygame.K_e, pygame.K_SPACE, pygame.K_h, pygame.K_RETURN):
                    self._action()
                    raise renpy.IgnoreEvent()
                if k == pygame.K_f:
                    self._flash()
                    raise renpy.IgnoreEvent()
                if k == pygame.K_q:
                    self._chest()
                    raise renpy.IgnoreEvent()
                if k == pygame.K_c:
                    self._voice()
                    raise renpy.IgnoreEvent()
                if k == pygame.K_v and self.fin:
                    self._claws()
                    raise renpy.IgnoreEvent()
                if k == pygame.K_x and self.fin:
                    self._xray()
                    raise renpy.IgnoreEvent()
            elif ev.type == pygame.KEYUP:
                self.keys.discard(ev.key)
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if 1600 <= x <= 1850 and 920 <= y <= 1010:
                    self._action()
                elif self.fin and 480 <= x <= 730 and 920 <= y <= 1010:
                    self._claws()
                elif self.fin and 200 <= x <= 450 and 920 <= y <= 1010:
                    self._xray()
                elif 1320 <= x <= 1570 and 920 <= y <= 1010:
                    self._flash()
                elif store.c7_rep["freddy"] >= 2 and 1040 <= x <= 1290 and 920 <= y <= 1010:
                    self._chest()
                elif store.c7_rep["chica"] >= 2 and 760 <= x <= 1010 and 920 <= y <= 1010:
                    self._voice()
                else:
                    self.drag = True
                    self.goto = (x, y)
                raise renpy.IgnoreEvent()
            elif ev.type == pygame.MOUSEMOTION and self.drag:
                self.goto = (x, y)
            elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
                self.drag = False
            return None

        def _action(self):
            ## E / SPACE / the HIDE button: hide, come out, or read a note again.
            if self.hidden:
                self.hidden = False
                return
            for (lid, lx, ly) in self.d["lore"]:
                if math.hypot(lx - self.px, ly - self.py) < 60 and lid in store.c7_read:
                    self._finish(("lore", lid))
                    return
            if self.room == "bowl" and store.c7_curtain and math.hypot(RUIN_BODY[1] - self.px, RUIN_BODY[2] - self.py) < 90:
                self._finish(("lore", "body"))
                return
            for h in self.hides:
                if self._near_rect(h, 8):
                    for f in self.foes:
                        if f["state"] == "chase" and math.hypot(f["x"] - self.px, f["y"] - self.py) < 280:
                            self._say("Too close. It's watching you.")
                            return
                    self.hidden = True
                    self.goto = None
                    return
            self._say("Nothing to hide in here. Find a purple locker.")

        def _chest(self):
            ## Freddy's buff: he stores you in his chest. You can't be caught for 10 seconds.
            if store.c7_rep["freddy"] < 2 or self.chest_t > 0:
                return
            if self.chest_cd > 0:
                self._say("Freddy's chest is still closing.", 1.5)
                return
            self.chest_t = 10.0
            self.chest_cd = 30.0 if self.fin else 40.0
            self._say("Freddy: \"Get in. I've got you.\"", 2.5)

        def _voice(self):
            ## Chica's buff: her voice stuns everything close by for a few seconds.
            if store.c7_rep["chica"] < 2:
                return
            if self.voice_cd > 0:
                self._say("Chica is out of breath.", 1.5)
                return
            self.voice_cd = 30.0 if self.fin else 15.0
            self.voice_fx = 0.6
            n = 0
            for f in self.foes:
                if f["state"] != "down" and math.hypot(f["x"] - self.px, f["y"] - self.py) < 520:
                    f["stun"] = 4.0
                    n += 1
            self._say("Chica: \"LET'S EAT!\" (%d stunned)" % n if n else "Chica sings. Nothing was close enough to hear.", 2.0)

        def _claws(self):
            ## Monty (finale): infinite, but there has to be a barrier to tear.
            if self._near_rect(self.d["barrier"], 90) and not store.c7_fin_broken:
                store.c7_fin_broken = True
                renpy.sound.play("audio/shock.wav", channel="sound")
                self._say("Monty: \"Stand back.\" The rubble comes apart in his claws.", 3.0)
            else:
                self._say("Monty's claws are ready. There's nothing here to break.", 2.0)

        def _xray(self):
            ## Roxy (finale): infinite, but there has to be a part in the room.
            if store.c7_fin_fuse:
                self._say("Roxy: \"Nothing left that I can see.\"", 2.0)
            else:
                self.fuse_t = 8.0
                self._say("Roxy: \"There. Something is humming behind the wall.\"", 3.0)

        def _flash(self):
            ## the flashlight: it stuns Moon (and only Moon) for a few seconds.
            if self.hidden:
                return
            if self.flash_cd > 0:
                self._say("The flashlight is recharging.", 1.5)
                return
            self.flash_cd = 8.0
            self.flash_fx = 0.35
            hit = False
            for f in self.foes:
                if f["key"] == "moon" and f["state"] != "down":
                    if math.hypot(f["x"] - self.px, f["y"] - self.py) < 420 and self._los(self.px, self.py, f["x"], f["y"], self._walls()):
                        f["stun"] = 3.0
                        hit = True
            self._say("The light catches Moon. He freezes." if hit else "The light finds nothing.", 2.0)

        ## ------------------------------------------------------------ the game step
        def _step(self, dt):
            walls = self._walls()
            d = self.d
            ## --- dev bot: jump from goal to goal (tests the story logic, not the stealth)
            if self._bot:
                self.bot_t -= dt
                if self.bot_t <= 0:
                    self.bot_t = 0.25
                    tgt = self._bot_target()
                    if tgt:
                        self.px, self.py = tgt
            ## --- the player
            vx = vy = 0.0
            if pygame.K_a in self.keys or pygame.K_LEFT in self.keys:
                vx -= 1
            if pygame.K_d in self.keys or pygame.K_RIGHT in self.keys:
                vx += 1
            if pygame.K_w in self.keys or pygame.K_UP in self.keys:
                vy -= 1
            if pygame.K_s in self.keys or pygame.K_DOWN in self.keys:
                vy += 1
            if vx or vy:
                self.goto = None
            elif self.goto:
                dx, dy = self.goto[0] - self.px, self.goto[1] - self.py
                dist = math.hypot(dx, dy)
                if dist > 10:
                    vx, vy = dx / dist, dy / dist
                elif not self.drag:
                    self.goto = None
            n = math.hypot(vx, vy)
            self.moving = n > 0
            if self.moving:
                if self.hidden:
                    self.hidden = False
                vx, vy = vx / n * 250.0, vy / n * 250.0
                nx = self.px + vx * dt
                if not self._hit(nx, self.py, self.PH, walls):
                    self.px = nx
                ny = self.py + vy * dt
                if not self._hit(self.px, ny, self.PH, walls):
                    self.py = ny
            p = (self.px, self.py)
            insafe = self._in(p[0], p[1], RUIN_SAFE)
            self.chest_t = max(0.0, self.chest_t - dt)
            self.chest_cd = max(0.0, self.chest_cd - dt)
            self.voice_cd = max(0.0, self.voice_cd - dt)
            self.voice_fx = max(0.0, self.voice_fx - dt)
            self.flash_cd = max(0.0, self.flash_cd - dt)
            self.flash_fx = max(0.0, self.flash_fx - dt)
            self.fuse_t = max(0.0, self.fuse_t - dt)
            if self.fin:
                fx, fy = self.d["fuse"]
                if self.fuse_t > 0 and not store.c7_fin_fuse and math.hypot(fx - self.px, fy - self.py) < 40:
                    store.c7_fin_fuse = True
                    renpy.sound.play("audio/chime.wav", channel="sound")
                    self._say("A fuse. Somewhere, a heavy door unlocks.", 3.0)
                for (lid, x, y) in self.d["lore"]:
                    if lid not in store.c7_read and math.hypot(x - self.px, y - self.py) < 46:
                        self._finish(("lore", lid))
                        return
                if store.c7_fin_phase >= 2:
                    if store.c7_fin_moon_t > 0:
                        store.c7_fin_moon_t -= dt
                        if store.c7_fin_moon_t <= 0:
                            store.c7_fin_moon_t = 0
                            self._finish("eclipse_back")
                            return
                    else:
                        cx, cy = RUIN_COMPUTER
                        if math.hypot(cx - self.px, cy - self.py) < 60:
                            self._finish("computer", keep=False)
                            return
                    self._foes_step(dt, walls, False)
                    return
                wx, wy = self.d["window"]
                if store.c7_fin_fuse and math.hypot(wx - self.px, wy - self.py) < 70:
                    self._finish("burn", keep=False)
                    return
                return
            ## --- pick things up
            for (slot, x, y) in self._parts():
                if slot not in store.c7_got and math.hypot(x - self.px, y - self.py) < 36:
                    store.c7_got.add(slot)
                    col = ruin_part_color(slot)
                    store.c7_bag[col] += 1
                    self._say("%s part found. It's for %s." % (col.capitalize(), RUIN_NAMES[RUIN_OWNER[col]]), 3.0)
                    renpy.sound.play("audio/chime.wav", channel="sound")
            for (lid, x, y) in self.d["lore"]:
                if lid not in store.c7_read and math.hypot(x - self.px, y - self.py) < 46:
                    self._finish(("lore", lid))
                    return
            if self.room == "bowl":
                for i, (x, y) in enumerate(self.d["signs"]):
                    if i not in store.c7_signs and math.hypot(x - self.px, y - self.py) < 44:
                        store.c7_signs.add(i)
                        self._say("A wet-floor bot powers down. (%d of 3)" % len(store.c7_signs), 3.0)
                        renpy.sound.play("audio/shock.wav", channel="sound")
                if len(store.c7_signs) >= 3 and not store.c7_curtain:
                    self._finish("curtain")
                    return
                if store.c7_curtain and "body" not in store.c7_read and math.hypot(RUIN_BODY[1] - self.px, RUIN_BODY[2] - self.py) < 70:
                    self._finish(("lore", "body"))
                    return
            if self.room == "daycare" and not store.c7_eclipse:
                for i, (x, y) in enumerate(self.d["gens"]):
                    if i not in store.c7_gens and math.hypot(x - self.px, y - self.py) < 46:
                        store.c7_gens.add(i)
                        renpy.sound.play("audio/shock.wav", channel="sound")
                        if len(store.c7_gens) >= 2:
                            store.c7_moon_down = True
                            self._finish("moon_down")
                            return
                        self._say("A generator roars on. Overhead, a spotlight swings toward the play structure. Moon screams.", 4.0)
                        for f in self.foes:
                            if f["key"] == "moon":
                                f["prm"] = ruin_moon_form(max(1, store.c7_moon_lvl), len(store.c7_gens))
                if store.c7_moon_down:
                    for f in self.foes:
                        if f["key"] == "moon" and math.hypot(f["x"] - self.px, f["y"] - self.py) < 80:
                            self._finish("reboot")
                            return
            tdist = math.hypot(RUIN_TERM[0] - self.px, RUIN_TERM[1] - self.py)
            if tdist > 150:
                self.term_armed = True
            if tdist < 60 and self.term_armed:
                self.term_armed = False
                self._finish("terminal")
                return
            if self._near_rect(RUIN_EXIT) and self.t > 0.5:
                self._finish("exit", keep=False)
                return
            self._foes_step(dt, walls, insafe)

        def _foes_step(self, dt, walls, insafe):
            d = self.d
            ## --- the enemies
            if self._nofoes:
                return
            fwalls = walls + ([] if self.fin else [RUIN_SAFE])
            for f in self.foes:
                prm = f.get("prm") or RUIN_FORM[f["key"]][f["form"]]
                mode = RUIN_FOES[f["key"]]["mode"]
                if f["state"] == "down":
                    continue
                if f.get("stun", 0) > 0:
                    f["stun"] -= dt
                    continue
                dist = math.hypot(self.px - f["x"], self.py - f["y"])
                seen = False
                if not self.hidden and not insafe:
                    if mode in ("sight", "both"):
                        if mode == "both" and self.moving and dist < prm["rad"] * 0.6:
                            seen = True
                        elif dist < prm["rad"]:
                            a = math.atan2(self.py - f["y"], self.px - f["x"])
                            diff = abs((a - f["ang"] + math.pi) % (2 * math.pi) - math.pi)
                            if (diff < math.radians(prm["fov"]) or dist < 70) and self._los(f["x"], f["y"], self.px, self.py, fwalls):
                                seen = True
                    if mode == "hear":
                        if (self.moving and dist < prm["rad"]) or dist < 90:
                            seen = True
                if seen:
                    f["notice"] += dt
                else:
                    f["notice"] = max(0.0, f["notice"] - dt * 0.5)
                if f["state"] != "chase" and f["notice"] >= 0.35:
                    f["state"] = "chase"
                    f["lost"] = 0.0
                    f["last"] = (self.px, self.py)
                tx = ty = None
                spd = prm["pat"]
                if f["state"] == "chase":
                    if seen:
                        f["lost"] = 0.0
                        f["last"] = (self.px, self.py)
                    else:
                        f["lost"] += dt
                    if f["lost"] > (1.6 if (self.hidden or insafe) and f["key"] != "moon" else (3.0 if f["key"] == "moon" and (self.hidden or insafe) else 3.5)):
                        f["state"], f["search"] = "search", 2.5
                    else:
                        tx, ty = f["last"]
                        spd = prm["chase"]
                        if math.hypot(tx - f["x"], ty - f["y"]) < 14 and not seen:
                            f["state"], f["search"] = "search", 2.5
                if f["state"] == "search":
                    f["search"] -= dt
                    f["ang"] += 1.4 * dt
                    if f["last"] and math.hypot(f["last"][0] - f["x"], f["last"][1] - f["y"]) > 24:
                        tx, ty = f["last"]
                        spd = prm["pat"] * 1.2
                    if f["search"] <= 0:
                        f["state"] = "patrol"
                        f["notice"] = 0.0
                if f["state"] == "patrol":
                    wx, wy = f["wp"][f["wi"] % len(f["wp"])]
                    if math.hypot(wx - f["x"], wy - f["y"]) < 20:
                        f["wi"] = (f["wi"] + 1) % len(f["wp"])
                        wx, wy = f["wp"][f["wi"]]
                    tx, ty = wx, wy
                if tx is not None:
                    dx, dy = tx - f["x"], ty - f["y"]
                    dl = math.hypot(dx, dy)
                    if dl > 1:
                        f["ang"] = math.atan2(dy, dx)
                        mx, my = dx / dl * spd * dt, dy / dl * spd * dt
                        if not self._hit(f["x"] + mx, f["y"], self.FH, fwalls):
                            f["x"] += mx
                        if not self._hit(f["x"], f["y"] + my, self.FH, fwalls):
                            f["y"] += my
                if f["state"] == "chase" and not self.hidden and not insafe and self.chest_t <= 0 and \
                        math.hypot(self.px - f["x"], self.py - f["y"]) < 38:
                    self._finish(("caught", f["key"]), keep=False)
                    return

        def _parts(self):
            out = list(self.d["parts"])
            if "alc" in self.d and store.c7_bonnie_found:
                out.append((self.d["alc"][0], RUIN_ALC_PART[0], RUIN_ALC_PART[1]))
            return out

        def _bot_target(self):
            if self.fin and store.c7_fin_phase >= 2:
                return RUIN_COMPUTER
            if self.fin:
                for (lid, x, y) in self.d["lore"]:
                    if lid not in store.c7_read:
                        return (x, y)
                if not store.c7_fin_broken:
                    self.px, self.py = self.d["barrier"][0] - 40, 540
                    self._claws()
                    return (self.px, self.py)
                if not store.c7_fin_fuse:
                    self.fuse_t = 5.0
                    return self.d["fuse"]
                return self.d["window"]
            ## dev bot: lore first, then parts, signs, the body, the terminal, then out.
            for (lid, x, y) in self.d["lore"]:
                if lid not in store.c7_read:
                    return (x, y)
            for (slot, x, y) in self._parts():
                if slot not in store.c7_got:
                    return (x, y)
            if self.room == "daycare" and not store.c7_eclipse:
                for i, (x, y) in enumerate(self.d["gens"]):
                    if i not in store.c7_gens:
                        return (x, y)
                for f in self.foes:
                    if f["key"] == "moon":
                        return (f["x"], f["y"] + 50)
            if self.room == "bowl":
                for i, (x, y) in enumerate(self.d["signs"]):
                    if i not in store.c7_signs:
                        return (x, y)
                if store.c7_curtain and "body" not in store.c7_read:
                    return (RUIN_BODY[1], RUIN_BODY[2])
            if not self.bot_term and "stage" in store.c7_read and any(ruin_can_repair(k) for k in RUIN_OWNER.values()):
                self.bot_term = True
                self.term_armed = True
                return (RUIN_TERM[0], RUIN_TERM[1] + 20)
            return (RUIN_EXIT[0] + 30, RUIN_EXIT[1] + 100)

        ## ------------------------------------------------------------ drawing
        def render(self, width, height, st, at):
            dt = 0.0 if self.last_st is None else max(0.0, min(0.05, st - self.last_st))
            self.last_st = st
            self.t += dt
            if self.msg_t > 0:
                self.msg_t -= dt
            if self.result is None:
                self._step(dt)
            d = self.d
            rv = renpy.Render(self.W, self.H)
            R = lambda c, x, y, w, h: self._rect(rv, c, x, y, w, h, st, at)
            R(d["floor"], 0, 0, self.W, self.H)
            for gx in range(120, 1860, 120):
                R("#ffffff08", gx, 60, 2, 960)
            ## safe room
            if not self.fin:
                R("#12304a", *RUIN_SAFE)
                self._text(rv, "SAFE ROOM", 24, "#7ec8ff", RUIN_SAFE[0] + RUIN_SAFE[2] / 2, RUIN_SAFE[1] + 12, st, at)
            ## the pocket
            if self.fin:
                pass
            elif self._alc_open():
                R("#2a2a36" if self.room != "bowl" else "#2a1e2e", *RUIN_ALC)
            else:
                R("#15151c", *RUIN_ALC)
                if self.room == "bowl":
                    R("#6a1020", RUIN_ALC[0], RUIN_ALC[1], 30, RUIN_ALC[3])
                    self._text(rv, "CURTAIN", 20, "#d0a0a8", RUIN_ALC[0] + 100, RUIN_ALC[1] + 130, st, at)
            ## walls
            for (x, y, w, h) in RUIN_BORDER:
                R("#0c0c10", x, y, w, h)
            for (x, y, w, h) in self.blocks:
                R(d["wall"], x, y, w, h)
                R("#ffffff22", x, y, w, 6)
            ## hides
            for (x, y, w, h) in self.hides:
                R("#4a2f70", x, y, w, h)
                R("#2a1a40", x + 8, y + 8, w - 16, h - 16)
                self._text(rv, "HIDE", 20, "#c8a8ff", x + w / 2, y + h / 2 - 12, st, at)
            ## exit and terminal
            if self.fin:
                if not store.c7_fin_broken:
                    bx0, by0, bw0, bh0 = d["barrier"]
                    R("#6a5040", bx0, by0, bw0, bh0)
                    R("#3a2a20", bx0 + 10, by0 + 10, bw0 - 20, bh0 - 20)
                    self._text(rv, "RUBBLE", 20, "#d0b090", bx0 + 30, by0 + 90, st, at)
                dx0, dy0, dw0, dh0 = d["door"]
                R("#2a6a3a" if store.c7_fin_fuse else "#7a1a1a", dx0, dy0, dw0, dh0)
                self._text(rv, "OPEN" if store.c7_fin_fuse else "NO POWER", 18, "#ffffff", dx0 + dw0 / 2, dy0 + 8, st, at)
                R("#3a3a46", 1560, 60, 300, 240)
                R("#1a1a22", 1580, 80, 260, 200)
                cx0, cy0 = d["capsule"]
                R("#5a5a66", cx0 - 50, cy0 - 40, 100, 160)
                R("#2a1008", cx0 - 38, cy0 - 28, 76, 136)
                R("#ff7a1a", cx0 - 22, cy0 - 6, 10, 10)
                R("#ff7a1a", cx0 + 12, cy0 - 6, 10, 10)
                if store.c7_fin_phase >= 2:
                    kx, ky = RUIN_COMPUTER
                    R("#6a6a76", kx - 40, ky - 28, 80, 56)
                    R("#103018" if self.t % 1.0 < 0.5 else "#1a5a2a", kx - 32, ky - 20, 64, 32)
                    if store.c7_eclipse:
                        self._text(rv, "COMPUTER", 22, "#ffd7a0", kx, ky + 34, st, at)
                if self.fuse_t > 0 and not store.c7_fin_fuse:
                    fx0, fy0 = d["fuse"]
                    R("#b45cff60", fx0 - 40, fy0 - 40, 80, 80)
                    R("#ffffff", fx0 - 14, fy0 - 14, 28, 28)
                    R("#b45cff", fx0 - 10, fy0 - 10, 20, 20)
            else:
                R("#1f6a2e", *RUIN_EXIT)
                self._text(rv, "EXIT", 24, "#a8ffb8", RUIN_EXIT[0] + 30, RUIN_EXIT[1] + 85, st, at)
                R("#8a96a8", RUIN_TERM[0] - 34, RUIN_TERM[1] - 24, 68, 48)
                R("#2a3a50", RUIN_TERM[0] - 28, RUIN_TERM[1] - 18, 56, 28)
                self._text(rv, "PARTS & SERVICE", 20, "#ffffff", RUIN_TERM[0], RUIN_TERM[1] + 30, st, at)
            ## notes
            for (lid, x, y) in d["lore"]:
                done = lid in store.c7_read
                R("#6a7a80" if done else "#35c8e0", x - 16, y - 16, 32, 32)
                self._text(rv, "i", 28, "#000000", x, y - 18, st, at)
            if self.room == "bowl":
                for i, (x, y) in enumerate(d["signs"]):
                    on = i not in store.c7_signs
                    R("#f0c820" if on else "#605a30", x - 18, y - 18, 36, 36)
                    self._text(rv, "!" if on else "x", 28, "#000000", x, y - 18, st, at)
                if store.c7_curtain:
                    bx, by = RUIN_BODY[1], RUIN_BODY[2]
                    R("#4a5a88", bx - 80, by - 20, 160, 50)
                    R("#3a4670", bx + 60, by - 40, 50, 50)
                    R("#7a0e18", bx - 40, by - 20, 8, 40)
                    R("#7a0e18", bx - 22, by - 20, 8, 40)
                    if "body" not in store.c7_read:
                        R("#35c8e0", bx - 16, by - 70, 32, 32)
                        self._text(rv, "i", 28, "#000000", bx, by - 72, st, at)
            ## parts
            pulse = 4 * math.sin(self.t * 5)
            near = None
            for (slot, x, y) in self._parts():
                if slot in store.c7_got:
                    continue
                dd = math.hypot(x - self.px, y - self.py)
                if near is None or dd < near[0]:
                    near = (dd, slot, x, y)
                if store.c7_rep["roxy"] >= 2:
                    ## Roxy's buff: x-ray. Every part in the room shows through the walls.
                    cx = RUIN_COLORS[ruin_part_color(slot)]
                    R(cx + "60", x - 36, y - 36, 72, 72)
                if dd > 320 and not store.c7_eclipse and store.c7_rep["roxy"] < 2:
                    R("#ffffff30", x - 7, y - 7, 14, 14)     # only a faint glint from far away
                    continue
                c = RUIN_COLORS[ruin_part_color(slot)]
                R("#ffffff", x - 22 - pulse / 2, y - 22 - pulse / 2, 44 + pulse, 44 + pulse)
                R(c, x - 17 - pulse / 2, y - 17 - pulse / 2, 34 + pulse, 34 + pulse)
            ## generators (daycare)
            if self.room == "daycare":
                for i, (x, y) in enumerate(d["gens"]):
                    on = i in store.c7_gens or store.c7_eclipse
                    R("#ffe680" if on else "#555a60", x - 26, y - 26, 52, 52)
                    R("#000000", x - 18, y - 6, 36, 12)
                    self._text(rv, "GENERATOR %s" % ("ON" if on else "OFF"), 20, "#ffffff", x, y + 30, st, at)
                if not store.c7_eclipse and (len(store.c7_gens) > 0):
                    R("#ffe68040", 780, 430, 360, 220)
            ## enemies
            for f in self.foes:
                prm = f.get("prm") or RUIN_FORM[f["key"]][f["form"]]
                col = RUIN_FOES[f["key"]]["col"]
                if f["state"] == "down":
                    pass
                elif RUIN_FOES[f["key"]]["mode"] in ("sight", "both"):
                    fov = math.radians(prm["fov"])
                    for k in range(-2, 3):
                        a = f["ang"] + fov * k / 2.0
                        r = 50
                        while r < prm["rad"]:
                            dx, dy = f["x"] + math.cos(a) * r, f["y"] + math.sin(a) * r
                            if any(self._in(dx, dy, w) for w in self._walls()):
                                break
                            R("#ff303070" if f["state"] == "chase" else "#ffffff44", dx - 3, dy - 3, 6, 6)
                            r += 38
                else:
                    for k in range(20):
                        a = k * math.pi / 10 + self.t * 0.4
                        R("#b45cff55", f["x"] + math.cos(a) * prm["rad"] - 3, f["y"] + math.sin(a) * prm["rad"] - 3, 6, 6)
                shat = f["form"] == 1
                R(col, f["x"] - 22, f["y"] - 22, 44, 44)
                R("#000000", f["x"] - 22, f["y"] - 22, 44, 6)
                if f["key"] != "moon":
                    ## ruined is the most broken (many cracks). Shattered is less broken (one crack).
                    R("#000000", f["x"] - 4, f["y"] - 22, 5, 30)
                    if not shat:
                        R("#000000", f["x"] + 8, f["y"] + 6, 14, 5)
                        R("#000000", f["x"] - 20, f["y"] + 4, 12, 5)
                        R("#000000", f["x"] + 12, f["y"] - 18, 5, 18)
                R("#ffffff", f["x"] - 12, f["y"] - 8, 8, 8)
                R("#ffffff", f["x"] + 4, f["y"] - 8, 8, 8)
                self._text(rv, RUIN_NAMES[f["key"]] + (" (shattered)" if shat else (" (ruined)" if f["key"] != "moon" else "")), 20, "#ffffff", f["x"], f["y"] + 26, st, at)
                if f["state"] == "down":
                    self._text(rv, "MOON: DOWN. Get close with the wrench.", 24, "#ffe680", f["x"], f["y"] - 60, st, at)
                elif f.get("stun", 0) > 0:
                    self._text(rv, "STUNNED", 24, "#ffe680", f["x"], f["y"] - 60, st, at)
                elif f["state"] == "chase":
                    self._text(rv, "!", 56, "#ff3030", f["x"], f["y"] - 78, st, at)
                elif f["state"] == "search":
                    self._text(rv, "?", 50, "#ffd040", f["x"], f["y"] - 72, st, at)
            ## the player
            if self.hidden:
                R("#9fc4ff55", self.px - self.PH, self.py - self.PH, self.PH * 2, self.PH * 2)
                self._text(rv, "HIDDEN", 22, "#c8a8ff", self.px, self.py - 46, st, at)
            else:
                R("#9fc4ff", self.px - self.PH, self.py - self.PH, self.PH * 2, self.PH * 2)
                R("#102040", self.px - 8, self.py - 8, 6, 6)
                R("#102040", self.px + 3, self.py - 8, 6, 6)
            ## HUD
            R("#000000a0", 60, 60, self.W - 120, 56)
            self._text(rv, d["title"], 36, "#ffffff", 80, 66, st, at, center=False)
            bx = 560
            for col in ("orange", "yellow", "green", "purple", "blue"):
                if (col == "blue" and not store.c7_bonnie_found) or self.fin:
                    continue
                R("#ffffff", bx, 72, 28, 28)
                R(RUIN_COLORS[col], bx + 3, 75, 22, 22)
                self._text(rv, "x%d" % store.c7_bag[col], 30, "#ffffff", bx + 36, 68, st, at, center=False)
                bx += 120
            req = 0 if self.fin else c7_room_left(self.room)
            if self.fin:
                self._text(rv, ("Stop him. Find a way to the doors." if store.c7_fin_phase >= 2 else "Find Burntrap. Tear things open (V), see what is hidden (X)."), 26, "#9fe8ff", 1000, 70, st, at, center=False)
            else:
                self._text(rv, ("Notes left to read: %d" % req) if req else "Everything here is read. Head on when you're ready.", 28, "#9fe8ff", 1300, 70, st, at, center=False)
            nr = len([1 for (lid, x, y) in d["lore"] if lid in store.c7_read])
            self._text(rv, "Lore here: %d of %d" % (nr, len(d["lore"])), 22, "#7fb0c0", 1300, 100, st, at, center=False)
            ## repair status
            ys = 130
            for k in ("freddy", "chica", "monty", "roxy", "bonnie"):
                if k == "bonnie" and not store.c7_bonnie_found:
                    continue
                s = ["RUINED", "SHATTERED", "RESTORED"][store.c7_rep[k]]
                cc = ["#ff6a6a", "#ffd040", "#7cff9a"][store.c7_rep[k]]
                self._text(rv, "%s: %s" % (RUIN_NAMES[k], s), 22, cc, 80, ys, st, at, center=False)
                ys += 28
            ## Eclipse: companion and part hints
            if store.c7_eclipse and self.fin:
                ex, ey = self.px - 34 + 6 * math.sin(self.t * 3), self.py - 40
                R("#ff9a2a", ex - 9, ey - 9, 9, 18)
                R("#9a7aff", ex, ey - 9, 9, 18)
                self._text(rv, ("Eclipse: the computer. Hurry. I can't hold him." if store.c7_fin_phase >= 2 else "Eclipse: stay close. This place is not empty."), 26, "#ffd7a0", 960, 130, st, at)
            elif store.c7_eclipse:
                ex, ey = self.px - 34 + 6 * math.sin(self.t * 3), self.py - 40
                R("#ff9a2a", ex - 9, ey - 9, 9, 18)
                R("#9a7aff", ex, ey - 9, 9, 18)
                if near is not None and not self.hidden:
                    dx, dy = near[2] - self.px, near[3] - self.py
                    dl = max(1.0, math.hypot(dx, dy))
                    col = RUIN_COLORS[ruin_part_color(near[1])]
                    for k in range(1, 6):
                        R(col, self.px + dx / dl * (50 + 26 * k) - 4, self.py + dy / dl * (50 + 26 * k) - 4, 8, 8)
                    self._text(rv, "Eclipse: a %s part is %d steps away." % (ruin_part_color(near[1]), int(dl / 40)), 26, "#ffd7a0", 960, 130, st, at)
                elif near is None:
                    self._text(rv, "Eclipse: this place is picked clean.", 26, "#ffd7a0", 960, 130, st, at)
            if any(f["key"] == "moon" for f in self.foes) and not store.c7_moon_down:
                self._text(rv, "MOON IS HUNTING (level %d)" % max(1, store.c7_moon_lvl), 26, "#8a90ff", 960, 160, st, at)
            if self.flash_fx > 0:
                for k in range(12):
                    a = k * math.pi / 6
                    R("#ffffff70", self.px + math.cos(a) * 60 - 5, self.py + math.sin(a) * 60 - 5, 10, 10)
            if self.voice_fx > 0:
                for k in range(24):
                    a = k * math.pi / 12
                    rr = 520 * (1 - self.voice_fx / 0.6)
                    R("#ffe21a90", self.px + math.cos(a) * rr - 6, self.py + math.sin(a) * rr - 6, 12, 12)
            if self.chest_t > 0:
                R("#ff8a1a90", self.px - 30, self.py - 30, 60, 60)
                self._text(rv, "IN FREDDY'S CHEST: %d" % int(self.chest_t + 1), 26, "#ffb060", self.px, self.py - 66, st, at)
            if store.c7_rep["freddy"] >= 2:
                R("#000000b0", 1040, 920, 250, 90)
                R("#a85a10" if (self.chest_cd <= 0) else "#303030", 1044, 924, 242, 82)
                self._text(rv, "CHEST (Q)" if self.chest_cd <= 0 else ("CHEST %ds" % int(self.chest_cd + 1)), 34, "#ffffff", 1165, 950, st, at)
            if store.c7_rep["chica"] >= 2:
                R("#000000b0", 760, 920, 250, 90)
                R("#a89410" if (self.voice_cd <= 0) else "#303030", 764, 924, 242, 82)
                self._text(rv, "VOICE (C)" if self.voice_cd <= 0 else ("VOICE %ds" % int(self.voice_cd + 1)), 34, "#ffffff", 885, 950, st, at)
            if self.fin:
                R("#000000b0", 480, 920, 250, 90)
                R("#3a7a30", 484, 924, 242, 82)
                self._text(rv, "CLAWS (V)", 34, "#ffffff", 605, 950, st, at)
                R("#000000b0", 200, 920, 250, 90)
                R("#6a3a9a", 204, 924, 242, 82)
                self._text(rv, "X-RAY (X)", 34, "#ffffff", 325, 950, st, at)
            ## flashlight button
            R("#000000b0", 1320, 920, 250, 90)
            R("#30507a" if self.flash_cd <= 0 else "#303030", 1324, 924, 242, 82)
            self._text(rv, "FLASH (F)" if self.flash_cd <= 0 else "FLASH %ds" % int(self.flash_cd + 1), 34, "#ffffff", 1445, 950, st, at)
            ## hide button
            R("#000000b0", 1600, 920, 250, 90)
            R("#4a2f70", 1604, 924, 242, 82)
            self._text(rv, "COME OUT" if self.hidden else "HIDE / READ", 34, "#ffffff", 1725, 950, st, at)
            self._text(rv, "Move: WASD, arrows, or touch and hold. Hide / read: E.", 24, "#bbbbbb", 960, 1030, st, at)
            if self.msg_t > 0:
                self._text(rv, self.msg, 40, "#ffffff", 960, 880, st, at)
            if self.result is not None:
                renpy.timeout(0)
            renpy.redraw(self, 0)
            return rv

        def visit(self):
            return []


screen ruin_room(room):
    modal True
    zorder 200
    key "game_menu" action NullAction()
    key "skip" action NullAction()
    key "toggle_skip" action NullAction()
    key "dismiss" action NullAction()
    add RuinRoom(room)


screen ruin_note(title, body, comment=None):
    modal True
    zorder 200
    add Solid("#000000d8")
    frame:
        align (0.5, 0.5)
        xsize 1400
        padding (60, 44)
        background Solid("#14161c")
        vbox:
            spacing 22
            text title size 54 bold True color "#35c8e0"
            text body size 34 color "#e8e8e8"
            if comment:
                text comment size 30 italic False color "#9fc4ff"
            null height 10
            textbutton "OK" action Return() xalign 0.5 text_size 48


screen ruin_howto():
    modal True
    add Solid("#000000f0")
    vbox:
        align (0.5, 0.45)
        spacing 18
        xsize 1500
        text "HOW CHAPTER 7 WORKS" size 64 bold True color "#c8102e" xalign 0.5
        null height 6
        text "{b}The Pizzaplex is in ruins.{/b} Glamrock Freddy, Chica, Roxy and Monty are all still moving, and they hunt you. {b}You can't fight them. Sneak.{/b}" size 30 color "#dddddd"
        text "{b}Move{/b} with WASD or the arrow keys, or press and hold anywhere on the floor. {b}Hide{/b} in purple lockers with E or the HIDE button. Enemies can't see you in a locker, but they can't be near you when you hide." size 30 color "#dddddd"
        text "{b}Freddy, Chica and Monty{/b} look at you with a vision cone. {b}Roxy is blind{/b}: she hears you. Stand still or hide and she loses you." size 30 color "#dddddd"
        text "{b}Parts{/b} are color-coded: {color=#ff8a1a}orange{/color} is Freddy, {color=#ffe21a}yellow{/color} is Chica, {color=#3fd04a}green{/color} is Monty, {color=#b45cff}purple{/color} is Roxy. They show up in random places, and from far away they only glint. The blue room in the corner is a safe room. No enemy can follow you in." size 30 color "#dddddd"
        text "{b}Two repairs each, and they take a lot of parts.{/b} Ruined is the worst shape they are in. The first repair brings them up to a {b}shattered{/b} form: less broken, but still slow and half-blind. The second restores them, and they stop hunting you. Repairs are skill checks. Fail and you die, so save first." size 30 color "#dddddd"
        text "{b}Notes{/b} (blue i) tell you what happened here. Read them to move on to the next place." size 30 color "#dddddd"
        null height 16
        textbutton "Got it" action Return() xalign 0.5 text_size 46


screen c7_dots():
    modal True
    zorder 200
    default a = False
    default b = False
    add Solid("#000000e8")
    text "CONNECT THE TWO DOTS" size 70 bold True color "#9fe8ff" xalign 0.5 ypos 250
    text "Click one dot, then the other." size 34 color "#cccccc" xalign 0.5 ypos 350
    button:
        xpos 600
        ypos 500
        xysize (90, 90)
        background Solid("#ffe21a" if a else "#9fc4ff")
        action SetScreenVariable("a", True)
    button:
        xpos 1230
        ypos 500
        xysize (90, 90)
        background Solid("#ffe21a" if b else "#9fc4ff")
        action If(a, SetScreenVariable("b", True))
    if a and b:
        add Solid("#ffe21a") xpos 690 ypos 540 xsize 540 ysize 10
        timer 0.7 action Return(True)


screen ruin_death(who, line, retry=True):
    modal True
    add Solid("#000")
    vbox:
        align (0.5, 0.45)
        spacing 30
        text "YOU DIED" size 130 bold True color "#c8102e" xalign 0.5 outlines [(4, "#000", 0, 0)]
        text who size 36 color "#bbbbbb" xalign 0.5
        if line:
            text line size 30 color "#888888" xalign 0.5
        null height 20
        if retry:
            textbutton "Retry Area" action Return("retry") xalign 0.5 text_size 50
        textbutton "Load a Save" action ShowMenu("load") xalign 0.5 text_size 40
        textbutton "Main Menu" action MainMenu(confirm=False) xalign 0.5 text_size 40
