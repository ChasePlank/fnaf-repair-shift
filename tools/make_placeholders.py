"""Generates placeholder art and audio for Five Nights: Repair Shift.

Run from the repo root:  python3 tools/make_placeholders.py
Replace any file in game/images or game/audio with real art/sound using the
same filename and the game will pick it up automatically.
"""
import math
import os
import random
import struct
import wave

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "game", "images")
AUD = os.path.join(ROOT, "game", "audio")
os.makedirs(os.path.join(IMG, "bg"), exist_ok=True)
os.makedirs(os.path.join(IMG, "chars"), exist_ok=True)
os.makedirs(AUD, exist_ok=True)

W, H = 1920, 1080
random.seed(87)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(size, bold=False):
    try:
        return ImageFont.truetype(FONT_B if bold else FONT, size)
    except OSError:
        return ImageFont.load_default()


# ---------------------------------------------------------------- backgrounds

def gradient(top, bottom):
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return im


def finish(im, name, grain=18, vignette=0.75):
    # grain
    noise = Image.effect_noise((W, H), grain).convert("L")
    im = Image.blend(im, Image.merge("RGB", (noise, noise, noise)), 0.06)
    # vignette
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse([-W * 0.15, -H * 0.25, W * 1.15, H * 1.25], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(220))
    dark = Image.new("RGB", (W, H), (0, 0, 0))
    im = Image.composite(im, Image.blend(im, dark, vignette), mask)
    im.save(os.path.join(IMG, "bg", name + ".png"))


def checker_floor(d, horizon, c1, c2, rows=10):
    # perspective checkerboard floor, the classic pizzeria tile
    for r in range(rows):
        y0 = horizon + (H - horizon) * (r / rows) ** 1.6
        y1 = horizon + (H - horizon) * ((r + 1) / rows) ** 1.6
        n = 16
        for c in range(-n, n):
            def x(col, y):
                spread = (y - horizon) / (H - horizon) * 3.0 + 0.2
                return W / 2 + col * 120 * spread
            col = c1 if (r + c) % 2 == 0 else c2
            d.polygon([(x(c, y0), y0), (x(c + 1, y0), y0), (x(c + 1, y1), y1), (x(c, y1), y1)], fill=col)


def bg_exterior():
    im = gradient((5, 6, 18), (20, 18, 30))
    d = ImageDraw.Draw(im)
    for _ in range(140):
        x, y = random.randint(0, W), random.randint(0, 500)
        d.point((x, y), fill=(200, 200, 220))
    d.rectangle([0, 820, W, H], fill=(14, 14, 16))
    d.rectangle([360, 380, 1560, 830], fill=(32, 26, 24))
    d.polygon([(330, 380), (960, 250), (1590, 380)], fill=(26, 20, 20))
    d.rectangle([860, 600, 1060, 830], fill=(8, 8, 8))
    for x in (480, 1300):
        d.rectangle([x, 520, x + 160, 640], fill=(16, 16, 20))
        d.line([x, 520, x + 160, 640], fill=(50, 50, 55), width=4)
    d.rectangle([620, 410, 1300, 490], fill=(40, 10, 10))
    d.text((960, 450), "FREDDY FAZBEAR'S PIZZA", font=font(46, True), fill=(120, 40, 30), anchor="mm")
    finish(im, "exterior")


def bg_office():
    im = gradient((18, 20, 22), (8, 8, 9))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 120], fill=(12, 12, 12))
    # doorways
    for x0 in (40, 1560):
        d.rectangle([x0, 180, x0 + 320, 900], fill=(3, 3, 4))
        d.rectangle([x0 + 340 if x0 < 900 else x0 - 60, 480, x0 + 380 if x0 < 900 else x0 - 20, 560], fill=(120, 20, 20))
    # posters
    d.rectangle([520, 200, 760, 520], fill=(70, 50, 30))
    d.text((640, 360), "CELEBRATE!", font=font(30, True), fill=(30, 20, 10), anchor="mm")
    d.rectangle([1160, 220, 1380, 460], fill=(40, 40, 60))
    # desk + monitors
    d.rectangle([380, 760, 1540, H], fill=(36, 34, 30))
    for x0 in (560, 880, 1180):
        d.rectangle([x0, 560, x0 + 240, 760], fill=(20, 22, 20))
        d.rectangle([x0 + 18, 578, x0 + 222, 740], fill=(16, 40, 22))
    d.ellipse([1360, 640, 1480, 760], fill=(28, 28, 28))  # fan
    finish(im, "office")


def bg_dining():
    im = gradient((20, 14, 18), (10, 8, 10))
    d = ImageDraw.Draw(im)
    checker_floor(d, 620, (34, 32, 30), (10, 10, 10))
    for x in range(120, W, 260):
        d.polygon([(x, 0), (x + 60, 0), (x + 30, 160)], fill=(90, 20, 40) if x % 520 else (30, 50, 90))
    for x in (300, 960, 1620):
        d.rectangle([x - 260, 700, x + 260, 760], fill=(60, 60, 64))
        for k in range(-3, 4):
            d.polygon([(x + k * 70, 690), (x + k * 70 + 20, 640), (x + k * 70 + 40, 690)], fill=(70, 30, 40))
    finish(im, "dining")


def bg_stage():
    im = gradient((24, 10, 14), (6, 4, 6))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 90], fill=(70, 10, 16))
    for x in range(0, W, 90):
        d.ellipse([x, 50, x + 90, 130], fill=(70, 10, 16))
    d.text((960, 210), "* SHOW STAGE *", font=font(54, True), fill=(80, 70, 40), anchor="mm")
    d.rectangle([140, 780, 1780, 880], fill=(40, 26, 18))
    d.rectangle([140, 880, 1780, H], fill=(22, 14, 10))
    for i, x in enumerate(range(160, 1780, 70)):
        d.ellipse([x, 120 + (i % 2) * 20, x + 18, 138 + (i % 2) * 20], fill=(150, 130, 60) if i % 3 else (40, 40, 40))
    finish(im, "stage")


def bg_cove():
    im = gradient((14, 6, 22), (4, 2, 8))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 820, W, H], fill=(18, 12, 10))
    # curtains
    for side in (0, 1):
        for i in range(9):
            x = (i * 105) if side == 0 else W - (i + 1) * 105
            col = (60 + (i % 2) * 14, 20, 90 + (i % 2) * 20)
            d.rectangle([x, 0, x + 105, 860 - abs(4 - i) * 20], fill=col)
    for i in range(30):
        x = 220 + i * 50
        d.polygon([(x, 0), (x + 25, 40), (x + 50, 0)], fill=(80, 20, 120))
    d.rectangle([700, 180, 1220, 300], fill=(20, 8, 30))
    d.text((960, 240), "PIRATE COVE", font=font(52, True), fill=(160, 120, 40), anchor="mm")
    d.rectangle([810, 330, 1110, 420], fill=(110, 110, 110))
    d.text((960, 375), "SORRY! OUT OF ORDER", font=font(24, True), fill=(20, 20, 20), anchor="mm")
    finish(im, "cove")


def bg_kitchen():
    im = gradient((16, 18, 16), (6, 7, 6))
    d = ImageDraw.Draw(im)
    for y in range(0, 760, 80):
        for x in range(0, W, 80):
            d.rectangle([x + 2, y + 2, x + 78, y + 78], outline=(30, 34, 30), width=2)
    d.rectangle([0, 760, W, H], fill=(24, 24, 22))
    d.rectangle([180, 520, 900, 780], fill=(50, 52, 54))
    d.rectangle([1100, 300, 1600, 780], fill=(40, 42, 44))
    for i in range(4):
        d.ellipse([240 + i * 160, 480, 360 + i * 160, 540], fill=(30, 30, 30))
    finish(im, "kitchen")


def bg_parts():
    im = gradient((14, 14, 18), (4, 4, 6))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 820, W, H], fill=(16, 14, 12))
    d.rectangle([0, 0, W, 60], fill=(6, 6, 6))
    d.ellipse([880, 40, 1040, 90], fill=(190, 180, 120))
    beam = Image.new("L", (W, H), 0)
    ImageDraw.Draw(beam).polygon([(900, 70), (1020, 70), (1500, H), (420, H)], fill=60)
    beam = beam.filter(ImageFilter.GaussianBlur(40))
    im = Image.composite(Image.new("RGB", (W, H), (110, 105, 80)), im, beam)
    d = ImageDraw.Draw(im)
    # shelves with heads/parts
    for y in (220, 420, 620):
        d.rectangle([60, y, 520, y + 20], fill=(50, 40, 30))
        d.rectangle([1400, y, 1860, y + 20], fill=(50, 40, 30))
        for x in (100, 260, 400, 1440, 1600, 1740):
            d.ellipse([x, y - 100, x + 90, y], fill=(40, 34, 30))
            d.ellipse([x + 22, y - 70, x + 36, y - 56], fill=(10, 10, 10))
            d.ellipse([x + 54, y - 70, x + 68, y - 56], fill=(10, 10, 10))
    # workbench
    d.rectangle([560, 800, 1360, 860], fill=(66, 50, 34))
    d.text((960, 160), "PARTS & SERVICE", font=font(40, True), fill=(70, 70, 60), anchor="mm")
    finish(im, "parts", vignette=0.6)


