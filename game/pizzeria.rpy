## =============================================================================
## Chapter 6 engine — the new pizzeria (FNAF 6 style)
##
## NIGHTS: real time, 5 minutes, 12 AM to 6 AM. Four places to look:
##   DESK         Motion detector. Amber = something at the front. Red = it's close.
##   LEFT VENT    Scrap Baby and Molten Freddy crawl here. Sounds come from the left.
##   RIGHT VENT   The same, from the right.
##   FRONT HALL   Scraptrap, always. And Lefty, if he's been loose.
##
##   Scraptrap    Always coming. Hold the LIGHT on him at the front and he backs
##                off. Let him reach the desk and you're done. He is never fixed.
##   Lefty        Walks up to the front. Light does nothing. Hold SHOCK to drive him off.
##   Scrap Baby   Waits in a vent. When she's at the grate, play the AUDIO LURE.
##   Molten Freddy  Crawls up a vent. Hold the SHUTTER at that vent. Never use
##                the lure while he's near: it makes him angrier.
##
## Keyboard: A / D = left / right vent, W = front hall, S = back to desk,
##           F or Shift = hold light, Space = hold shock / shutter, E = audio lure.
##
## SALVAGE (6 AM after Nights 1-3): shock the glowing eyes in time, three
## strikes and it's over. Failing a salvage is not death. They come back.
## =============================================================================

