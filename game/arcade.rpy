## =============================================================================
## Chapter 6 arcade: four small games for fun. Each point in Flappy is 1 coin.
## Every 100 points in Dino is 1 coin. The arcade pays at most C6_ARC_CAP a day.
## All art here is drawn from plain shapes, so it can be restyled later.
## Flappy Parrot: the bird is Rockstar Foxy's bird, and the obstacles are decorations.
## Dino: a retexture of the offline dino game (art still to be decided).
## =============================================================================

init -4 python:
    import random as _arand
    import pygame_sdl2 as pygame

    class _ArcadeBase(renpy.Displayable):
        W, H = 1920, 1080

        def __init__(self, **kw):
            super(_ArcadeBase, self).__init__(**kw)
            self.last_st = None
            self.t = 0.0
            self.over = False
            self.over_at = 0.0
            self.result = None
            self.pressed = False
            self.held = False
            self.low = False
            self.duck_key = False

        def _rect(self, rv, color, x, y, w, h, st, at):
            if w <= 0 or h <= 0:
                return
            rv.blit(renpy.render(Solid(color), int(w), int(h), st, at), (int(x), int(y)))

        def _text(self, rv, s, size, color, x, y, st, at, center=True):
            t = renpy.render(Text(s, size=size, bold=True, color=color, outlines=[(2, "#000", 0, 0)]), self.W, 200, st, at)
            rv.blit(t, (int(x - t.width / 2) if center else int(x), int(y)))

        def event(self, ev, x, y, st):
            if self.result is not None:
                return self.result
            jump = (pygame.K_SPACE, pygame.K_UP, pygame.K_RETURN, pygame.K_w)
            duck = (pygame.K_DOWN, pygame.K_s)
            if ev.type == pygame.KEYUP:
                if ev.key in duck:
                    self.duck_key = False
                if ev.key in jump:
                    self.held = False
                    self.low = False
                return None
            if ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
                self.held = False
                self.low = False
                return None
            if ev.type == pygame.KEYDOWN and ev.key in duck and not self.over:
                self.duck_key = True
                raise renpy.IgnoreEvent()
            if (ev.type == pygame.KEYDOWN and ev.key in jump) or \
                    (ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1):
                if self.over:
                    if self.t - self.over_at > 0.7:
                        self.result = int(self.score)
                        renpy.timeout(0)
                else:
                    self.pressed = True
                    self.held = True
                    self.low = (ev.type == pygame.MOUSEBUTTONDOWN and y > 760)
                raise renpy.IgnoreEvent()
            return None

        def visit(self):
            return []

    class FlappyGame(_ArcadeBase):
        BX = 560
        BW, BH = 64, 48
        GAP = 300
        SPEED = 420.0

        def __init__(self, **kw):
            super(FlappyGame, self).__init__(**kw)
            self.y = 480.0
            self.vy = 0.0
            self.pipes = []
            self.spawn = 0.4
            self.score = 0
            self.started = False

        def _flap(self):
            self.vy = -620.0
            self.started = True

        def render(self, width, height, st, at):
            dt = 0.0 if self.last_st is None else max(0.0, min(0.05, st - self.last_st))
            self.last_st = st
            self.t += dt
            if self.result is None and not self.over:
                if config.developer and getattr(store, "_autohit", False):
                    tgt = 540
                    for p in self.pipes:
                        if p[0] + 90 > self.BX:
                            tgt = p[1] + 190
                            break
                    if not self.started or self.y > tgt:
                        self.pressed = True
                if self.pressed:
                    self._flap()
                self.pressed = False
                if self.started:
                    self.vy += 1900.0 * dt
                    self.y += self.vy * dt
                    self.spawn -= dt
                    if self.spawn <= 0:
                        self.spawn = 1.7
                        self.pipes.append([self.W + 40, _arand.randint(250, 700), False])
                    for p in self.pipes:
                        p[0] -= self.SPEED * dt
                        if not p[2] and p[0] + 90 < self.BX:
                            p[2] = True
                            self.score += 1
                    self.pipes = [p for p in self.pipes if p[0] > -150]
                    top, bot = self.y, self.y + self.BH
                    if bot > 950 or top < 0:
                        self.over, self.over_at = True, self.t
                    for p in self.pipes:
                        if self.BX + self.BW > p[0] and self.BX < p[0] + 90:
                            if top < p[1] or bot > p[1] + self.GAP:
                                self.over, self.over_at = True, self.t
            rv = renpy.Render(self.W, self.H)
            self._rect(rv, "#1b1030", 0, 0, self.W, self.H, st, at)
            self._rect(rv, "#2a1a46", 0, 560, self.W, 400, st, at)
            self._rect(rv, "#3b2a24", 0, 950, self.W, 130, st, at)
            ## obstacles: party decorations. A banner column with colored pennants
            for p in self.pipes:
                x = p[0]
                for (yy, hh) in ((0, p[1]), (p[1] + self.GAP, 950 - (p[1] + self.GAP))):
                    self._rect(rv, "#7a2038", x, yy, 90, hh, st, at)
                    self._rect(rv, "#e8c040", x, yy, 14, hh, st, at)
                    self._rect(rv, "#e8c040", x + 76, yy, 14, hh, st, at)
                    for k in range(0, int(hh), 60):
                        self._rect(rv, "#3fa8ff" if (k // 60) % 2 else "#ff4fa8", x + 18, yy + k + 12, 54, 30, st, at)
            ## the bird (placeholder shapes)
            self._rect(rv, "#e6b020", self.BX, self.y, self.BW, self.BH, st, at)
            self._rect(rv, "#ff6a2a", self.BX + self.BW, self.y + 16, 22, 14, st, at)
            self._rect(rv, "#ffffff", self.BX + 40, self.y + 8, 14, 14, st, at)
            self._rect(rv, "#000000", self.BX + 46, self.y + 12, 6, 6, st, at)
            self._text(rv, "SCORE: %d" % self.score, 70, "#ffffff", self.W / 2, 40, st, at)
            if not self.started:
                self._text(rv, "Click, tap or press SPACE to flap", 44, "#dddddd", self.W / 2, 840, st, at)
            if self.over:
                self._text(rv, "GAME OVER", 120, "#ff4060", self.W / 2, 340, st, at)
                self._text(rv, "%d coins. Click to leave." % self.score, 44, "#ffffff", self.W / 2, 500, st, at)
                if config.developer and getattr(store, "_autohit", False) and self.t - self.over_at > 0.8:
                    self.result = int(self.score)
            if self.result is not None:
                renpy.timeout(0)
            renpy.redraw(self, 0)
            return rv

    class DinoGame(_ArcadeBase):
        ## AFTON RUN: the offline dino game. Purple Guy runs, ghost kids are the
        ## cacti, the Puppet floats in where the birds were (duck under the low ones).
        GROUND = 800
        PX = 400
        PW, PH, DH = 64, 96, 52

        def __init__(self, **kw):
            super(DinoGame, self).__init__(**kw)
            self.y = 0.0
            self.vy = 0.0
            self.obs = []
            self.next_obs = 1.0
            self.speed = 520.0
            self.score = 0.0
            self.ducking = False

        def _ghost(self, rv, x, y, w, h, st, at):
            self._rect(rv, "#dfe8f5", x, y, w, h - 10, st, at)
            self._rect(rv, "#dfe8f5", x + 4, y - 8, w - 8, 10, st, at)
            for k in range(3):
                self._rect(rv, "#dfe8f5", x + k * (w / 3.0), y + h - 12, w / 3.0 - 4, 12, st, at)
            self._rect(rv, "#101018", x + w * 0.2, y + h * 0.22, w * 0.2, h * 0.16, st, at)
            self._rect(rv, "#101018", x + w * 0.6, y + h * 0.22, w * 0.2, h * 0.16, st, at)
            self._rect(rv, "#101018", x + w * 0.38, y + h * 0.5, w * 0.24, h * 0.1, st, at)

        def _puppet(self, rv, x, y, st, at):
            self._rect(rv, "#101014", x + 20, y + 40, 12, 40, st, at)
            self._rect(rv, "#101014", x + 50, y + 40, 12, 40, st, at)
            self._rect(rv, "#f4f0e6", x + 8, y, 66, 46, st, at)
            self._rect(rv, "#e0485a", x + 12, y + 26, 14, 10, st, at)
            self._rect(rv, "#e0485a", x + 56, y + 26, 14, 10, st, at)
            self._rect(rv, "#101014", x + 20, y + 14, 12, 10, st, at)
            self._rect(rv, "#101014", x + 50, y + 14, 12, 10, st, at)

        def render(self, width, height, st, at):
            dt = 0.0 if self.last_st is None else max(0.0, min(0.05, st - self.last_st))
            self.last_st = st
            self.t += dt
            G = self.GROUND
            if self.result is None and not self.over:
                bot_duck = False
                if config.developer and getattr(store, "_autohit", False):
                    for o in self.obs:
                        if self.PX + self.PW < o[0] < self.PX + self.PW + self.speed * 0.27 and self.y == 0:
                            if o[3] == "p" and o[4] > 0:
                                bot_duck = True
                            elif o[3] == "g":
                                self.pressed = True
                low = self.duck_key or (self.held and self.low) or bot_duck
                self.ducking = low and self.y <= 0
                if self.pressed and self.y <= 0 and not self.low:
                    self.vy = 1100.0
                if self.low and self.pressed:
                    pass
                self.pressed = False
                self.vy -= (3200.0 + (4000.0 if low and self.y > 0 else 0.0)) * dt
                self.y = max(0.0, self.y + self.vy * dt)
                if self.y == 0 and self.vy < 0:
                    self.vy = 0.0
                self.speed = min(980.0, self.speed + 14.0 * dt)
                self.score += self.speed * dt / 25.0
                self.next_obs -= dt
                if self.next_obs <= 0:
                    if self.score > 150 and _arand.random() < 0.35:
                        ## the Puppet: kind "p", variant 1 = low (duck), 0 = high (run under)
                        low_one = _arand.choice([1, 1, 0])
                        self.obs.append([self.W + 40, 82, 80, "p", low_one])
                    else:
                        n = _arand.choice([1, 1, 2, 3])
                        self.obs.append([self.W + 40, 48 * n + 6 * (n - 1), _arand.choice([70, 90]), "g", n])
                    self.next_obs = _arand.uniform(1.0, 1.9) * (520.0 / self.speed) + 0.35
                ph = self.DH if self.ducking else self.PH
                ptop = G - ph - self.y
                pbot = G - self.y
                for o in self.obs:
                    o[0] -= self.speed * dt
                    if o[3] == "g":
                        otop, obot = G - o[2], G
                    elif o[4] == 1:
                        otop, obot = G - 130, G - 60
                    else:
                        otop, obot = G - 300, G - 220
                    if self.PX + self.PW - 8 > o[0] + 6 and self.PX + 8 < o[0] + o[1] - 6 and pbot - 6 > otop and ptop + 6 < obot:
                        self.over, self.over_at = True, self.t
                self.obs = [o for o in self.obs if o[0] > -200]
            rv = renpy.Render(self.W, self.H)
            self._rect(rv, "#e8e4d8", 0, 0, self.W, self.H, st, at)
            self._rect(rv, "#535353", 0, G, self.W, 6, st, at)
            self._rect(rv, "#d8d4c8", 0, G + 6, self.W, self.H, st, at)
            for o in self.obs:
                if o[3] == "g":
                    n = o[4]
                    for k in range(n):
                        self._ghost(rv, o[0] + k * 54, G - o[2], 48, o[2], st, at)
                else:
                    self._puppet(rv, o[0], G - (130 if o[4] == 1 else 300), st, at)
            ## Purple Guy (placeholder shapes)
            px, bot = self.PX, G - self.y
            if self.ducking:
                self._rect(rv, "#7a3fb0", px - 20, bot - 52, 100, 40, st, at)
                self._rect(rv, "#e8c8a0", px + 56, bot - 52, 28, 24, st, at)
                self._rect(rv, "#4a2070", px, bot - 12, 70, 12, st, at)
            else:
                self._rect(rv, "#7a3fb0", px, bot - 70, 64, 46, st, at)
                self._rect(rv, "#e8c8a0", px + 14, bot - 96, 36, 28, st, at)
                self._rect(rv, "#101010", px + 36, bot - 86, 8, 8, st, at)
                self._rect(rv, "#4a2070", px + 6, bot - 24, 20, 24, st, at)
                self._rect(rv, "#4a2070", px + 38, bot - 24 + (6 if int(self.t * 10) % 2 and self.y <= 0 else 0), 20, 24, st, at)
            self._text(rv, "%05d" % int(self.score), 60, "#535353", self.W - 300, 40, st, at)
            self._text(rv, "COINS: %d" % (int(self.score) // 100), 44, "#535353", 300, 40, st, at)
            if self.t < 3.0:
                self._text(rv, "AFTON RUN: tap or SPACE to jump. Hold DOWN (or the bottom of the screen) to duck.", 38, "#535353", self.W / 2, 300, st, at)
            if self.over:
                self._text(rv, "GAME OVER", 120, "#c03040", self.W / 2, 340, st, at)
                self._text(rv, "%d coins. Click to leave." % (int(self.score) // 100), 44, "#535353", self.W / 2, 500, st, at)
                if config.developer and getattr(store, "_autohit", False) and self.t - self.over_at > 0.8:
                    self.result = int(self.score)
            if self.result is not None:
                renpy.timeout(0)
            renpy.redraw(self, 0)
            return rv

    class FishingGame(_ArcadeBase):
        ## FISHING: hold to dive, let go to bob back up. Collect fish, dodge urchins.
        BX = 500
        TOP, BOTTOM = 330, 930
        SPEED = 430.0

        def __init__(self, **kw):
            super(FishingGame, self).__init__(**kw)
            self.y = 330.0
            self.vy = 0.0
            self.items = []
            self.spawn = 0.8
            self.score = 0
            self.dive = False

        def render(self, width, height, st, at):
            dt = 0.0 if self.last_st is None else max(0.0, min(0.05, st - self.last_st))
            self.last_st = st
            self.t += dt
            if self.result is None and not self.over:
                want = self.held
                if config.developer and getattr(store, "_autohit", False):
                    tgt = 600
                    for it in self.items:
                        if it[0] + 50 > self.BX and it[2] == "f":
                            tgt = it[1]
                            break
                    want = self.y < tgt
                    ## stay out of urchins
                    for it in self.items:
                        if it[2] == "u" and self.BX - 60 < it[0] < self.BX + 300 and abs(it[1] - self.y) < 90:
                            want = self.y < it[1]
                self.pressed = False
                self.vy += (1500.0 if want else -1100.0) * dt
                self.vy = max(-420.0, min(520.0, self.vy))
                self.y = max(self.TOP, min(self.BOTTOM, self.y + self.vy * dt))
                if self.y in (self.TOP, self.BOTTOM):
                    self.vy = 0.0
                self.spawn -= dt
                if self.spawn <= 0:
                    self.spawn = _arand.uniform(0.55, 1.0)
                    self.items.append([self.W + 40, _arand.randint(self.TOP + 20, self.BOTTOM - 20), _arand.choice(["f", "f", "u"])])
                keep = []
                for it in self.items:
                    it[0] -= self.SPEED * dt
                    hit = self.BX - 10 < it[0] + 44 and self.BX + 80 > it[0] and self.y - 10 < it[1] + 44 and self.y + 58 > it[1]
                    if hit and it[2] == "f":
                        self.score += 1
                        continue
                    if hit and it[2] == "u":
                        self.over, self.over_at = True, self.t
                    if it[0] > -100:
                        keep.append(it)
                self.items = keep
            rv = renpy.Render(self.W, self.H)
            self._rect(rv, "#7ec8f0", 0, 0, self.W, 330, st, at)
            self._rect(rv, "#1f6fb0", 0, 330, self.W, 620, st, at)
            self._rect(rv, "#174f80", 0, 600, self.W, 350, st, at)
            self._rect(rv, "#c8b078", 0, 950, self.W, 130, st, at)
            for it in self.items:
                if it[2] == "f":
                    self._rect(rv, "#ffb030", it[0], it[1] + 8, 44, 28, st, at)
                    self._rect(rv, "#ffb030", it[0] + 40, it[1] + 2, 14, 40, st, at)
                    self._rect(rv, "#000000", it[0] + 8, it[1] + 14, 6, 6, st, at)
                else:
                    self._rect(rv, "#2a1030", it[0] + 8, it[1] + 8, 32, 32, st, at)
                    self._rect(rv, "#2a1030", it[0], it[1] + 18, 48, 12, st, at)
                    self._rect(rv, "#2a1030", it[0] + 18, it[1], 12, 48, st, at)
            ## the duck (placeholder shapes)
            self._rect(rv, "#ffd820", self.BX, self.y + 12, 70, 40, st, at)
            self._rect(rv, "#ffd820", self.BX + 48, self.y, 30, 30, st, at)
            self._rect(rv, "#ff8a1a", self.BX + 78, self.y + 10, 20, 10, st, at)
            self._rect(rv, "#000000", self.BX + 62, self.y + 8, 6, 6, st, at)
            self._text(rv, "FISH: %d" % self.score, 70, "#ffffff", self.W / 2, 40, st, at)
            if self.t < 3.0:
                self._text(rv, "FISHING: hold to dive, let go to float up. Eat the fish, dodge the urchins.", 38, "#ffffff", self.W / 2, 160, st, at)
            if self.over:
                self._text(rv, "GAME OVER", 120, "#ff4060", self.W / 2, 400, st, at)
                self._text(rv, "%d coins. Click to leave." % self.score, 44, "#ffffff", self.W / 2, 560, st, at)
                if config.developer and getattr(store, "_autohit", False) and self.t - self.over_at > 0.8:
                    self.result = int(self.score)
            if self.result is not None:
                renpy.timeout(0)
            renpy.redraw(self, 0)
            return rv


screen flappy_game():
    modal True
    zorder 200
    key "game_menu" action NullAction()
    key "skip" action NullAction()
    key "toggle_skip" action NullAction()
    key "dismiss" action NullAction()
    add FlappyGame()


screen dino_game():
    modal True
    zorder 200
    key "game_menu" action NullAction()
    key "skip" action NullAction()
    key "toggle_skip" action NullAction()
    key "dismiss" action NullAction()
    add DinoGame()


screen fishing_game():
    modal True
    zorder 200
    key "game_menu" action NullAction()
    key "skip" action NullAction()
    key "toggle_skip" action NullAction()
    key "dismiss" action NullAction()
    add FishingGame()


## DUCK DIVE: a pool of fake ducks. Pick 3. The number on the bottom is your coins.
screen duck_dive():
    modal True
    zorder 200
    key "game_menu" action NullAction()
    key "skip" action NullAction()
    key "toggle_skip" action NullAction()
    key "dismiss" action NullAction()
    default nums = [renpy.random.choice([0, 0, 1, 1, 2, 3, 5, 5, 8, 10, 15, 25]) for _i in range(18)]
    default picked = []
    $ total = sum([nums[_i] for _i in picked])
    add Solid("#2a8fd0")
    add Solid("#1b6ea8") ypos 300
    text "DUCK DIVE" size 80 bold True color "#ffffff" outlines [(3, "#000", 0, 0)] xalign 0.5 ypos 30
    if len(picked) < 3:
        text "Pick a duck. Turn it over to see the number on the bottom. Picks left: [3 - len(picked)]" size 38 color "#ffffff" outlines [(2, "#000", 0, 0)] xalign 0.5 ypos 140
    else:
        text "That's [total] coins." size 56 color "#ffe860" outlines [(2, "#000", 0, 0)] xalign 0.5 ypos 140
    grid 6 3:
        xalign 0.5 ypos 260
        spacing 30
        for _i in range(18):
            $ _out = _i in picked
            button:
                xsize 260
                ysize 220
                background None
                sensitive (not _out and len(picked) < 3)
                action SetScreenVariable("picked", picked + [_i])
                add Solid("#ffd820" if not _out else "#e0b800") xysize (150, 90) xalign 0.5 ypos 70
                add Solid("#ffd820" if not _out else "#e0b800") xysize (64, 64) xpos 150 ypos 30
                add Solid("#ff8a1a") xysize (36, 18) xpos 214 ypos 56
                add Solid("#000000") xysize (10, 10) xpos 184 ypos 48
                if _out:
                    text "[nums[_i]]" size 64 bold True color "#c01030" outlines [(3, "#fff", 0, 0)] xalign 0.5 ypos 130
    if len(picked) >= 3:
        textbutton "LEAVE" action Return(total) xalign 0.5 ypos 940 text_size 60 text_bold True text_color "#ffffff" text_hover_color "#ffe860"
    if config.developer and getattr(store, "_autohit", False):
        timer 0.4 repeat True action If(len(picked) < 3, SetScreenVariable("picked", picked + [len(picked)]), Return(total))