def bg_menu():
    im = gradient((10, 4, 6), (0, 0, 0))
    d = ImageDraw.Draw(im)
    # four sets of eyes in the dark
    for i, (x, y, c) in enumerate([(1180, 380, (220, 220, 255)), (1400, 300, (255, 60, 60)),
                                   (1600, 420, (255, 220, 120)), (1340, 560, (255, 255, 255))]):
        glow = Image.new("L", (W, H), 0)
        g = ImageDraw.Draw(glow)
        g.ellipse([x - 40, y - 14, x + 4, y + 14], fill=255)
        g.ellipse([x + 46, y - 14, x + 90, y + 14], fill=255)
        glow = glow.filter(ImageFilter.GaussianBlur(14))
        im = Image.composite(Image.new("RGB", (W, H), c), im, glow)
        d = ImageDraw.Draw(im)
        d.ellipse([x - 28, y - 7, x - 8, y + 7], fill=c)
        d.ellipse([x + 58, y - 7, x + 78, y + 7], fill=c)
    finish(im, "menu", vignette=0.5)
    im2 = Image.open(os.path.join(IMG, "bg", "menu.png"))
    os.makedirs(os.path.join(ROOT, "game", "gui"), exist_ok=True)
    im2.save(os.path.join(ROOT, "game", "gui", "main_menu.png"))
    Image.new("RGB", (W, H), (6, 4, 5)).save(os.path.join(ROOT, "game", "gui", "game_menu.png"))


# ----------------------------------------------------------------- characters

CW, CH = 820, 1060

CHARS = {
    "freddy": dict(fur=(110, 66, 36), belly=(170, 120, 70), eye=(120, 170, 255), ears="round", hat=True,
                   tie=(20, 20, 20)),
    "bonnie": dict(fur=(80, 70, 150), belly=(150, 140, 200), eye=(230, 60, 120), ears="long", tie=(170, 20, 30)),
    "chica": dict(fur=(220, 180, 40), belly=(240, 220, 150), eye=(200, 60, 160), ears="feather", beak=True,
                  bib=True),
    "foxy": dict(fur=(150, 40, 30), belly=(200, 170, 130), eye=(255, 220, 80), ears="pointed", patch=True,
                 hook=True),
    "goldenfreddy": dict(fur=(185, 145, 40), belly=(215, 185, 110), eye=(255, 255, 255), ears="round", hat=True,
                         tie=(25, 25, 60), hollow=True),
    # ---- Chapter 2: Toys (shiny plastic, rosy cheeks)
    "toyfreddy": dict(fur=(150, 85, 40), belly=(225, 175, 110), eye=(110, 160, 255), ears="round", hat=True,
                      tie=(20, 20, 20), toy=True),
    "toybonnie": dict(fur=(80, 150, 230), belly=(235, 240, 255), eye=(60, 200, 90), ears="long", tie=(200, 30, 40),
                      toy=True),
    "toychica": dict(fur=(250, 210, 40), belly=(255, 235, 170), eye=(80, 150, 255), ears="feather", beak=True,
                     bib=True, toy=True),
    "mangle": dict(fur=(238, 238, 238), belly=(240, 140, 190), eye=(255, 220, 80), ears="pointed", tie=(200, 30, 60),
                   toy=True, mangle=True),
    # ---- Chapter 2: Withereds (the Chapter 1 crew, decayed further)
    "witheredfreddy": dict(fur=(90, 54, 30), belly=(140, 100, 60), eye=(120, 170, 255), ears="round", hat=True,
                           tie=(20, 20, 20), withered=True),
    "witheredbonnie": dict(fur=(64, 56, 120), belly=(120, 112, 160), eye=(255, 40, 40), ears="long",
                           tie=(140, 20, 30), withered=True, faceless=True),
    "witheredchica": dict(fur=(180, 148, 36), belly=(200, 180, 120), eye=(200, 60, 160), ears="feather", beak=True,
                          bib=True, withered=True),
    "witheredfoxy": dict(fur=(120, 34, 26), belly=(170, 140, 110), eye=(255, 220, 80), ears="pointed", patch=True,
                         hook=True, withered=True),
}

ENDO = (95, 95, 100)
ENDO_D = (55, 55, 60)


def endo_limb(d, pts, w=22):
    d.line(pts, fill=ENDO, width=w, joint="curve")
    for p in pts:
        d.ellipse([p[0] - w * 0.75, p[1] - w * 0.75, p[0] + w * 0.75, p[1] + w * 0.75], fill=ENDO_D)