init -5 python:
    import random as _prand
    import pygame_sdl2 as pygame

    renpy.music.register_channel("pzsfx", mixer="sfx", loop=False)

    ## AI level per night.
    PZ_LEVEL = {1: 3, 2: 4, 3: 5, 4: 6, 5: 7}
    PZ_SECONDS = 300.0

    class PizzeriaNight(renpy.Displayable):
        W, H = 1920, 1080
        R_LEFT = (140, 300, 560, 800)
        R_FRONT = (780, 200, 1140, 820)
        R_RIGHT = (1360, 300, 1780, 800)
        B_BACK = (760, 960, 1160, 1060)
        B_LIGHT = (1540, 860, 1890, 1050)
        B_LURE = (1540, 740, 1890, 840)
        B_ACT = (30, 860, 380, 1050)

        def __init__(self, night=1, active=None, **kw):
            super(PizzeriaNight, self).__init__(**kw)
            self.night = night
            self.lv = PZ_LEVEL[min(night, 5)]
            self.active = set(active or [])
            self.slack = 1.0
            if persistent.assist_mode:
                self.slack *= 1.45
            if getattr(store, "chapter_ease", False):
                self.slack *= 1.15
            self.length = float(getattr(store, "_night_len", PZ_SECONDS))
            self.t = 0.0
            self.last_st = None
            self.view = "desk"
            self.moving = 0.0
            self.light = self.act = False
            self.mouse_light = self.mouse_act = False
            self.result = None
            self.dead_by = None
            self.dead_at = None
            self.caption = None
            self.caption_until = 0.0
            ## Scraptrap: stage 0 far, 1 mid hall, 2 close, 3 at the desk
            self.sc = dict(stage=0, tick=0.0, timer=0.0, push=0.0)
            ## Lefty: 0 away, 1 in the front hall
            self.lf = dict(stage=0, tick=0.0, timer=0.0, acc=0.0)
            ## Scrap Baby: side, stage 0 away, 1 scraping in the vent, 2 at the grate
            self.sb = dict(side=None, stage=0, tick=0.0, timer=0.0)
            ## Molten Freddy: side, stage 0 away, 1 crawling, 2 at the grate
            self.mf = dict(side=None, stage=0, tick=0.0, timer=0.0, acc=0.0)
            self.lure_cd = 0.0
            self.lure_flash = 0.0
            img = lambda p: renpy.displayable(p)
            self.bg_desk = img("bg pz_office")
            self.bg_front = img("bg pz_front")
            self.bg_vent_l = img("bg pz_vent")
            self.bg_vent_r = Transform(img("bg pz_vent"), xzoom=-1.0)
            self.bg_shut_l = img("bg pz_vent_closed")
            self.bg_shut_r = Transform(img("bg pz_vent_closed"), xzoom=-1.0)
            self.spr = {"scraptrap": img("scraptrap broken"), "lefty": img("lefty broken"),
                        "scrapbaby": img("scrapbaby broken"), "moltenfreddy": img("moltenfreddy broken")}
            self.dark = Solid("#000000d8")
            self.dim = Solid("#00000070")
            self.black = Solid("#000")
            self._cap("(the building hums)", 2.0)

        # ------------------------------------------------------------- helpers
        def _cap(self, text, secs=2.0):
            if persistent.assist_mode:
                self.caption = text
                self.caption_until = self.t + secs

        def _sfx(self, f, vol=1.0, pan=0.0):
            renpy.music.set_pan(pan, 0.0, channel="pzsfx")
            renpy.music.play(f, channel="pzsfx", relative_volume=vol)

        def _kill(self, who):
            if self.dead_by is None:
                self.dead_by = who
                self.dead_at = self.t

        def _roll(self, level):
            return level > 0 and _prand.randint(1, 10) <= level

        def _light_on(self):
            return (self.light or self.mouse_light) and self.moving <= 0

        def _act_on(self):
            return (self.act or self.mouse_act) and self.view in ("left", "right", "front") and self.moving <= 0

        def _goto(self, v):
            if v != self.view:
                self.view = v
                self.moving = 0.25
                self.mouse_light = self.mouse_act = False

        def _pan(self, side):
            return -0.9 if side == "left" else (0.9 if side == "right" else 0.0)

        def use_lure(self):
            if self.lure_cd > 0 or self.result is not None:
                return
            self.lure_cd = 8.0
            self.lure_flash = 0.6
            self._sfx("audio/lure.wav", 0.9)
            self._cap("(the audio lure plays)", 1.5)
            b = self.sb
            if "scrapbaby" in self.active and b["stage"] > 0:
                b["stage"] = 0
                b["tick"] = 0.0
                self._cap("(she's crawling away)", 1.5)
            m = self.mf
            if "moltenfreddy" in self.active and m["stage"] > 0:
                ## the lure angers him
                if m["stage"] < 2:
                    m["stage"] += 1
                    m["timer"] = 0.0
                else:
                    m["timer"] += 3.0
                self._sfx("audio/hiss.wav", 0.8, self._pan(m["side"]))

        # ---------------------------------------------------------- simulation
        def _update(self, dt):
            self.t += dt
            if self.moving > 0:
                self.moving -= dt
            if self.lure_cd > 0:
                self.lure_cd -= dt
            if self.lure_flash > 0:
                self.lure_flash -= dt
            if config.developer and getattr(store, "_autohit", False):
                self._bot()
            light, act = self._light_on(), self._act_on()
            lv = self.lv

            # ---- Scraptrap (always)
            s = self.sc
            at_front = self.view == "front"
            s["tick"] += dt
            if s["stage"] < 3 and s["tick"] >= 4.2:
                s["tick"] = 0.0
                if self._roll(lv) and not (at_front and light):
                    s["stage"] += 1
                    s["timer"] = 0.0
                    self._sfx("audio/footsteps.wav", 0.35 + 0.2 * s["stage"])
                    self._cap("(slow, metal footsteps)", 1.5)
            if at_front and light and s["stage"] > 0:
                s["push"] += dt
                if s["push"] >= 1.1:
                    s["push"] = 0.0
                    s["stage"] -= 1
                    s["timer"] = 0.0
                    self._sfx("audio/scrape.wav", 0.5)
            else:
                s["push"] = 0.0
            if s["stage"] == 3:
                s["timer"] += dt
                if s["timer"] >= (7.0 - 0.2 * lv) * self.slack:
                    self._kill("scraptrap")
            else:
                s["timer"] = 0.0

            # ---- Lefty
            if "lefty" in self.active:
                l = self.lf
                if l["stage"] == 0:
                    l["tick"] += dt
                    if l["tick"] >= 6.0:
                        l["tick"] = 0.0
                        if self._roll(lv):
                            l["stage"] = 1
                            l["timer"] = 0.0
                            l["acc"] = 0.0
                            self._sfx("audio/rumble.wav", 0.8)
                            self._cap("(a heavy rumble from the front hall)", 2.0)
                else:
                    l["timer"] += dt
                    if at_front and act:
                        l["acc"] += dt
                        if l["acc"] >= 1.4:
                            l["stage"] = 0
                            l["tick"] = 0.0
                            self._sfx("audio/shock.wav", 0.9)
                            self._cap("(he's backing away)", 1.5)
                    else:
                        l["acc"] = max(0.0, l["acc"] - dt)
                    if l["stage"] and l["timer"] >= (10.0 - 0.3 * lv) * self.slack:
                        self._kill("lefty")

            # ---- Scrap Baby
            if "scrapbaby" in self.active:
                b = self.sb
                if b["stage"] == 0:
                    b["tick"] += dt
                    if b["tick"] >= 5.5:
                        b["tick"] = 0.0
                        if self._roll(lv):
                            b["side"] = _prand.choice(["left", "right"])
                            b["stage"] = 1
                            b["timer"] = 0.0
                            self._sfx("audio/scrape.wav", 0.8, self._pan(b["side"]))
                            self._cap("(scraping, from the %s vent)" % b["side"], 2.0)
                else:
                    b["timer"] += dt
                    if b["stage"] == 1 and b["timer"] >= 5.0 * self.slack:
                        b["stage"] = 2
                        b["timer"] = 0.0
                        self._sfx("audio/hiss.wav", 0.8, self._pan(b["side"]))
                        self._cap("(she's at the %s vent. Play the lure)" % b["side"], 2.0)
                    elif b["stage"] == 2 and b["timer"] >= (8.0 - 0.25 * lv) * self.slack:
                        self._kill("scrapbaby")

            # ---- Molten Freddy
            if "moltenfreddy" in self.active:
                m = self.mf
                if m["stage"] == 0:
                    m["tick"] += dt
                    if m["tick"] >= 6.0:
                        m["tick"] = 0.0
                        if self._roll(lv):
                            m["side"] = _prand.choice(["left", "right"])
                            m["stage"] = 1
                            m["timer"] = 0.0
                            m["acc"] = 0.0
                            self._sfx("audio/hiss.wav", 0.7, self._pan(m["side"]))
                            self._cap("(a wet hiss, from the %s vent)" % m["side"], 2.0)
                else:
                    here = self.view == m["side"]
                    need = 1.0 if m["stage"] == 1 else 1.8
                    if here and act:
                        m["acc"] += dt
                        if m["acc"] >= need:
                            m["stage"] = 0
                            m["tick"] = 0.0
                            m["acc"] = 0.0
                            self._sfx("audio/shock.wav", 0.6, self._pan(m["side"]))
                            self._cap("(the shutter slams)", 1.2)
                    else:
                        m["acc"] = max(0.0, m["acc"] - dt)
                        m["timer"] += dt
                        if m["stage"] == 1 and m["timer"] >= 6.0 * self.slack:
                            m["stage"] = 2
                            m["timer"] = 0.0
                            self._sfx("audio/hiss.wav", 0.9, self._pan(m["side"]))
                        elif m["stage"] == 2 and m["timer"] >= (6.0 - 0.2 * lv) * self.slack:
                            self._kill("moltenfreddy")

            if self.dead_by and self.t - self.dead_at >= 0.05:
                self.result = "dead:" + self.dead_by
            elif self.t >= self.length:
                self.result = "win"

        ## Developer-only autoplayer for automated tests.
        def _bot(self):
            self.light = self.act = False
            s, l, b, m = self.sc, self.lf, self.sb, self.mf
            if "moltenfreddy" in self.active and m["stage"] >= 1 and (m["stage"] >= 2 or s["stage"] < 3):
                self._goto(m["side"])
                self.act = True
                return
            if s["stage"] >= 3:
                self._goto("front")
                self.light = True
                return
            if "lefty" in self.active and l["stage"] == 1:
                self._goto("front")
                self.act = True
                return
            if "scrapbaby" in self.active and b["stage"] >= 1 and m["stage"] == 0:
                self.use_lure()
            if s["stage"] >= 1:
                self._goto("front")
                self.light = True
                return
            self._goto("desk")

        # -------------------------------------------------------------- render
        def _btn(self, rv, r, label, active, st, at):
            w, h = r[2] - r[0], r[3] - r[1]
            rv.blit(renpy.render(Solid("#c8102e" if active else "#1a1012d8"), w, h, st, at), (r[0], r[1]))
            t = renpy.render(Text(label, size=32, bold=True, color="#ffffff" if active else "#bbbbbb"), w, h, st, at)
            rv.blit(t, (r[0] + (w - t.width) / 2, r[1] + (h - t.height) / 2))

        def _full(self, rv, d, st, at):
            rv.blit(renpy.render(d, self.W, self.H, st, at), (0, 0))

        def _sprite(self, rv, key, zoom, x, ybottom, st, at, alpha=1.0):
            d = Transform(self.spr[key], zoom=zoom, alpha=alpha)
            r = renpy.render(d, self.W, self.H, st, at)
            rv.blit(r, (int(x - r.width / 2), int(ybottom - r.height)))

        def render(self, width, height, st, at):
            dt = 0.0 if self.last_st is None else max(0.0, min(0.1, st - self.last_st))
            self.last_st = st
            if self.result is None:
                self._update(dt)
            rv = renpy.Render(self.W, self.H)
            light, act = self._light_on(), self._act_on()
            s, l, b, m = self.sc, self.lf, self.sb, self.mf

            if self.moving > 0:
                self._full(rv, self.black, st, at)
            elif self.view == "desk":
                self._full(rv, self.bg_desk, st, at)
                self._full(rv, self.dim, st, at)
                for r, lab in ((self.R_LEFT, "LEFT VENT"), (self.R_FRONT, "FRONT HALL"), (self.R_RIGHT, "RIGHT VENT")):
                    t = renpy.render(Text(lab, size=26, color="#ffffff55"), 400, 60, st, at)
                    rv.blit(t, ((r[0] + r[2]) / 2 - t.width / 2, r[1] + 16))
                ## Motion detector: amber = something at the front, red = close
                col = "#2a2a2a" if s["stage"] == 0 else ("#e8a020" if s["stage"] == 1 else "#e01830")
                rv.blit(renpy.render(Solid("#101010"), 360, 130, st, at), (40, 40))
                rv.blit(renpy.render(Solid(col), 330, 40, st, at), (55, 100))
                t = renpy.render(Text("MOTION", size=30, bold=True, color="#cccccc"), 340, 50, st, at)
                rv.blit(t, (55, 52))
            elif self.view == "front":
                self._full(rv, self.bg_front, st, at)
                if light:
                    if s["stage"] >= 1:
                        z = {1: 0.35, 2: 0.65, 3: 1.0}[s["stage"]]
                        self._sprite(rv, "scraptrap", z, 960, 640 + 540 * (z - 0.35) / 0.65 + 120, st, at)
                    if l["stage"] == 1 and "lefty" in self.active:
                        self._sprite(rv, "lefty", 0.7, 520, 1000, st, at, 0.9)
                else:
                    self._full(rv, self.dark, st, at)
                    if l["stage"] == 1 and "lefty" in self.active:
                        ## Lefty is faintly visible: you can hear and sort of see him
                        self._sprite(rv, "lefty", 0.7, 520, 1000, st, at, 0.25)
            else:
                side = self.view
                if side == "left":
                    self._full(rv, self.bg_shut_l if act else self.bg_vent_l, st, at)
                else:
                    self._full(rv, self.bg_shut_r if act else self.bg_vent_r, st, at)
                if not act:
                    if "scrapbaby" in self.active and b["side"] == side and b["stage"] > 0:
                        self._sprite(rv, "scrapbaby", 0.3 if b["stage"] == 1 else 0.6, 960, 880 if b["stage"] == 1 else 1020, st, at, 0.7 if b["stage"] == 1 else 1.0)
                    if "moltenfreddy" in self.active and m["side"] == side and m["stage"] > 0:
                        self._sprite(rv, "moltenfreddy", 0.3 if m["stage"] == 1 else 0.6, 960, 880 if m["stage"] == 1 else 1020, st, at, 0.7 if m["stage"] == 1 else 1.0)
                if not light:
                    self._full(rv, self.dim, st, at)
                else:
                    pass

            if self.lure_flash > 0:
                rv.blit(renpy.render(Solid("#ffd23f30"), self.W, self.H, st, at), (0, 0))

            # ---- HUD
            hour = int(self.t / (self.length / 6.0))
            clock = "12 AM" if hour == 0 else "%d AM" % min(hour, 6)
            t = renpy.render(Text("%s\nNight %d" % (clock, self.night), size=40, bold=True, color="#dddddd", text_align=1.0,
                                  outlines=[(2, "#000", 0, 0)]), 400, 200, st, at)
            rv.blit(t, (self.W - t.width - 40, 30))
            if self.caption and self.t < self.caption_until:
                t = renpy.render(Text(self.caption, size=30, italic=True, color="#cfcfcf", outlines=[(2, "#000", 0, 0)]), 1400, 80, st, at)
                rv.blit(t, (self.W / 2 - t.width / 2, 780))
            if self.view != "desk":
                self._btn(rv, self.B_BACK, "BACK", False, st, at)
                self._btn(rv, self.B_LIGHT, "HOLD: LIGHT", light, st, at)
                self._btn(rv, self.B_ACT, "HOLD: SHOCK" if self.view == "front" else "HOLD: SHUTTER", act, st, at)
            lab = "AUDIO LURE" if self.lure_cd <= 0 else "LURE %ds" % (int(self.lure_cd) + 1)
            self._btn(rv, self.B_LURE, lab, self.lure_cd <= 0 and self.lure_flash > 0, st, at)

            if self.result is not None:
                renpy.timeout(0)
            renpy.redraw(self, 0)
            return rv

        # --------------------------------------------------------------- input
        def event(self, ev, x, y, st):
            if self.result is not None:
                return self.result
            if ev.type == pygame.KEYDOWN or ev.type == pygame.KEYUP:
                down = ev.type == pygame.KEYDOWN
                k = ev.key
                if k in (pygame.K_f, pygame.K_LSHIFT, pygame.K_RSHIFT):
                    self.light = down
                elif k == pygame.K_SPACE:
                    self.act = down
                elif down and k == pygame.K_e:
                    self.use_lure()
                elif down and k in (pygame.K_a, pygame.K_LEFT):
                    self._goto("left")
                elif down and k in (pygame.K_d, pygame.K_RIGHT):
                    self._goto("right")
                elif down and k in (pygame.K_w, pygame.K_UP):
                    self._goto("front")
                elif down and k in (pygame.K_s, pygame.K_DOWN, pygame.K_BACKSPACE):
                    self._goto("desk")
                raise renpy.IgnoreEvent()
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if _rect_hit(self.B_LURE, x, y):
                    self.use_lure()
                elif self.view == "desk":
                    for r, v in ((self.R_LEFT, "left"), (self.R_FRONT, "front"), (self.R_RIGHT, "right")):
                        if _rect_hit(r, x, y):
                            self._goto(v)
                            break
                else:
                    if _rect_hit(self.B_BACK, x, y):
                        self._goto("desk")
                    elif _rect_hit(self.B_LIGHT, x, y):
                        self.mouse_light = True
                    elif _rect_hit(self.B_ACT, x, y):
                        self.mouse_act = True
                raise renpy.IgnoreEvent()
            if ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
                self.mouse_light = self.mouse_act = False
                raise renpy.IgnoreEvent()
            return None

        def visit(self):
            return []


    ## ------------------------------------------------------------ salvage
    class SalvageGame(renpy.Displayable):
        W, H = 1920, 1080

        def __init__(self, key, difficulty=1.0, length=24.0, **kw):
            super(SalvageGame, self).__init__(**kw)
            self.key = key
            self.length = float(getattr(store, "_salv_len", length))
            self.win = max(0.75, 1.35 / difficulty)
            if persistent.assist_mode:
                self.win *= 1.4
            if getattr(store, "chapter_ease", False):
                self.win *= 1.1
            self.t = 0.0
            self.last_st = None
            self.strikes = 0
            self.events = []
            x = 2.0
            while x < self.length - 2.5:
                self.events.append(dict(at=x, done=False))
                x += _prand.uniform(2.6, 4.0)
            self.cur = None
            self.flash = 0.0
            self.msg = ""
            self.result = None
            self.img = renpy.displayable(key + " broken")
            self.bg = renpy.displayable("bg pz_salvage")

        def _strike(self, why):
            self.strikes += 1
            self.flash = 0.5
            self.msg = why
            renpy.music.play("audio/hiss.wav", channel="pzsfx", relative_volume=0.8)
            if self.strikes >= 3:
                self.result = "fail"

        def _shock(self):
            if self.result is not None:
                return
            if self.cur is not None and not self.cur["done"]:
                self.cur["done"] = True
                self.cur = None
                self.msg = "Good shock"
                self.flash = 0.0
                renpy.music.play("audio/shock.wav", channel="pzsfx")
            else:
                self._strike("Too early")

        def render(self, width, height, st, at):
            dt = 0.0 if self.last_st is None else max(0.0, min(0.1, st - self.last_st))
            self.last_st = st
            if self.result is None:
                self.t += dt
                if self.flash > 0:
                    self.flash -= dt
                if self.cur is None:
                    for e in self.events:
                        if not e["done"] and self.t >= e["at"]:
                            self.cur = e
                            renpy.music.play("audio/check_alert.wav", channel="pzsfx")
                            break
                elif self.t > self.cur["at"] + self.win:
                    self.cur["done"] = True
                    self.cur = None
                    self._strike("Too late")
                if config.developer and getattr(store, "_autohit", False) and not getattr(store, "_salvbad", False) and self.cur is not None \
                        and self.t >= self.cur["at"] + 0.3:
                    self._shock()
                if self.result is None and self.t >= self.length:
                    self.result = "pass"
            rv = renpy.Render(self.W, self.H)
            rv.blit(renpy.render(self.bg, self.W, self.H, st, at), (0, 0))
            rv.blit(renpy.render(Solid("#000000a0"), self.W, self.H, st, at), (0, 0))
            spr = renpy.render(Transform(self.img, zoom=0.9), self.W, self.H, st, at)
            rv.blit(spr, (int(self.W / 2 - spr.width / 2), int(self.H - spr.height)))
            if self.cur is not None:
                ## glowing eyes
                for ex in (885, 1035):
                    rv.blit(renpy.render(Solid("#ff2020"), 38, 18, st, at), (ex, 235))
                rv.blit(renpy.render(Solid("#ff202040"), self.W, self.H, st, at), (0, 0))
            if self.flash > 0:
                rv.blit(renpy.render(Solid("#ff000050"), self.W, self.H, st, at), (0, 0))
            ## HUD
            frac = min(1.0, self.t / self.length)
            rv.blit(renpy.render(Solid("#222"), 800, 22, st, at), (560, 50))
            rv.blit(renpy.render(Solid("#c8102e"), max(1, int(800 * frac)), 22, st, at), (560, 50))
            t = renpy.render(Text("STRIKES: " + "X " * self.strikes + "_ " * (3 - self.strikes), size=44, bold=True,
                                  color="#ffffff", outlines=[(2, "#000", 0, 0)]), 800, 80, st, at)
            rv.blit(t, (self.W / 2 - t.width / 2, 90))
            t = renpy.render(Text(self.msg, size=40, color="#e8e8e8", outlines=[(2, "#000", 0, 0)]), 800, 80, st, at)
            rv.blit(t, (self.W / 2 - t.width / 2, 160))
            t = renpy.render(Text("Eyes glow: SHOCK now (Space or click)", size=30, color="#9a9aa2"), 1000, 60, st, at)
            rv.blit(t, (self.W / 2 - t.width / 2, 990))
            if self.result is not None:
                renpy.timeout(0)
            renpy.redraw(self, 0)
            return rv

        def event(self, ev, x, y, st):
            if self.result is not None:
                return self.result
            if (ev.type == pygame.KEYDOWN and ev.key in (pygame.K_SPACE, pygame.K_RETURN)) or \
                    (ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1):
                self._shock()
                raise renpy.IgnoreEvent()
            return None

        def visit(self):
            return []


screen pizzeria_night(night, active):
    modal True
    key "game_menu" action NullAction()
    key "hide_windows" action NullAction()
    key "skip" action NullAction()
    key "toggle_skip" action NullAction()
    key "rollback" action NullAction()
    key "dismiss" action NullAction()
    add PizzeriaNight(night=night, active=active)


screen salvage_game(key, difficulty):
    modal True
    zorder 200
    key "game_menu" action NullAction()
    key "hide_windows" action NullAction()
    key "skip" action NullAction()
    key "toggle_skip" action NullAction()
    key "rollback" action NullAction()
    key "dismiss" action NullAction()
    add SalvageGame(key, difficulty)


## ---------------------------------------------------------------- HUD (day)
screen pz_hud():
    zorder 50
    frame:
        xalign 0.99 yalign 0.02
        padding (24, 12)
        background "#000000b0"
        vbox:
            text "DAY [c6_day] of 5" size 34 bold True color "#eeeeee"
            text "COINS: [coins]" size 34 bold True color "#ffd23f"


screen pz_intro():
    modal True
    add Solid("#000000f0")
    vbox:
        align (0.5, 0.45)
        spacing 18
        xsize 1500
        text "HOW CHAPTER 6 WORKS" size 64 bold True color "#c8102e" xalign 0.5
        null height 6
        text "{b}Days:{/b} a shop with two tabs. {b}Income{/b} (stage, ball pit, arcade, decorations, animatronics) pays you coins after every night. {b}Repair{/b} has salvage retries and repairs. Buy what you like until you can't afford anything, or press {b}Continue{/b} for the night." size 30 color "#dddddd"
        text "{b}Work{/b} once a day for quick coins. The {b}arcade{/b} (Flappy and Dino) pays a little too." size 30 color "#dddddd"
        text "{b}Nights:{/b} real time, {b}5 minutes{/b}. Scraptrap is always coming. You can't repair him. You can only hold him off." size 30 color "#dddddd"
        text "{b}Salvage:{/b} at 6 AM after Nights 1 to 3, something drags itself in. Shock its glowing eyes at the right moment. Fail and it {b}comes back every night{/b}. A salvage is never death. You can pay to retry." size 30 color "#dddddd"
        text "{b}Repair:{/b} four skill checks (arms, legs, face, full repair). Fail one and you die, so save in the day." size 30 color "#dddddd"
        text "{b}Retry Night{/b} is available if you die at night." size 30 color "#dddddd"
        null height 16
        textbutton "Got it" action Return() xalign 0.5 text_size 46