def draw_char(key, stage):
    """stage: 0 broken, 1 arms fixed, 2 arms+legs fixed, 3 fully repaired"""
    c = CHARS[key]
    fur = c["fur"]
    if stage < 3:
        fur = tuple(int(v * 0.72) for v in fur)  # dusty
    belly = c["belly"] if stage == 3 else tuple(int(v * 0.7) for v in c["belly"])
    im = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = CW // 2
    tilt = 0 if stage == 3 else 18

    # ---- legs
    if stage >= 2:
        for s in (-1, 1):
            d.rounded_rectangle([cx + s * 110 - 60, 740, cx + s * 110 + 60, 980], 40, fill=fur)
            d.ellipse([cx + s * 110 - 90, 940, cx + s * 110 + 90, 1040], fill=fur)
    else:
        for s in (-1, 1):
            endo_limb(d, [(cx + s * 100, 760), (cx + s * 120, 880), (cx + s * 100 + (s * 40 if s > 0 else 0), 1000)])
        d.line([(cx + 60, 1000), (cx + 180, 1010)], fill=ENDO_D, width=10)

    # ---- torso
    d.rounded_rectangle([cx - 190, 420, cx + 190, 790], 120, fill=fur)
    d.ellipse([cx - 130, 500, cx + 130, 770], fill=belly)
    if c.get("bib"):
        d.rounded_rectangle([cx - 120, 520, cx + 120, 700], 30, fill=(245, 245, 240) if stage == 3 else (150, 150, 140))
        d.text((cx, 580), "LET'S", font=font(36, True), fill=(200, 60, 60), anchor="mm")
        d.text((cx, 630), "EAT!!!", font=font(36, True), fill=(200, 60, 60), anchor="mm")
    if stage < 3:
        # torn panel showing wires
        d.polygon([(cx + 40, 560), (cx + 150, 540), (cx + 130, 660), (cx + 30, 680)], fill=(25, 22, 22))
        for i in range(4):
            d.line([(cx + 50 + i * 20, 570), (cx + 60 + i * 18, 670)], fill=[(200, 40, 40), (40, 120, 200), (220, 200, 40), (60, 160, 60)][i], width=5)

    # ---- arms
    if stage >= 1:
        for s in (-1, 1):
            d.rounded_rectangle([cx + s * 230 - 50, 450, cx + s * 230 + 50, 720], 45, fill=fur)
            if c.get("hook") and s == 1:
                d.rectangle([cx + 220, 710, cx + 240, 760], fill=(160, 160, 165))
                d.arc([cx + 200, 740, cx + 290, 830], 180, 90, fill=(180, 180, 185), width=16)
            else:
                d.ellipse([cx + s * 230 - 55, 690, cx + s * 230 + 55, 790], fill=fur)
    else:
        endo_limb(d, [(cx - 190, 470), (cx - 250, 600), (cx - 240, 720)])
        d.line([(cx + 190, 470), (cx + 240, 540)], fill=ENDO, width=22)
        for k in range(3):
            d.line([(cx + 240, 540), (cx + 260 + k * 12, 580 + k * 8)], fill=(200 - k * 60, 60 + k * 50, 50), width=4)

    # ---- head (rotated if broken)
    head = Image.new("RGBA", (CW, 480), (0, 0, 0, 0))
    h = ImageDraw.Draw(head)
    hx, hy = cx, 260
    ears = c["ears"]
    if ears == "round":
        for s in (-1, 1):
            h.ellipse([hx + s * 150 - 60, hy - 200, hx + s * 150 + 60, hy - 80], fill=fur)
    elif ears == "long":
        for s in (-1, 1):
            if stage < 3 and s == 1:
                continue  # missing ear
            h.rounded_rectangle([hx + s * 90 - 40, hy - 330, hx + s * 90 + 40, hy - 100], 40, fill=fur)
    elif ears == "pointed":
        for s in (-1, 1):
            h.polygon([(hx + s * 80, hy - 120), (hx + s * 190, hy - 260), (hx + s * 190, hy - 90)], fill=fur)
    elif ears == "feather":
        for k in range(3):
            h.polygon([(hx - 30 + k * 30, hy - 150), (hx - 60 + k * 40, hy - 230), (hx + k * 30, hy - 160)], fill=fur)
    h.ellipse([hx - 180, hy - 170, hx + 180, hy + 150], fill=fur)
    if c.get("hat"):
        h.rectangle([hx - 70, hy - 260, hx + 70, hy - 150], fill=(20, 20, 20))
        h.rectangle([hx - 100, hy - 160, hx + 100, hy - 140], fill=(20, 20, 20))
    # muzzle
    h.ellipse([hx - 110, hy - 10, hx + 110, hy + 140], fill=belly)
    if c.get("beak"):
        h.polygon([(hx - 110, hy + 30), (hx + 110, hy + 30), (hx, hy + 160)], fill=(240, 130, 30))
    else:
        h.ellipse([hx - 30, hy - 10, hx + 30, hy + 30], fill=(25, 15, 15))
    if c.get("toy"):
        for sgn in (-1, 1):
            h.ellipse([hx + sgn * 130 - 26, hy + 30, hx + sgn * 130 + 26, hy + 70], fill=(240, 110, 130))
        h.ellipse([hx - 120, hy - 150, hx - 40, hy - 110], fill=(255, 255, 255, 90))
    # jaw / teeth
    jaw_open = 0 if stage == 3 else 40
    h.rectangle([hx - 90, hy + 100 + jaw_open, hx + 90, hy + 150 + jaw_open], fill=fur)
    for k in range(-3, 4):
        h.rectangle([hx + k * 24 - 9, hy + 92, hx + k * 24 + 9, hy + 116], fill=(225, 225, 215))
        h.rectangle([hx + k * 24 - 9, hy + 96 + jaw_open, hx + k * 24 + 9, hy + 118 + jaw_open], fill=(225, 225, 215))
    # eyes
    for s in (-1, 1):
        ex = hx + s * 75
        h.ellipse([ex - 50, hy - 90, ex + 50, hy + 10], fill=(240, 240, 240) if stage else (30, 30, 30))
        if c.get("patch") and s == 1:
            h.ellipse([ex - 54, hy - 94, ex + 54, hy + 14], fill=(15, 15, 15))
            h.line([(hx - 60, hy - 160), (ex + 50, hy - 40)], fill=(15, 15, 15), width=8)
            continue
        if stage == 0 and s == -1:
            # dangling endo eye
            h.line([(ex, hy - 40), (ex - 10, hy + 40)], fill=(150, 30, 30), width=5)
            h.ellipse([ex - 22, hy + 30, ex + 2, hy + 54], fill=(220, 220, 220))
            continue
        if c.get("hollow"):
            h.ellipse([ex - 50, hy - 90, ex + 50, hy + 10], fill=(5, 5, 5))
            if stage == 3:
                h.ellipse([ex - 9, hy - 49, ex + 9, hy - 31], fill=(255, 255, 255))
            continue
        h.ellipse([ex - 24, hy - 64, ex + 24, hy - 16], fill=c["eye"])
        h.ellipse([ex - 10, hy - 50, ex + 10, hy - 30], fill=(10, 10, 10))
    if c.get("tie"):
        pass
    if c.get("faceless") and stage < 3:
        # Withered Bonnie: no face, just endoskeleton
        h.ellipse([hx - 170, hy - 110, hx + 170, hy + 160], fill=(12, 12, 14))
        for sgn in (-1, 1):
            h.ellipse([hx + sgn * 60 - 22, hy - 60, hx + sgn * 60 + 22, hy - 16], fill=(70, 70, 75))
            h.ellipse([hx + sgn * 60 - 8, hy - 46, hx + sgn * 60 + 8, hy - 30], fill=c["eye"])
        for k in range(-3, 4):
            h.rectangle([hx + k * 22 - 8, hy + 90, hx + k * 22 + 8, hy + 112], fill=(200, 200, 190))
        h.rectangle([hx - 80, hy + 112, hx + 80, hy + 124], fill=ENDO)
    head = head.rotate(tilt, center=(hx, hy), resample=Image.BICUBIC)
    im.alpha_composite(head, (0, 0))
    d = ImageDraw.Draw(im)
    if c.get("tie"):
        d.polygon([(cx, 440), (cx - 60, 400), (cx - 60, 480)], fill=c["tie"])
        d.polygon([(cx, 440), (cx + 60, 400), (cx + 60, 480)], fill=c["tie"])
        d.ellipse([cx - 16, 424, cx + 16, 456], fill=c["tie"])
    # glow for full repair
    if stage == 3:
        glow = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([60, 60, CW - 60, CH - 60], fill=c["eye"] + (40,))
        glow = glow.filter(ImageFilter.GaussianBlur(80))
        base = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        base.alpha_composite(glow)
        base.alpha_composite(im)
        im = base
    if c.get("withered") and stage < 3:
        d = ImageDraw.Draw(im)
        for (x0, y0, r) in [(cx - 120, 640, 40), (cx + 90, 470, 30), (cx - 40, 760, 26), (cx + 150, 700, 34)]:
            d.ellipse([x0 - r, y0 - r, x0 + r, y0 + r], fill=(20, 16, 14))
            d.line([(x0 - r + 8, y0), (x0 + r - 8, y0 + 6)], fill=ENDO, width=6)
    if c.get("mangle") and stage < 3:
        d = ImageDraw.Draw(im)
        random.seed(7 + stage)
        for _ in range(14 - stage * 4):
            pts = [(random.randint(80, CW - 80), random.randint(300, CH - 40)) for _ in range(3)]
            d.line(pts, fill=random.choice([ENDO, ENDO_D, (220, 220, 220), (240, 140, 190)]), width=12, joint="curve")
        # second endo head
        d.ellipse([cx + 160, 860 - stage * 60, cx + 300, 980 - stage * 60], fill=ENDO_D)
        d.ellipse([cx + 190, 890 - stage * 60, cx + 220, 920 - stage * 60], fill=(255, 220, 80))
        d.ellipse([cx + 240, 890 - stage * 60, cx + 270, 920 - stage * 60], fill=(10, 10, 10))
    if c.get("hollow") and stage < 3:
        d = ImageDraw.Draw(im)
        for (x0, y0, x1, y1) in [(cx - 150, 450, cx - 60, 560), (cx - 120, 600, cx - 20, 700), (cx + 60, 120, cx + 140, 220)]:
            d.polygon([(x0, y0), (x1, y0 + 20), (x1 - 20, y1), (x0 + 10, y1 - 10)], fill=(18, 14, 10))
        for k in range(6):
            x = cx - 170 + k * 60
            d.line([(x, 430 + (k % 3) * 40), (x + 30, 470 + (k % 2) * 50), (x + 10, 520)], fill=(60, 45, 15), width=4)
    names = ["broken", "arms", "legs", "fixed"]
    im.save(os.path.join(IMG, "chars", f"{key}_{names[stage]}.png"))


def draw_puppet():
    im = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = CW // 2
    # long thin limbs
    for sgn in (-1, 1):
        d.line([(cx + sgn * 70, 440), (cx + sgn * 230, 640), (cx + sgn * 260, 860)], fill=(12, 12, 14), width=34, joint="curve")
        d.line([(cx + sgn * 40, 760), (cx + sgn * 60, 1050)], fill=(12, 12, 14), width=40)
        for k in range(3):
            d.rectangle([cx + sgn * (226 + 0) - 18, 600 + k * 120, cx + sgn * 226 + 18, 616 + k * 120], fill=(235, 235, 235))
            d.rectangle([cx + sgn * 50 - 22, 860 + k * 60, cx + sgn * 50 + 22, 874 + k * 60], fill=(235, 235, 235))
    d.rounded_rectangle([cx - 90, 400, cx + 90, 800], 60, fill=(12, 12, 14))
    for k in range(3):
        d.ellipse([cx - 16, 470 + k * 80, cx + 16, 502 + k * 80], fill=(235, 235, 235))
    # mask
    d.ellipse([cx - 120, 120, cx + 120, 420], fill=(240, 240, 240))
    for sgn in (-1, 1):
        d.ellipse([cx + sgn * 50 - 30, 210, cx + sgn * 50 + 30, 270], fill=(5, 5, 5))
        d.ellipse([cx + sgn * 50 - 6, 232, cx + sgn * 50 + 6, 244], fill=(255, 255, 255))
        d.line([(cx + sgn * 50, 270), (cx + sgn * 52, 330)], fill=(140, 40, 200), width=10)
        d.ellipse([cx + sgn * 80 - 30, 290, cx + sgn * 80 + 30, 340], fill=(220, 30, 50))
    d.arc([cx - 60, 300, cx + 60, 390], 20, 160, fill=(220, 30, 50), width=12)
    for st in ("broken", "arms", "legs", "fixed"):
        im.save(os.path.join(IMG, "chars", f"puppet_{st}.png"))


def draw_musicbox(stage):
    """stage 0 broken, 1 crank fixed, 2 comb/spring fixed, 3 fully repaired"""
    im = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = CW // 2
    gold = (200, 160, 60) if stage == 3 else (120, 96, 44)
    d.rectangle([cx - 260, 560, cx + 260, 960], fill=(70, 30, 70) if stage == 3 else (40, 22, 40))
    d.rectangle([cx - 280, 520, cx + 280, 580], fill=gold)
    for k in range(4):
        d.rectangle([cx - 260 + k * 150, 560, cx - 230 + k * 150, 960], fill=(150, 30, 60))
    if stage < 3:
        d.polygon([(cx - 100, 560), (cx + 40, 640), (cx - 60, 760), (cx - 160, 680)], fill=(15, 10, 15))
    if stage >= 2:
        for k in range(12):
            d.rectangle([cx - 120 + k * 20, 500, cx - 110 + k * 20, 520 - (k % 4) * 6], fill=(220, 220, 220))
    else:
        d.line([(cx - 120, 510), (cx + 40, 470)], fill=(160, 160, 160), width=6)
    # crank
    if stage >= 1:
        d.rectangle([cx + 280, 720, cx + 360, 740], fill=gold)
        d.rectangle([cx + 340, 660, cx + 360, 740], fill=gold)
        d.ellipse([cx + 326, 630, cx + 374, 678], fill=(240, 240, 240))
    else:
        d.line([(cx + 380, 960), (cx + 450, 1000)], fill=gold, width=18)
    if stage == 3:
        glow = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([100, 400, CW - 100, CH], fill=(200, 160, 255, 50))
        glow = glow.filter(ImageFilter.GaussianBlur(60))
        glow.alpha_composite(im)
        im = glow
    names = ["broken", "arms", "legs", "fixed"]
    im.save(os.path.join(IMG, "chars", f"musicbox_{names[stage]}.png"))


def bg_partyroom():
    im = gradient((28, 20, 40), (10, 8, 14))
    d = ImageDraw.Draw(im)
    checker_floor(d, 640, (40, 36, 50), (12, 10, 16))
    for x in range(60, W, 160):
        d.polygon([(x, 0), (x + 80, 0), (x + 40, 120)], fill=[(200, 60, 90), (60, 140, 220), (240, 200, 60)][(x // 160) % 3])
    for x in (360, 1560):
        d.rectangle([x - 240, 700, x + 240, 750], fill=(80, 80, 96))
    d.text((960, 220), "PARTY ROOM 3", font=font(48, True), fill=(90, 80, 120), anchor="mm")
    finish(im, "partyroom")


def bg_prize():
    im = gradient((18, 10, 24), (4, 2, 6))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 840, W, H], fill=(20, 14, 20))
    d.rectangle([520, 200, 1400, 300], fill=(40, 16, 50))
    d.text((960, 250), "PRIZE CORNER", font=font(56, True), fill=(220, 180, 60), anchor="mm")
    d.rectangle([760, 560, 1160, 860], fill=(60, 20, 60))
    d.rectangle([940, 560, 980, 860], fill=(200, 160, 60))
    d.rectangle([760, 690, 1160, 730], fill=(200, 160, 60))
    for x in (200, 360, 1560, 1720):
        d.rectangle([x - 60, 520, x + 60, 840], fill=(36, 30, 40))
        d.ellipse([x - 40, 440, x + 40, 520], fill=(140, 40, 60))
    finish(im, "prize")


def bg_office2():
    im = gradient((14, 16, 22), (6, 6, 8))
    d = ImageDraw.Draw(im)
    d.rectangle([700, 160, 1220, 760], fill=(3, 3, 5))  # long hallway
    d.polygon([(700, 160), (860, 360), (860, 560), (700, 760)], fill=(16, 16, 20))
    d.polygon([(1220, 160), (1060, 360), (1060, 560), (1220, 760)], fill=(16, 16, 20))
    for x0 in (120, 1560):
        d.rectangle([x0, 400, x0 + 240, 680], fill=(4, 4, 6))
    d.rectangle([300, 760, 1620, H], fill=(34, 34, 40))
    d.rectangle([420, 640, 640, 760], fill=(30, 30, 34))
    d.rectangle([440, 660, 620, 740], fill=(10, 30, 50))
    d.text((960, 880), "TOY BOX  •  FREDDY MASK  •  FLASHLIGHT", font=font(28), fill=(70, 70, 80), anchor="mm")
    finish(im, "office2")


def bg_kidscove():
    im = gradient((26, 12, 26), (8, 4, 8))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 820, W, H], fill=(30, 18, 26))
    for i in range(40):
        x, y = random.randint(0, W), random.randint(840, H)
        d.rectangle([x, y, x + 40, y + 20], fill=random.choice([(200, 60, 90), (60, 140, 220), (240, 200, 60)]))
    d.text((960, 220), "KID'S COVE", font=font(60, True), fill=(220, 120, 180), anchor="mm")
    d.text((960, 300), "please don't take apart the entertainment", font=font(26), fill=(120, 80, 100), anchor="mm")
    finish(im, "kidscove")


# ------------------------------------------------------------ Chapter 3 art

def bg_fright(name, label, accent=(60, 70, 40), kind="room"):
    im = gradient((16, 18, 12), (4, 5, 3))
    d = ImageDraw.Draw(im)
    if kind == "office":
        d.rectangle([640, 180, 1280, 640], fill=(8, 10, 6))  # window
        d.rectangle([640, 180, 1280, 640], outline=(50, 56, 36), width=10)
        d.rectangle([1500, 200, 1800, 840], fill=(3, 3, 2))  # doorway
        d.rectangle([200, 760, 1720, H], fill=(30, 30, 24))
        for x0 in (300, 520):
            d.rectangle([x0, 620, x0 + 180, 760], fill=(26, 26, 22))
            d.rectangle([x0 + 14, 634, x0 + 166, 742], fill=(12, 26, 14))
        d.ellipse([1280, 680, 1400, 760], fill=(40, 36, 20))  # fan
    elif kind == "hall":
        d.polygon([(0, 0), (760, 380), (760, 700), (0, H)], fill=(22, 24, 16))
        d.polygon([(W, 0), (1160, 380), (1160, 700), (W, H)], fill=(22, 24, 16))
        d.rectangle([760, 380, 1160, 700], fill=(2, 2, 2))
        for i in range(6):
            x = 120 + i * 110
            d.rectangle([x, 300 + i * 20, x + 60, 360 + i * 20], fill=(60, 50, 40))
    elif kind == "arcade":
        d.rectangle([0, 820, W, H], fill=(20, 18, 14))
        for i, x in enumerate(range(140, W - 100, 280)):
            d.rectangle([x, 380, x + 180, 840], fill=(24, 22, 26))
            d.rectangle([x + 20, 420, x + 160, 560], fill=(10, 40, 30) if i == 3 else (6, 6, 8))
    elif kind == "storage":
        d.rectangle([0, 840, W, H], fill=(24, 20, 14))
        for i in range(14):
            x, y = random.randint(40, W - 300), random.randint(500, 820)
            d.rectangle([x, y, x + random.randint(160, 300), y + random.randint(80, 180)], fill=(70 + i * 3, 56, 34))
        for x in (300, 1500):
            d.ellipse([x - 60, 360, x + 60, 480], fill=(110, 90, 50))  # hanging masks
            d.ellipse([x - 34, 396, x - 10, 420], fill=(10, 10, 10)); d.ellipse([x + 10, 396, x + 34, 420], fill=(10, 10, 10))
    elif kind == "vent":
        im = gradient((26, 26, 24), (8, 8, 8))
        d = ImageDraw.Draw(im)
        for k in range(8):
            m = k * 60
            d.rectangle([200 + m, 100 + m * 0.55, W - 200 - m, H - 100 - m * 0.55], outline=(46 - k * 3, 46 - k * 3, 42 - k * 3), width=8)
        d.rectangle([800, 440, 1120, 640], fill=(2, 2, 2))
    elif kind == "attraction":
        d.rectangle([0, 820, W, H], fill=(22, 18, 14))
        d.rectangle([560, 520, 1360, 640], fill=(70, 50, 30))  # plywood stage
        for x in range(560, 1360, 40):
            d.line([(x, 520), (x, 640)], fill=(56, 40, 24), width=3)
        d.polygon([(400, 0), (560, 520), (360, 520)], fill=(60, 20, 30))
        d.polygon([(1520, 0), (1360, 520), (1560, 520)], fill=(60, 20, 30))
    elif kind == "bedroom":
        im = gradient((14, 12, 24), (3, 3, 6))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 820, W, H], fill=(26, 20, 26))
        d.rectangle([140, 180, 520, 820], fill=(2, 2, 2))   # left door
        d.rectangle([1400, 180, 1780, 820], fill=(2, 2, 2))  # right door
        d.rectangle([820, 160, 1100, 820], fill=(6, 6, 10))  # closet
        d.line([(960, 160), (960, 820)], fill=(30, 26, 36), width=6)
        d.rectangle([600, 760, 1320, 900], fill=(50, 30, 60))  # bed
        d.ellipse([1140, 640, 1220, 720], fill=(170, 130, 40))  # fredbear plush
    d.text((960, 120), label, font=font(52, True), fill=accent, anchor="mm")
    finish(im, name)


def ch3_art():
    bg_fright("fright_office", "", kind="office")
    bg_fright("fright_hall", "", kind="hall")
    bg_fright("fright_arcade", "ARCADE", (60, 90, 70), kind="arcade")
    bg_fright("fright_storage", "PROP STORAGE", (90, 76, 50), kind="storage")
    bg_fright("fright_vent", "", kind="vent")
    bg_fright("fright_attraction", "FAZBEAR'S FRIGHT", (130, 40, 50), kind="attraction")
    bg_fright("bedroom", "", kind="bedroom")
    # phantoms: burnt, desaturated, glowing pinprick eyes. "fixed" = freed, bright.
    for key, base in (("phantomfreddy", "freddy"), ("phantomchica", "chica"), ("phantomfoxy", "foxy")):
        c = dict(CHARS[base]); c["eye"] = (255, 255, 255); c.pop("hook", None) if key == "phantomfoxy" else None
        CHARS[key] = c
        draw_char(key, 0)
        im = Image.open(os.path.join(IMG, "chars", f"{key}_broken.png")).convert("RGBA")
        r, g, b, a = im.split()
        lum = Image.merge("RGB", (r, g, b)).convert("L")
        burnt = Image.merge("RGB", (lum.point(lambda v: int(v * 0.55)), lum.point(lambda v: int(v * 0.62)), lum.point(lambda v: int(v * 0.42))))
        burnt.putalpha(a.point(lambda v: int(v * 0.9)))
        d = ImageDraw.Draw(burnt)
        cx = CW // 2
        for sgn in (-1, 1):
            d.ellipse([cx + sgn * 75 - 9, 210 - 9, cx + sgn * 75 + 9, 210 + 9], fill=(255, 255, 255, 255))
        burnt.save(os.path.join(IMG, "chars", f"{key}_broken.png"))
        CHARS[key] = dict(CHARS[base])
        draw_char(key, 3)
        for st in ("arms", "legs"):
            pth = os.path.join(IMG, "chars", f"{key}_{st}.png")
            if os.path.exists(pth):
                os.remove(pth)
    # Springtrap: rotted green rabbit suit, exposed wiring, missing ear. Real, not a phantom.
    CHARS["springtrap"] = dict(fur=(112, 124, 56), belly=(140, 140, 80), eye=(220, 220, 200), ears="long", withered=True)
    draw_char("springtrap", 2)
    src = os.path.join(IMG, "chars", "springtrap_legs.png")
    im = Image.open(src).convert("RGBA")
    d = ImageDraw.Draw(im)
    cx = CW // 2
    for (x0, y0) in [(cx - 60, 520), (cx + 80, 620), (cx - 140, 700), (cx + 20, 760)]:
        d.line([(x0, y0), (x0 + 30, y0 + 50), (x0 + 10, y0 + 90)], fill=(150, 40, 30), width=6)
    for s in (-1, 1):  # knee springlocks, the weak point
        d.ellipse([cx + s * 110 - 26, 846, cx + s * 110 + 26, 898], fill=(150, 150, 150), outline=(60, 60, 60), width=6)
    im.save(os.path.join(IMG, "chars", "springtrap_broken.png"))
    hurt = im.copy()
    red = Image.new("RGBA", im.size, (200, 20, 20, 0))
    red.putalpha(im.split()[3].point(lambda v: int(v * 0.2)))
    hurt.alpha_composite(red)
    hurt.save(os.path.join(IMG, "chars", "springtrap_hurt.png"))
    os.remove(src)