screen pz_controls():
    modal True
    add Solid("#000000f0")
    vbox:
        align (0.5, 0.45)
        spacing 18
        xmaximum 1500
        text "HOW TO SURVIVE" size 64 bold True color "#c8102e" xalign 0.5
        null height 10
        text "{b}Motion detector (desk):{/b} amber means something is at the front. Red means it's close." size 30 color "#dddddd"
        text "{b}Scraptrap (front hall):{/b} hold the {b}light{/b} on him and he backs off. Always. Keep an eye on the detector." size 30 color "#dddddd"
        text "{b}Scrap Baby (vents):{/b} scraping from a side means she's coming. When she reaches the grate, play the {b}audio lure{/b}." size 30 color "#dddddd"
        text "{b}Molten Freddy (vents):{/b} hold the {b}shutter{/b} at his vent until he leaves. {b}Never use the lure near him.{/b}" size 30 color "#dddddd"
        text "{b}Lefty (front hall):{/b} the light does nothing. Hold {b}shock{/b} on him until he backs off." size 30 color "#dddddd"
        null height 10
        if renpy.variant("touch"):
            text "Tap a vent or the hall to go there. Hold LIGHT or SHOCK / SHUTTER. Tap LURE for the audio lure. Tap BACK to return to the desk." size 28 color "#9a9aa2"
        else:
            text "A / D: left / right vent · W: front hall · S: desk · F or Shift: light · Space: shock / shutter · E: audio lure" size 28 color "#9a9aa2"
        text "Play with sound on. Sounds come from the left or right. Assist Mode adds captions and more reaction time." size 28 color "#9a9aa2"
        null height 20
        textbutton "I'm ready" action Return() xalign 0.5 text_size 48