# ------------------------------------------------------------ Chapter 4 art

def ch4_art():
    # hallway (left; the right door uses a mirrored copy)
    im = gradient((14, 12, 20), (2, 2, 4))
    d = ImageDraw.Draw(im)
    d.polygon([(0, 0), (700, 300), (700, 760), (0, H)], fill=(20, 16, 26))
    d.polygon([(W, 0), (1220, 300), (1220, 760), (W, H)], fill=(16, 12, 20))
    d.rectangle([700, 300, 1220, 760], fill=(6, 5, 8))
    d.polygon([(0, H), (700, 760), (1220, 760), (W, H)], fill=(24, 20, 22))
    for i in range(5):
        x = 80 + i * 120
        d.rectangle([x, 200 + i * 22, x + 70, 300 + i * 22], fill=(60, 40, 50))  # picture frames
    d.rectangle([0, 0, 120, H], fill=(40, 30, 30))  # door frame edge
    finish(im, "n4_hall")
    # door held shut
    im = gradient((40, 28, 22), (18, 12, 10))
    d = ImageDraw.Draw(im)
    d.rectangle([380, 0, 1540, H], fill=(70, 48, 34))
    for y0 in (80, 560):
        d.rectangle([480, y0, 1440, y0 + 420], outline=(50, 34, 24), width=14)
    d.ellipse([1360, 520, 1440, 600], fill=(170, 140, 60))
    for s in (-1, 1):
        d.ellipse([960 + s * 180 - 90, 820, 960 + s * 180 + 90, 1100], fill=(225, 190, 160))  # hands on the door
    finish(im, "n4_door_closed", vignette=0.6)
    # closet open
    im = gradient((10, 8, 14), (2, 2, 3))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 420, H], fill=(46, 32, 24)); d.rectangle([1500, 0, W, H], fill=(46, 32, 24))
    d.rectangle([420, 0, 1500, H], fill=(4, 3, 5))
    d.line([(440, 160), (1480, 160)], fill=(70, 70, 70), width=10)
    for x in (520, 700, 1200, 1380):
        d.polygon([(x, 160), (x - 60, 480), (x + 60, 480)], fill=(30, 26, 40))  # hanging clothes
    finish(im, "n4_closet")
    im = gradient((40, 28, 22), (18, 12, 10))
    d = ImageDraw.Draw(im)
    d.rectangle([300, 0, 958, H], fill=(70, 48, 34)); d.rectangle([962, 0, 1620, H], fill=(70, 48, 34))
    for x in range(330, 1600, 60):
        d.line([(x, 60), (x, H - 60)], fill=(54, 36, 26), width=8)
    for s in (-1, 1):
        d.ellipse([960 + s * 120 - 80, 820, 960 + s * 120 + 80, 1100], fill=(225, 190, 160))
    finish(im, "n4_closet_closed", vignette=0.6)
    # bed
    im = gradient((14, 10, 22), (3, 2, 6))
    d = ImageDraw.Draw(im)
    d.rectangle([200, 560, 1720, 960], fill=(60, 36, 72))
    d.rectangle([200, 520, 1720, 600], fill=(80, 50, 96))
    d.ellipse([380, 460, 760, 600], fill=(200, 200, 210))  # pillow
    d.rectangle([180, 300, 240, 1000], fill=(40, 26, 20)); d.rectangle([1680, 300, 1740, 1000], fill=(40, 26, 20))
    finish(im, "n4_bed")
    # elevator (Chapter 4 ending / Chapter 5)
    im = gradient((40, 40, 46), (14, 14, 18))
    d = ImageDraw.Draw(im)
    d.rectangle([360, 80, 1560, 1000], fill=(70, 70, 78))
    d.line([(960, 80), (960, 1000)], fill=(30, 30, 34), width=10)
    d.rectangle([1620, 360, 1780, 720], fill=(50, 50, 56))
    for k in range(4):
        d.ellipse([1670, 390 + k * 80, 1730, 450 + k * 80], fill=(200, 180, 90) if k == 3 else (110, 110, 120))
    d.rectangle([700, 140, 1220, 300], fill=(10, 20, 30))
    d.text((960, 220), "CIRCUS BABY'S", font=font(44, True), fill=(220, 80, 120), anchor="mm")
    finish(im, "elevator")
    # nightmares: darker, ragged, rows of sharp teeth and claws
    defs = {
        "nightmarefreddy": ("freddy", None), "nightmarebonnie": ("bonnie", None),
        "nightmarechica": ("chica", None), "nightmarefoxy": ("foxy", None),
        "fredbear": (None, dict(fur=(190, 150, 50), belly=(220, 190, 110), eye=(200, 80, 220), ears="round", hat=True,
                                tie=(120, 40, 160))),
    }
    for key, (base, cdef) in defs.items():
        c = dict(CHARS[base]) if base else dict(cdef)
        c["withered"] = True
        c["eye"] = (255, 60, 60) if key != "fredbear" else c["eye"]
        CHARS[key] = c
        draw_char(key, 2)
        src = os.path.join(IMG, "chars", f"{key}_legs.png")
        im = Image.open(src).convert("RGBA")
        r, g, b, a = im.split()
        im = Image.merge("RGBA", (r.point(lambda v: int(v * 0.62)), g.point(lambda v: int(v * 0.55)), b.point(lambda v: int(v * 0.55)), a))
        d = ImageDraw.Draw(im)
        cx = CW // 2
        # sharp teeth across the belly mouth
        d.rounded_rectangle([cx - 120, 560, cx + 120, 720], 40, fill=(20, 4, 6))
        for k in range(-5, 6):
            x = cx + k * 21
            d.polygon([(x - 10, 560), (x + 10, 560), (x, 610)], fill=(235, 225, 210))
            d.polygon([(x - 10, 720), (x + 10, 720), (x, 672)], fill=(235, 225, 210))
        # claws
        for s in (-1, 1):
            for k in range(3):
                x = cx + s * 230 + (k - 1) * 30
                d.polygon([(x - 8, 770), (x + 8, 770), (x + s * 6, 830)], fill=(230, 230, 230))
        im.save(os.path.join(IMG, "chars", f"{key}_broken.png"))
        os.remove(src)


# ------------------------------------------------------------ Chapter 5 art
# Sister Location. The animatronics have been "scooped": empty shells. Stages:
# 0 broken (scooped), 1 arms, 2 legs, 3 face, 4 fixed (powered on, glowing).

SL = {
    "circusbaby":    dict(body=(200, 40, 50), trim=(240, 240, 235), eye=(90, 220, 120), kind="baby"),
    "funtimefreddy": dict(body=(235, 232, 228), trim=(220, 80, 160), eye=(60, 110, 255), kind="freddy"),
    "funtimefoxy":   dict(body=(240, 236, 232), trim=(235, 90, 150), eye=(255, 210, 60), kind="foxy"),
    "ballora":       dict(body=(70, 90, 190), trim=(180, 120, 210), eye=(130, 200, 255), kind="ballora"),
    # Chapter 6: Scrap Baby, a rusted patchwork of Baby's parts
    "scrapbaby":     dict(body=(150, 84, 44), trim=(176, 160, 140), eye=(255, 140, 40), kind="baby", tag="SCRAP"),
}


def draw_sl(key, stage):
    c = SL[key]
    dim = 1.0 if stage >= 4 else 0.72
    body = tuple(int(v * dim) for v in c["body"])
    trim = tuple(int(v * dim) for v in c["trim"])
    im = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = CW // 2
    kind = c["kind"]
    # legs
    if stage >= 2:
        for s in (-1, 1):
            if kind == "ballora":
                d.polygon([(cx + s * 40, 760), (cx + s * 100, 760), (cx + s * 60, 1040), (cx + s * 40, 1040)], fill=body)
            else:
                d.rounded_rectangle([cx + s * 105 - 55, 750, cx + s * 105 + 55, 990], 36, fill=body)
                d.ellipse([cx + s * 105 - 80, 950, cx + s * 105 + 80, 1040], fill=trim)
    else:
        for s in (-1, 1):
            endo_limb(d, [(cx + s * 90, 770), (cx + s * 110, 890), (cx + s * 95, 1010)], w=18)
    # torso: an empty, open shell until the face stage closes it up
    if kind == "ballora":
        d.polygon([(cx - 150, 760), (cx + 150, 760), (cx + 270, 860), (cx - 270, 860)], fill=trim)  # tutu
        d.rounded_rectangle([cx - 120, 420, cx + 120, 780], 70, fill=body)
    else:
        d.rounded_rectangle([cx - 180, 420, cx + 180, 790], 110, fill=body)
        d.ellipse([cx - 120, 500, cx + 120, 760], fill=trim)
    if kind == "baby":
        d.rectangle([cx - 180, 420, cx + 180, 470], fill=trim)
        for k in (-1, 0, 1):
            d.ellipse([cx + k * 60 - 16, 560, cx + k * 60 + 16, 592], fill=(220, 60, 70))
    if stage < 3:
        d.rounded_rectangle([cx - 90, 520, cx + 90, 720], 30, fill=(10, 8, 10))  # hollow chest
        d.line([(cx - 70, 560), (cx + 60, 690)], fill=(80, 80, 85), width=5)
        d.text((cx, 740), c.get("tag", "SCOOPED"), font=font(26, True), fill=(160, 40, 40), anchor="mm")
    # arms
    if stage >= 1:
        for s in (-1, 1):
            d.rounded_rectangle([cx + s * 225 - 45, 450, cx + s * 225 + 45, 710], 40, fill=body)
            d.ellipse([cx + s * 225 - 50, 680, cx + s * 225 + 50, 780], fill=trim)
    else:
        for s in (-1, 1):
            endo_limb(d, [(cx + s * 180, 470), (cx + s * 240, 600), (cx + s * 230, 720)], w=18)
    if kind == "freddy":
        if True:
            # Bon-Bon hand puppet on the right hand (never scooped)
            bx, by = cx + 260, 650
            d.rounded_rectangle([bx - 70, by - 20, bx + 70, by + 120], 40, fill=(70, 130, 230))
            d.ellipse([bx - 80, by - 140, bx + 80, by + 20], fill=(70, 130, 230))
            for s in (-1, 1):
                d.rounded_rectangle([bx + s * 40 - 18, by - 260, bx + s * 40 + 18, by - 120], 18, fill=(70, 130, 230))
            for s in (-1, 1):
                d.ellipse([bx + s * 30 - 14, by - 90, bx + s * 30 + 14, by - 62], fill=(250, 250, 250))
                d.ellipse([bx + s * 30 - 6, by - 82, bx + s * 30 + 6, by - 70], fill=(220, 40, 120))
    # head
    hx, hy = cx, 260
    if kind == "baby":
        for s in (-1, 1):
            d.ellipse([hx + s * 170 - 70, hy - 170, hx + s * 170 + 50, hy - 50], fill=(220, 50, 40))  # pigtails
    elif kind == "ballora":
        d.ellipse([hx - 150, hy - 230, hx + 150, hy - 60], fill=(60, 50, 130))  # hair bun
    elif kind == "freddy":
        for s in (-1, 1):
            d.ellipse([hx + s * 140 - 55, hy - 200, hx + s * 140 + 55, hy - 90], fill=body)
            d.ellipse([hx + s * 140 - 28, hy - 172, hx + s * 140 + 28, hy - 116], fill=trim)
        d.rectangle([hx - 60, hy - 250, hx + 60, hy - 150], fill=(200, 60, 140))
        d.rectangle([hx - 90, hy - 160, hx + 90, hy - 140], fill=(200, 60, 140))
    elif kind == "foxy":
        for s in (-1, 1):
            d.polygon([(hx + s * 70, hy - 120), (hx + s * 180, hy - 260), (hx + s * 180, hy - 90)], fill=body)
            d.polygon([(hx + s * 100, hy - 130), (hx + s * 165, hy - 220), (hx + s * 165, hy - 110)], fill=trim)
    d.ellipse([hx - 170, hy - 170, hx + 170, hy + 150], fill=body if kind != "baby" else (235, 225, 215))
    if stage >= 3:
        # faceplates closed
        for s in (-1, 1):
            ex = hx + s * 70
            d.ellipse([ex - 46, hy - 80, ex + 46, hy + 12], fill=(245, 245, 245))
            col = c["eye"] if stage >= 4 else (60, 60, 60)
            d.ellipse([ex - 22, hy - 56, ex + 22, hy - 12], fill=col)
            d.ellipse([ex - 9, hy - 43, ex + 9, hy - 25], fill=(10, 10, 10))
        if kind in ("freddy", "foxy"):
            d.ellipse([hx - 100, hy + 10, hx + 100, hy + 130], fill=trim)
        for s in (-1, 1):
            d.ellipse([hx + s * 120 - 24, hy + 40, hx + s * 120 + 24, hy + 80], fill=(240, 120, 150))
        d.arc([hx - 70, hy + 40, hx + 70, hy + 120], 20, 160, fill=(150, 30, 60), width=10)
    else:
        # faceplates split open, nothing inside
        for s in (-1, 1):
            d.polygon([(hx + s * 10, hy - 150), (hx + s * 200, hy - 120), (hx + s * 210, hy + 120), (hx + s * 20, hy + 140)],
                      fill=tuple(int(v * 0.85) for v in (body if kind != "baby" else (235, 225, 215))))
        d.rectangle([hx - 12, hy - 150, hx + 12, hy + 140], fill=(8, 6, 8))
        for s in (-1, 1):
            d.ellipse([hx + s * 70 - 40, hy - 70, hx + s * 70 + 40, hy + 10], fill=(6, 6, 6))
    if stage >= 4:
        glow = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([60, 60, CW - 60, CH - 60], fill=c["eye"] + (40,))
        glow = glow.filter(ImageFilter.GaussianBlur(80))
        base = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        base.alpha_composite(glow)
        base.alpha_composite(im)
        im = base
    names = ["broken", "arms", "legs", "face", "fixed"]
    im.save(os.path.join(IMG, "chars", f"{key}_{names[stage]}.png"))


def draw_ennard():
    im = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = CW // 2
    random.seed(55)
    cols = [ENDO, ENDO_D, (120, 120, 128), (70, 70, 80)]
    for _ in range(60):
        pts = [(cx + random.randint(-260, 260), random.randint(340, 1050)) for _ in range(4)]
        d.line(pts, fill=random.choice(cols), width=random.randint(6, 16), joint="curve")
    for _ in range(12):  # loose bits of everyone
        x, y = cx + random.randint(-240, 240), random.randint(380, 1000)
        d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=random.choice([(200, 40, 50), (70, 130, 230), (235, 90, 150), (70, 90, 190)]))
    # the white clown mask
    d.ellipse([cx - 150, 110, cx + 150, 420], fill=(232, 232, 228))
    for s in (-1, 1):
        d.ellipse([cx + s * 60 - 34, 210, cx + s * 60 + 34, 270], fill=(8, 8, 8))
        d.ellipse([cx + s * 60 - 8, 232, cx + s * 60 + 8, 248], fill=(150, 255, 190))
        d.polygon([(cx + s * 60, 160), (cx + s * 40, 196), (cx + s * 80, 196)], fill=(60, 80, 200))
    d.arc([cx - 80, 280, cx + 80, 380], 10, 170, fill=(160, 20, 40), width=12)
    d.ellipse([cx - 20, 280, cx + 20, 320], fill=(200, 30, 40))
    im.save(os.path.join(IMG, "chars", "ennard_broken.png"))