screen salvage_intro():
    modal True
    add Solid("#000000f0")
    vbox:
        align (0.5, 0.45)
        spacing 20
        xsize 1400
        text "SALVAGE" size 70 bold True color "#c8102e" xalign 0.5
        text "Something's been dragged into the salvage room. Don't let it get loose." size 34 color "#eeeeee" xalign 0.5
        null height 6
        text "• Its eyes will {b}glow red{/b} with an alert sound. {b}Shock it{/b} (Space or click) while they glow." size 30 color "#dddddd"
        text "• Shock too early or too late and that's a {b}strike{/b}. Three strikes and you fail." size 30 color "#dddddd"
        text "• Last about 24 seconds with fewer than 3 strikes and it's safe for good." size 30 color "#dddddd"
        text "• Fail, and it will {b}show up every night{/b}. You can pay coins to try again in the day. This is never death." size 30 color "#dddddd"
        null height 16
        textbutton "Start" action Return() xalign 0.5 text_size 48


## ---------------------------------------------------------------- the shop
screen pz_shop():
    modal True
    add "bg pz_day"
    add Solid("#000000d0")
    ## ---- top bar
    frame:
        xfill True
        ysize 110
        padding (40, 20)
        background "#000000"
        hbox:
            spacing 70
            yalign 0.5
            text "DAY [c6_day] of 5" size 44 bold True color "#eeeeee"
            text "COINS: [coins]" size 44 bold True color "#ffd23f"
            text "INCOME PER NIGHT: [c6_inc_total()]" size 44 bold True color "#7cff9a"
    ## ---- tabs
    hbox:
        xpos 60
        ypos 130
        spacing 20
        textbutton "INCOME" action SetVariable("c6_tab", "income") text_size 44 text_bold True text_color ("#ffffff" if c6_tab == "income" else "#888888") text_hover_color "#ffffff"
        textbutton "REPAIR" action SetVariable("c6_tab", "repair") text_size 44 text_bold True text_color ("#ffffff" if c6_tab == "repair" else "#888888") text_hover_color "#ffffff"
    viewport:
        xpos 60
        ypos 210
        xsize 1800
        ysize 690
        scrollbars "vertical"
        mousewheel True
        draggable True
        vbox:
            spacing 14
            xsize 1740
            if c6_tab == "income":
                hbox:
                    spacing 30
                    textbutton "WORK A SHIFT (once a day)" action Return("work") sensitive (not c6_worked) text_size 36 text_bold True text_color "#ffffff" text_insensitive_color "#555555" text_hover_color "#ffd23f"
                    if c6_lv["arcade"] >= 1:
                        textbutton "PLAY THE ARCADE (paid today: [c6_arc_today] of [C6_ARC_CAP])" action Return("arcade") text_size 36 text_bold True text_color "#ffffff" text_hover_color "#ffd23f"
                for r in c6_rows():
                    frame:
                        xfill True
                        padding (24, 14)
                        background "#1a1012"
                        hbox:
                            xfill True
                            vbox:
                                xsize 1180
                                spacing 4
                                text ("%s   (%s)" % (r["title"], r["lvtxt"])) size 36 bold True color "#eeeeee"
                                if r["maxed"]:
                                    text "Maxed out." size 28 color "#7cff9a"
                                else:
                                    text r["desc"] size 26 color "#bbbbbb"
                                    text ("Income per night: [r['now']] -> [r['new']]   (+%d)" % (r["new"] - r["now"])) size 30 color "#7cff9a"
                                    if r["extra"]:
                                        text r["extra"] size 24 color "#ffb347"
                                    if r["why"]:
                                        text r["why"] size 26 color "#ff5a6e"
                            if not r["maxed"]:
                                textbutton ("BUY  %d" % r["cost"]):
                                    action Return(("buy", r["cat"]))
                                    sensitive (r["afford"] and not r["why"])
                                    yalign 0.5
                                    xalign 1.0
                                    text_size 42
                                    text_bold True
                                    text_color "#ffd23f"
                                    text_insensitive_color "#555555"
            else:
                text "Salvaged animatronics that got loose will attack every night until you deal with them. Retrying a salvage costs [C6_RETRY] coins." size 28 color "#bbbbbb"
                for k in SALV_ORDER:
                    frame:
                        xfill True
                        padding (24, 14)
                        background "#1a1012"
                        hbox:
                            xfill True
                            vbox:
                                xsize 900
                                spacing 4
                                text ANIM[k]["name"] size 38 bold True color "#eeeeee"
                                if c6[k] is None:
                                    text "Not salvaged yet. It shows up at 6 AM on Night [SALV_ORDER.index(k) + 1]." size 28 color "#bbbbbb"
                                elif c6[k] == "failed":
                                    text "Loose. It attacks every night." size 28 color "#ff5a6e"
                                elif c6[k] == "passed":
                                    text "Salvaged. It won't attack." size 28 color "#7cff9a"
                                else:
                                    text "Repaired. It's on your side." size 28 color "#7cff9a"
                            if c6[k] == "failed":
                                vbox:
                                    xalign 1.0
                                    yalign 0.5
                                    spacing 8
                                    textbutton ("RETRY SALVAGE  %d" % C6_RETRY) action Return(("retry", k)) sensitive (coins >= C6_RETRY) text_size 38 text_bold True text_color "#ffd23f" text_insensitive_color "#555555"
                                    textbutton ("REPAIR  from %d" % C6[k]["cost"]) action Return(("repair", k)) sensitive (coins >= C6[k]["cost"]) text_size 38 text_bold True text_color "#ffd23f" text_insensitive_color "#555555"
    ## ---- bottom bar
    textbutton "How Chapter 6 works" action Return("help") xpos 60 ypos 960 text_size 30 text_color "#9a9aa2" text_hover_color "#ffffff"
    textbutton "CONTINUE TO NIGHT >" action Return("go") xalign 0.98 yalign 0.97 text_size 54 text_bold True text_color "#ff4060" text_hover_color "#ffffff"