def bg_sl(name, label, base=(30, 32, 40), accent=(120, 40, 140), kind="room"):
    im = gradient(tuple(min(255, v + 12) for v in base), tuple(v // 3 for v in base))
    d = ImageDraw.Draw(im)
    if kind == "control":
        d.rectangle([0, 700, W, H], fill=(18, 18, 24))
        d.rectangle([560, 160, 1360, 640], fill=(14, 18, 26), outline=(70, 70, 90), width=10)
        d.text((960, 360), "HandUnit", font=font(80, True), fill=(120, 200, 255), anchor="mm")
        d.text((960, 460), "SYSTEM ONLINE", font=font(40), fill=(90, 160, 200), anchor="mm")
        for x in (200, 1720):
            d.rectangle([x - 110, 260, x + 110, 640], fill=(10, 10, 14), outline=(60, 60, 70), width=8)  # windows
    elif kind == "vent":
        for k in range(8):
            m = k * 60
            d.rectangle([m, m // 2 + 100, W - m, H - m // 2 - 60], outline=(70, 72, 80), width=8)
    elif kind == "scoop":
        d.rectangle([0, 760, W, H], fill=(20, 20, 24))
        d.rectangle([760, 0, 1160, 120], fill=(60, 60, 66))
        d.rectangle([900, 120, 1020, 520], fill=(90, 90, 96))
        d.polygon([(820, 520), (1100, 520), (1040, 640), (880, 640)], fill=(150, 150, 155))  # the scooper
        d.rectangle([700, 700, 1220, 760], fill=(40, 40, 46))
        d.rectangle([1500, 400, 1640, 520], fill=(160, 20, 30)); d.text((1570, 460), "SCOOP", font=font(28, True), fill=(255, 255, 255), anchor="mm")
    elif kind == "auditorium":
        d.rectangle([0, 700, W, H], fill=(14, 10, 14))
        d.rectangle([300, 120, 1620, 700], fill=(40, 10, 30))
        for x in range(320, 1620, 90):
            d.rectangle([x, 120, x + 40, 700], fill=(70, 16, 50))  # curtain
        for k in range(6):
            d.ellipse([360 + k * 240, 40, 420 + k * 240, 100], fill=(240, 200, 120))  # lights
    elif kind == "gallery":
        d.rectangle([0, 760, W, H], fill=(16, 20, 40))
        for k in range(5):
            d.ellipse([200 + k * 340, 220, 330 + k * 340, 520], fill=(40, 50, 100))  # minireena alcoves
            d.ellipse([235 + k * 340, 300, 295 + k * 340, 360], fill=(230, 230, 240))
        d.text((960, 140), "BALLORA GALLERY", font=font(54, True), fill=(140, 160, 240), anchor="mm")
    elif kind == "circus":
        d.rectangle([0, 760, W, H], fill=(30, 12, 16))
        for k in range(10):
            d.polygon([(k * 200, 0), (k * 200 + 100, 0), (960, 440)], fill=(110, 20, 30) if k % 2 else (200, 190, 180))
        d.ellipse([760, 400, 1160, 800], fill=(60, 20, 26))
        d.text((960, 960), "CIRCUS GALLERY", font=font(54, True), fill=(240, 120, 140), anchor="mm")
    elif kind == "parts":
        d.rectangle([0, 760, W, H], fill=(22, 22, 26))
        d.rectangle([660, 560, 1260, 640], fill=(70, 70, 76)); d.rectangle([700, 640, 740, 900], fill=(50, 50, 56)); d.rectangle([1180, 640, 1220, 900], fill=(50, 50, 56))
        for x in (200, 1600):
            d.rectangle([x, 200, x + 160, 760], fill=(40, 40, 46))
            for y in range(240, 740, 100):
                d.rectangle([x + 10, y, x + 150, y + 10], fill=(80, 80, 86))
        d.text((960, 140), "PARTS AND SERVICE", font=font(54, True), fill=(200, 200, 210), anchor="mm")
    elif kind == "breaker":
        d.rectangle([0, 760, W, H], fill=(18, 18, 20))
        d.rectangle([560, 220, 1360, 740], fill=(50, 52, 56), outline=(90, 90, 96), width=10)
        for i in range(4):
            for j in range(3):
                d.rectangle([620 + i * 180, 280 + j * 150, 740 + i * 180, 380 + j * 150], fill=(30, 30, 32))
                d.rectangle([660 + i * 180, 300 + j * 150, 700 + i * 180, 340 + j * 150], fill=(200, 60, 40) if (i + j) % 3 else (60, 200, 80))
    if label:
        d.text((960, 1010), label, font=font(30, True), fill=accent, anchor="mm")
    finish(im, name)


def ch5_art():
    bg_sl("sl_control", "", (24, 30, 44), kind="control")
    bg_sl("sl_vent", "", (26, 26, 30), kind="vent")
    bg_sl("sl_circus", "", (40, 16, 20), kind="circus")
    bg_sl("sl_parts", "", (30, 30, 36), kind="parts")
    bg_sl("sl_auditorium", "FUNTIME AUDITORIUM", (30, 12, 26), (230, 120, 170), kind="auditorium")
    bg_sl("sl_gallery", "", (16, 20, 46), kind="gallery")
    bg_sl("sl_breaker", "BREAKER ROOM", (24, 24, 26), (200, 200, 200), kind="breaker")
    bg_sl("sl_scoop", "SCOOPING ROOM", (26, 26, 30), (220, 60, 60), kind="scoop")
    for k in SL:
        for st in range(5):
            draw_sl(k, st)
    draw_ennard()


# ------------------------------------------------------------ Chapter 6 art
# Freddy Fazbear's Pizzeria. Scrap animatronics: Molten Freddy, Scrap Baby, Lefty
# (stages: broken, arms, legs, face, fixed) and Scraptrap (night enemy only).

def _stage_set(key, cdef):
    CHARS[key] = cdef
    for st in range(4):
        draw_char(key, st)
    d = os.path.join(IMG, "chars")
    face = Image.open(os.path.join(d, f"{key}_fixed.png")).convert("RGBA")
    r, g, b, a = face.split()
    face = Image.merge("RGBA", (r.point(lambda v: int(v * 0.8)), g.point(lambda v: int(v * 0.8)), b.point(lambda v: int(v * 0.8)), a))
    face.save(os.path.join(d, f"{key}_face.png"))


def bg_pz(name, label, base, kind):
    im = gradient(tuple(min(255, v + 14) for v in base), tuple(v // 3 for v in base))
    d = ImageDraw.Draw(im)
    if kind == "day":
        checker_floor(d, 640, (210, 200, 180), (150, 130, 110))
        d.rectangle([0, 0, W, 120], fill=(120, 20, 40))
        d.text((960, 60), "FREDDY FAZBEAR'S PIZZA", font=font(66, True), fill=(250, 230, 160), anchor="mm")
        d.rectangle([640, 170, 1280, 600], fill=(60, 30, 50))  # show stage
        d.rectangle([640, 600, 1280, 640], fill=(110, 70, 40))
        for x in (680, 1240):
            d.polygon([(x, 170), (x + 20, 170), (x + 90, 600), (x - 90, 600)], fill=(150, 20, 40))
        for x in (180, 520, 1400, 1740):
            d.ellipse([x - 130, 760, x + 130, 840], fill=(150, 90, 50))  # tables
            d.rectangle([x - 12, 820, x + 12, 940], fill=(100, 60, 30))
            d.polygon([(x - 18, 730), (x + 18, 730), (x, 690)], fill=(230, 60, 100))  # party hat
        for k in range(14):
            d.ellipse([60 + k * 135, 150 + (k % 3) * 22, 90 + k * 135, 180 + (k % 3) * 22], fill=[(230, 60, 80), (80, 140, 230), (240, 200, 60)][k % 3])  # balloons
    elif kind == "workshop":
        d.rectangle([0, 780, W, H], fill=(26, 24, 22))
        d.rectangle([420, 560, 1500, 660], fill=(90, 70, 50))
        for x in (460, 1420):
            d.rectangle([x, 660, x + 40, 900], fill=(60, 46, 32))
        for x in (80, 1580):
            d.rectangle([x, 160, x + 260, 780], fill=(44, 40, 36))
            for y in range(200, 760, 110):
                d.rectangle([x + 12, y, x + 248, y + 12], fill=(100, 92, 84))
                d.rectangle([x + 30, y - 50, x + 90, y], fill=(120, 60, 40)); d.rectangle([x + 130, y - 36, x + 210, y], fill=(80, 90, 110))
        d.ellipse([820, 60, 1100, 160], fill=(240, 220, 150))  # work lamp
        d.text((960, 1010), "WORKSHOP", font=font(30, True), fill=(220, 200, 150), anchor="mm")
    elif kind == "office":
        d.rectangle([0, 700, W, H], fill=(20, 18, 20))
        d.rectangle([420, 320, 1500, 720], fill=(26, 22, 30))
        d.rectangle([560, 440, 1360, 700], fill=(8, 8, 12))  # front doorway
        d.rectangle([60, 360, 380, 700], fill=(6, 6, 8), outline=(70, 70, 76), width=10)    # left vent
        d.rectangle([1540, 360, 1860, 700], fill=(6, 6, 8), outline=(70, 70, 76), width=10) # right vent
        for x in (100, 1580):
            for k in range(6):
                d.line([(x + 20, 390 + k * 46), (x + 280, 390 + k * 46)], fill=(50, 50, 56), width=6)
        d.rectangle([720, 760, 1200, 960], fill=(60, 60, 66))   # desk
        d.rectangle([800, 800, 1120, 940], fill=(10, 20, 30), outline=(110, 110, 120), width=8)  # monitor
        d.ellipse([1240, 800, 1360, 920], fill=(80, 80, 88)); d.line([(1300, 860), (1330, 820)], fill=(200, 200, 200), width=8)  # fan
    elif kind == "front":
        d.polygon([(0, 0), (680, 300), (680, 800), (0, H)], fill=(24, 20, 22))
        d.polygon([(W, 0), (1240, 300), (1240, 800), (W, H)], fill=(20, 16, 18))
        d.rectangle([680, 300, 1240, 800], fill=(4, 4, 6))
        d.polygon([(0, H), (680, 800), (1240, 800), (W, H)], fill=(34, 30, 32))
        for k in range(5):
            d.line([(300 + k * 340, H), (820 + k * 70, 800)], fill=(44, 40, 42), width=6)
    elif kind == "vent":
        for k in range(8):
            m = k * 70
            d.rectangle([m, m // 2 + 120, W - m, H - m // 2 - 80], outline=(76, 70, 64), width=8)
        d.rectangle([760, 380, 1160, 640], fill=(3, 3, 4))
    elif kind == "vent_closed":
        d.rectangle([300, 140, 1620, 940], fill=(80, 74, 70), outline=(40, 38, 36), width=18)
        for x in range(360, 1600, 130):
            for y in (200, 880):
                d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=(50, 46, 44))
        for y in range(240, 860, 90):
            d.line([(330, y), (1590, y)], fill=(58, 54, 50), width=8)
        d.text((960, 540), "VENT SHUT", font=font(60, True), fill=(120, 110, 100), anchor="mm")
    elif kind == "salvage":
        d.rectangle([0, 800, W, H], fill=(14, 14, 16))
        d.rectangle([420, 640, 1500, 720], fill=(78, 78, 84))
        d.rectangle([460, 720, 500, 900], fill=(50, 50, 56)); d.rectangle([1420, 720, 1460, 900], fill=(50, 50, 56))
        d.ellipse([860, 40, 1060, 120], fill=(230, 220, 190))
        d.polygon([(900, 100), (1020, 100), (1300, 640), (620, 640)], fill=(60, 56, 44))  # lamp cone
        d.text((960, 1010), "SALVAGE", font=font(30, True), fill=(220, 120, 80), anchor="mm")
    finish(im, name)


def ch6_art():
    bg_pz("pz_day", "", (60, 30, 36), "day")
    bg_pz("pz_workshop", "", (36, 32, 30), "workshop")
    bg_pz("pz_office", "", (22, 20, 28), "office")
    bg_pz("pz_front", "", (16, 14, 18), "front")
    bg_pz("pz_vent", "", (22, 20, 20), "vent")
    bg_pz("pz_vent_closed", "", (36, 32, 30), "vent_closed")
    bg_pz("pz_salvage", "", (20, 18, 18), "salvage")
    # Molten Freddy: melted, glowing orange wax over an exposed endoskeleton
    _stage_set("moltenfreddy", dict(fur=(196, 112, 44), belly=(228, 172, 90), eye=(255, 235, 160), ears="round",
                                    withered=True, tie=None))
    # Lefty: tall, black, with a gold-trimmed hat
    _stage_set("lefty", dict(fur=(30, 30, 34), belly=(64, 64, 72), eye=(240, 240, 240), ears="round", hat=True,
                             tie=(190, 160, 50)))
    for st in range(5):
        draw_sl("scrapbaby", st)
    # Scraptrap: the rusted Springtrap. Only exists as a night enemy.
    CHARS["scraptrap"] = dict(fur=(176, 104, 42), belly=(196, 150, 84), eye=(255, 200, 80), ears="long", withered=True)
    draw_char("scraptrap", 2)
    src = os.path.join(IMG, "chars", "scraptrap_legs.png")
    im = Image.open(src).convert("RGBA")
    d = ImageDraw.Draw(im)
    cx = CW // 2
    for (x0, y0) in [(cx - 60, 520), (cx + 80, 620), (cx - 140, 700), (cx + 20, 760)]:
        d.line([(x0, y0), (x0 + 30, y0 + 50), (x0 + 10, y0 + 90)], fill=(120, 40, 20), width=6)
    im.save(os.path.join(IMG, "chars", "scraptrap_broken.png"))
    os.remove(src)
    for k in ("scraptrap",):
        for st in ("arms", "fixed"):
            pth = os.path.join(IMG, "chars", f"{k}_{st}.png")
            if os.path.exists(pth):
                os.remove(pth)


def ch6_audio():
    def noise(n, amp=1.0):
        return [random.uniform(-1, 1) * amp for _ in range(n)]
    n = int(RATE * 1.4)   # a long metallic scrape
    write_wav("scrape.wav", [(random.uniform(-1, 1) * 0.35 + math.sin(2 * math.pi * (1800 + 900 * math.sin(i / 900.0)) * i / RATE) * 0.25) *
                             min(1.0, i / 2000) * math.exp(-i / RATE * 1.3) for i in range(n)])
    n = int(RATE * 1.6)   # steam hiss
    write_wav("hiss.wav", [random.uniform(-1, 1) * 0.5 * math.sin(math.pi * i / n) ** 0.5 for i in range(n)])
    n = int(RATE * 0.9)   # the audio lure: two bright tones
    write_wav("lure.wav", [math.sin(2 * math.pi * (660 if i < n // 2 else 880) * i / RATE) * 0.5 * math.exp(-((i % (n // 2)) / RATE) * 5) for i in range(n)])
    n = int(RATE * 0.5)   # shock crackle
    write_wav("shock.wav", [random.uniform(-1, 1) * 0.8 * (1 if (i // 120) % 2 == 0 else 0.3) * math.exp(-i / RATE * 4) for i in range(n)])
    n = int(RATE * 1.6)   # Lefty: slow low rumble
    write_wav("rumble.wav", [(math.sin(2 * math.pi * 52 * i / RATE) * 0.7 + random.uniform(-1, 1) * 0.12) * math.sin(math.pi * i / n) for i in range(n)])


# ---------------------------------------------------------------------- audio

RATE = 22050


def write_wav(name, samples):
    with wave.open(os.path.join(AUD, name), "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 30000)) for s in samples))


def audio():
    # jumpscare screech: noisy, detuned sawtooth sweep
    n = int(RATE * 1.6)
    s = []
    for i in range(n):
        t = i / RATE
        f = 380 + 900 * math.sin(t * 9) * math.exp(-t)
        saw = ((t * f) % 1.0) * 2 - 1
        saw2 = ((t * f * 1.49) % 1.0) * 2 - 1
        env = min(1, t * 40) * (1 - t / 1.6)
        s.append((saw * 0.5 + saw2 * 0.4 + random.uniform(-0.6, 0.6)) * env)
    write_wav("jumpscare.wav", s)
    # ambient hum loop (fluorescent lights + fan)
    n = int(RATE * 8)
    s = []
    for i in range(n):
        t = i / RATE
        s.append(0.12 * math.sin(2 * math.pi * 60 * t) + 0.06 * math.sin(2 * math.pi * 120 * t)
                 + 0.03 * random.uniform(-1, 1))
    write_wav("ambience.wav", s)
    # success ding
    n = int(RATE * 0.35)
    write_wav("check_good.wav", [math.sin(2 * math.pi * 880 * i / RATE) * math.exp(-i / RATE * 9) * 0.7 for i in range(n)])
    # great ding
    write_wav("check_great.wav", [(math.sin(2 * math.pi * 1320 * i / RATE) + math.sin(2 * math.pi * 1760 * i / RATE))
                                  * 0.35 * math.exp(-i / RATE * 7) for i in range(int(RATE * 0.5))])
    # alert tick before check
    write_wav("check_alert.wav", [math.sin(2 * math.pi * 1500 * i / RATE) * (1 if (i // 900) % 2 == 0 else 0) * 0.4
                                  for i in range(int(RATE * 0.25))])
    # mechanical whirr for repairs
    n = int(RATE * 1.2)
    s = []
    for i in range(n):
        t = i / RATE
        f = 90 + 160 * t
        s.append((((t * f) % 1.0) * 2 - 1) * 0.3 * math.sin(math.pi * t / 1.2) + random.uniform(-0.08, 0.08))
    write_wav("servo.wav", s)
    # 6AM chime
    notes = [523, 659, 784, 1047]
    s = []
    for k, f in enumerate(notes):
        for i in range(int(RATE * 0.4)):
            s.append(math.sin(2 * math.pi * f * i / RATE) * math.exp(-i / RATE * 4) * 0.6)
    write_wav("chime.wav", s)


def ch4_audio():
    # slow heavy breathing (loops)
    n = int(RATE * 3.2)
    s = []
    lp = 0.0
    for i in range(n):
        t = i / RATE
        env = max(0.0, math.sin(math.pi * (t % 1.6) / 1.6)) ** 2
        lp += 0.08 * (random.uniform(-1, 1) - lp)
        s.append(lp * env * 2.4)
    write_wav("breathing.wav", s)
    # footsteps: four low thuds
    s = []
    for k in range(4):
        for i in range(int(RATE * 0.32)):
            t = i / RATE
            s.append((math.sin(2 * math.pi * 70 * t) + random.uniform(-0.3, 0.3)) * math.exp(-t * 22) * 0.9)
    write_wav("footsteps.wav", s)
    # giggle: a few quick wobbly notes
    s = []
    for f in (520, 610, 560, 660, 590):
        for i in range(int(RATE * 0.11)):
            t = i / RATE
            s.append(math.sin(2 * math.pi * (f + 40 * math.sin(t * 60)) * t) * math.sin(math.pi * t / 0.11) * 0.5)
    write_wav("giggle.wav", s)


def musicbox_tune():
    # "My Grandfather's Clock"-ish public domain feel, simple plucked notes
    notes = [392, 523, 494, 523, 587, 523, 587, 659, 587, 523, 494, 440, 392, 0, 392, 523, 494, 523, 587, 523, 494, 440, 392]
    s = []
    for f in notes:
        for i in range(int(RATE * 0.32)):
            t = i / RATE
            v = (math.sin(2 * math.pi * f * t) + 0.3 * math.sin(4 * math.pi * f * t)) * math.exp(-t * 6) * 0.45 if f else 0
            s.append(v)
    write_wav("musicbox.wav", s)


if __name__ == "__main__":
    bg_exterior(); bg_office(); bg_dining(); bg_stage(); bg_cove(); bg_kitchen(); bg_parts(); bg_menu()
    bg_partyroom(); bg_prize(); bg_office2(); bg_kidscove()
    draw_puppet()
    for st in range(4):
        draw_musicbox(st)
    for k in CHARS:
        for st in range(4):
            draw_char(k, st)
    ch3_art()
    ch4_art()
    ch5_art()
    ch6_art()
    audio()
    ch4_audio()
    ch6_audio()
    musicbox_tune()
    print("placeholders written")
