"""Frame drawing for PATCHED. Each scene function paints one 1080x1920 frame.

Signature: scene(canvas, t, dur, cues) where t is seconds since the scene began and cues are caption start times.
Safe area: keep key content between y=240 and y=1500 and left of x=940 (platform UI covers the rest).
Add a new function and register it in SCENES to create new visuals for later episodes.
"""
import math
import random
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
BG = (7, 10, 20)
AMBER = (255, 184, 28)
RED = (255, 69, 58)
GREEN = (60, 220, 130)
WHITE = (245, 246, 250)
GREY = (140, 150, 175)
FONTS = Path(__file__).resolve().parent.parent / "assets" / "fonts"
IMAGES = Path(".")


@lru_cache(maxsize=None)
def font(kind, size):
    if kind == "head":
        return ImageFont.truetype(str(FONTS / "Anton-Regular.ttf"), size)
    f = ImageFont.truetype(str(FONTS / ("JetBrainsMono.ttf" if kind == "mono" else "Inter.ttf")), size)
    f.set_variation_by_name("Bold")
    return f


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


@lru_cache(maxsize=16)
def load(name):
    return Image.open(IMAGES / name).convert("RGB")


@lru_cache(maxsize=16)
def backdrop(name, dim):
    im = load(name)
    s = max(W / im.width, H / im.height)
    b = im.resize((int(im.width * s / 8), int(im.height * s / 8)))
    b = b.crop(((b.width - 135) // 2, (b.height - 240) // 2, (b.width - 135) // 2 + 135, (b.height - 240) // 2 + 240))
    b = b.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BICUBIC)
    return Image.blend(Image.new("RGB", (W, H), BG), b, dim)


def kenburns(im, w, h, p, z0=1.0, z1=1.12, fx=.5, fy=.5):
    """Cover-crop `im` to w x h with a slow zoom. Sub-pixel box keeps motion smooth."""
    z = z0 + (z1 - z0) * p
    s = max(w / im.width, h / im.height) * z
    cw, ch = w / s, h / s
    cw, ch = min(cw, im.width), min(ch, im.height)  # guard against float rounding
    x = max(0.0, (im.width - cw) * fx)
    y = max(0.0, (im.height - ch) * fy)
    return im.resize((w, h), Image.BILINEAR, box=(x, y, x + cw, y + ch))


@lru_cache(maxsize=4)
def scrim():
    """Darkening gradient so captions stay readable over photos."""
    g = Image.new("L", (1, H), 0)
    for y in range(H):
        a = 0
        if y < 520:
            a = int(190 * (1 - y / 520))
        if y > 980:
            a = int(225 * min(1, (y - 980) / 320))
        g.putpixel((0, y), a)
    return g.resize((W, H))


def photo(c, name, p, z0=1.0, z1=1.12, fx=.5, fy=.5, dim=1.0):
    c.paste(kenburns(load(name), W, H, p, z0, z1, fx, fy))
    if dim < 1:
        c.paste(Image.blend(Image.new("RGB", (W, H), BG), c, dim))
    c.paste(Image.new("RGB", (W, H), BG), (0, 0), scrim())


def text(d, xy, s, size, fill=WHITE, kind="head", anchor="mm", stroke=0):
    d.text(xy, s, font=font(kind, size), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))


def pill(d, cx, cy, s, fill, fg=(0, 0, 0), size=40, kind="mono"):
    w = d.textlength(s, font=font(kind, size)) + 44
    d.rounded_rectangle((cx - w / 2, cy - size * .85, cx + w / 2, cy + size * .85), 14, fill=fill)
    text(d, (cx, cy), s, size, fg, kind)


def mark(d, x, y, ok, col, r=34, w=14):
    """Tick or cross drawn as lines (the fonts have no reliable glyphs for them)."""
    if ok:
        d.line([(x - r, y), (x - r * .3, y + r * .7), (x + r, y - r * .7)], fill=col, width=w, joint="curve")
    else:
        d.line((x - r * .75, y - r * .75, x + r * .75, y + r * .75), fill=col, width=w)
        d.line((x - r * .75, y + r * .75, x + r * .75, y - r * .75), fill=col, width=w)


def status(d, cx, cy, s, size):
    """Green pill with a drawn tick."""
    w = d.textlength(s, font=font("mono", size)) + 44 + size * 1.3
    d.rounded_rectangle((cx - w / 2, cy - size * .85, cx + w / 2, cy + size * .85), 14, fill=GREEN)
    text(d, (cx - size * .65, cy), s, size, (0, 0, 0), "mono")
    mark(d, cx + w / 2 - size * .9, cy, True, (0, 0, 0), size * .42, max(5, size // 7))


def credit(d, s):
    text(d, (60, 1545), s, 24, (170, 175, 190), "body", "lm")


@lru_cache(maxsize=1)
def stars():
    r = random.Random(3)
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    for _ in range(420):
        x, y, v = r.randrange(W), r.randrange(H), r.randrange(40, 150)
        d.ellipse((x, y, x + r.choice([1, 2, 2, 3]), y + 2), fill=(v, v, v + 25))
    return im


@lru_cache(maxsize=1)
def grid_bg():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    for x in range(0, W, 60):
        d.line((x, 0, x, H), fill=(14, 20, 36), width=2)
    for y in range(0, H, 60):
        d.line((0, y, W, y), fill=(14, 20, 36), width=2)
    return im


def craft(d, x, y, s=1.0, col=WHITE):
    """Simple original line icon of the probe: dish, body, boom, antennas."""
    d.arc((x - 60 * s, y - 75 * s, x + 30 * s, y + 75 * s), 100, 260, fill=col, width=int(8 * s))
    d.rectangle((x - 40 * s, y - 24 * s, x + 14 * s, y + 24 * s), outline=col, width=int(6 * s))
    d.line((x + 14 * s, y, x + 120 * s, y - 70 * s), fill=col, width=int(5 * s))
    d.line((x, y + 24 * s, x + 70 * s, y + 110 * s), fill=col, width=int(3 * s))
    d.line((x, y + 24 * s, x - 70 * s, y + 110 * s), fill=col, width=int(3 * s))


def earth(d, x, y, r):
    d.ellipse((x - r, y - r, x + r, y + r), fill=(35, 110, 220))
    d.ellipse((x - r * .6, y - r * .55, x + r * .1, y + r * .05), fill=(60, 170, 110))
    d.ellipse((x + r * .05, y + r * .1, x + r * .55, y + r * .65), fill=(60, 170, 110))


# ---------- scenes ----------

def hook(c, t, dur, cues):
    photo(c, "PIA17462.jpg", t / dur, 1.04, 1.22, .72, .45)
    d = ImageDraw.Draw(c)
    # the full number is on screen from frame 0 (it is also the fallback thumbnail); it keeps ticking up
    text(d, (540, 330), "15,000,000,000", 126, AMBER, stroke=4)
    text(d, (540, 440), "MILES AWAY WHEN IT BROKE", 50, WHITE, stroke=3)
    if t >= cues[-1]:
        k = 1 + .5 * (1 - ease((t - cues[-1]) / .18))
        pill(d, 540, 1080, "NO TEST RUN", RED, WHITE, int(76 * k), "head")
    credit(d, "Artist concept: NASA/JPL-Caltech")


def launch(c, t, dur, cues):
    photo(c, "PIA21746.jpg", t / dur, 1.0, 1.16, .5, .35)
    d = ImageDraw.Draw(c)
    if t < cues[2]:
        pill(d, 540, 320, "LAUNCH · 5 SEP 1977", AMBER, size=48)
    else:
        pill(d, 540, 320, "14 NOV 2023 · FAULT", RED, WHITE, 48)
    credit(d, "Voyager 1 launch: NASA/JPL-Caltech/KSC")


def gibberish(c, t, dur, cues):
    c.paste(grid_bg())
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((70, 270, 1010, 1060), 28, fill=(4, 6, 12), outline=(60, 70, 100), width=4)
    text(d, (110, 325), "DOWNLINK // VOYAGER 1", 36, GREY, "mono", "lm")
    r = random.Random(int(t * 8))
    broken = t > .5
    for row in range(10):
        line = "01" * 17 if broken and row % 3 else "".join(r.choice("01") for _ in range(34))
        text(d, (540, 420 + row * 56), line[:34], 40, RED if broken else GREEN, "mono")
    if broken and int(t * 3) % 2 == 0:
        pill(d, 540, 1000, "DATA UNREADABLE", RED, WHITE, 42)
    if t >= cues[2]:
        status(d, 540, 1140, "COMMANDS RECEIVED", 42)


def poke(c, t, dur, cues):
    c.paste(stars())
    d = ImageDraw.Draw(c)
    earth(d, 170, 520, 80)
    craft(d, 850, 520, 1.1)
    d.line((270, 520, 760, 520), fill=(50, 60, 90), width=4)
    mid = cues[3]
    if t < mid:
        p = ease(t / max(mid - .1, .1))
        x = 270 + 490 * p
        d.ellipse((x - 26, 494, x + 26, 546), fill=AMBER)
        pill(d, max(220, min(860, x)), 420, "POKE", AMBER, size=38)
    else:
        p = ease((t - mid) / 1.0)
        for k in range(9):
            x = 760 - 490 * p + k * 34
            if 270 <= x <= 760:
                d.rectangle((x, 505, x + 20, 535), fill=GREEN)
        r = random.Random(11)
        d.rounded_rectangle((110, 690, 970, 1100), 24, fill=(4, 6, 12), outline=GREEN, width=3)
        text(d, (150, 740), "MEMORY READOUT", 36, GREEN, "mono", "lm")
        for row in range(int((t - mid) * 7)):
            if row > 5:
                break
            line = f"{row * 8:04X}  " + " ".join(f"{r.randrange(65536):04X}" for _ in range(5))
            text(d, (150, 810 + row * 48), line, 34, WHITE, "mono", "lm")
    text(d, (170, 640), "EARTH", 34, GREY, "mono")
    text(d, (850, 660), "VOYAGER 1", 34, GREY, "mono")
    pill(d, 540, 290, "MARCH 2024", AMBER, size=44)


COLS, ROWS = 24, 20
GX, GY, CELL = 108, 420, 36
DEAD = [(r, c) for r in range(8, 11) for c in range(9, 14)]  # 15 of 480 cells = ~3%


def memory(d, t, dead_on=True, flash=True):
    r = random.Random(5)
    for row in range(ROWS):
        for col in range(COLS):
            x, y = GX + col * CELL, GY + row * CELL
            used = r.random() < .72
            fill = (46, 90, 160) if used else (20, 28, 48)
            if dead_on and (row, col) in DEAD:
                fill = RED if (not flash or int(t * 6) % 2 == 0) else (120, 20, 20)
            d.rectangle((x, y, x + CELL - 6, y + CELL - 6), fill=fill)


def deadchip(c, t, dur, cues):
    c.paste(grid_bg())
    d = ImageDraw.Draw(c)
    text(d, (540, 300), "FLIGHT DATA SYSTEM · MEMORY", 46, GREY)
    memory(d, t, dead_on=t > cues[0])
    if t > cues[0]:
        x0, y0 = GX + 9 * CELL - 12, GY + 8 * CELL - 12
        d.rectangle((x0, y0, x0 + 5 * CELL + 14, y0 + 3 * CELL + 14), outline=WHITE, width=6)
    if t > cues[2]:
        pill(d, 540, 1195, "3% DEAD", RED, WHITE, 70, "head")
    elif t > cues[0]:
        pill(d, 540, 1195, "1 CHIP FAILED", RED, WHITE, 62, "head")
    text(d, (540, 370), "simplified diagram", 30, GREY, "body")


def nospare(c, t, dur, cues):
    if t < cues[3]:
        photo(c, "PIA21738.jpg", t / cues[3], 1.0, 1.1, .3, .5)
        d = ImageDraw.Draw(c)
        pill(d, 540, 320, "BUILT ON THE GROUND, 1977", AMBER, size=40)
        credit(d, "Voyager in Florida, 1977: NASA/JPL-Caltech")
        return
    c.paste(grid_bg())
    d = ImageDraw.Draw(c)
    for i, (name, status) in enumerate([("MEMORY A", "1 CHIP FAILED"), ("MEMORY B · SPARE", "FAILED 1981")]):
        y = 310 + i * 400
        d.rounded_rectangle((130, y, 950, y + 340), 30, outline=RED, width=6, fill=(22, 10, 16))
        text(d, (540, y + 80), name, 52, GREY)
        if i == 0 or t >= cues[4]:
            text(d, (540, y + 215), status, 100, RED)
        else:
            text(d, (540, y + 215), "?", 110, WHITE)


def relocate(c, t, dur, cues):
    c.paste(grid_bg())
    d = ImageDraw.Draw(c)
    text(d, (540, 300), "MOVE THE CODE", 72, AMBER)
    text(d, (540, 370), "simplified diagram", 30, GREY, "body")
    memory(d, t, flash=False)
    targets = [(2, 2), (3, 17), (14, 3), (16, 16), (1, 10)]
    starts = [cues[0] + .25 + i * (cues[4] - cues[0]) / 5 for i in range(5)]
    for i, ((tr, tc), st) in enumerate(zip(targets, starts)):
        sx, sy = GX + (9 + i) * CELL, GY + 9 * CELL
        tx, ty = GX + tc * CELL, GY + tr * CELL
        p = ease((t - st) / .7)
        x, y = sx + (tx - sx) * p, sy + (ty - sy) * p
        if t >= st:
            d.rectangle((x - 3, y - 3, x + CELL * 3 - 6, y + CELL - 3), fill=AMBER, outline=WHITE, width=3)
            text(d, (x + CELL * 1.5 - 4, y + CELL / 2 - 3), f"PART {i + 1}", 22, (0, 0, 0), "mono")
    if t >= cues[5]:
        order = [(c_ * CELL + GX + 50, r_ * CELL + GY + 15) for r_, c_ in targets]
        n = ease((t - cues[5]) / 1.2) * 4
        for i in range(4):
            f = max(0, min(1, n - i))
            if f:
                (ax, ay), (bx, by) = order[i], order[i + 1]
                d.line((ax, ay, ax + (bx - ax) * f, ay + (by - ay) * f), fill=GREEN, width=8)
        pill(d, 540, 1195, "JUMP → JUMP → JUMP", GREEN, size=42)


def nosim(c, t, dur, cues):
    c.paste(grid_bg())
    d = ImageDraw.Draw(c)
    text(d, (540, 300), "BEFORE SENDING", 60, GREY)
    rows = [("SIMULATOR", False, RED, cues[0]), ("TEST RIG", False, RED, cues[1]), ("READ IT LINE BY LINE", True, GREEN, cues[3])]
    for i, (label, ok, col, at) in enumerate(rows):
        y = 410 + i * 235
        on = t >= at
        d.rounded_rectangle((100, y, 940, y + 190), 26, fill=(12, 18, 34), outline=col if on else (50, 60, 90), width=6)
        text(d, (150, y + 95), label, 70 if i < 2 else 58, WHITE, "head", "lm")
        if on:
            mark(d, 865, y + 95, ok, col, 36 * (1 + .6 * (1 - ease((t - at) / .2))))
    text(d, (540, 1140), "“Verification of the code was by inspection only.”", 33, AMBER, "body")
    text(d, (540, 1190), "— JPL chief engineer Jeff Mellstrom, via EE Journal", 27, GREY, "body")


def signal(c, t, dur, cues):
    photo(c, "PIA23214.jpg", t / dur, 1.0, 1.08, .25, .5, dim=.38)
    d = ImageDraw.Draw(c)
    ex, vy = 540, 1060
    earth(d, ex, vy, 70)
    craft(d, ex, 400, .9)
    for y in range(500, 960, 36):
        d.line((ex, y, ex, y + 18), fill=(120, 135, 170), width=5)
    send, out_end, back = cues[1], cues[4], cues[5] + .5
    if t < send:
        pill(d, 540, 240, "18 APR 2024", AMBER, size=44)
        hours = 0.0
    elif t < out_end:
        p = min(1, (t - send) / (out_end - send - .15))
        y = 960 - 460 * p
        d.ellipse((ex - 30, y - 30, ex + 30, y + 30), fill=AMBER)
        hours = 22.5 * p
        pill(d, 540, 240, "PATCH OUTBOUND ↑", AMBER, size=44)
    else:
        p = min(1, (t - out_end) / max(back - out_end, .5))
        y = 500 + 460 * p
        d.ellipse((ex - 30, y - 30, ex + 30, y + 30), fill=GREEN)
        hours = 22.5 + 22.5 * p
        pill(d, 540, 240, "REPLY INBOUND ↓", GREEN, size=44)
    text(d, (240, 730), f"{hours:04.1f}", 150, WHITE, stroke=4)
    text(d, (240, 850), "HOURS", 60, GREY, stroke=3)
    credit(d, "Deep Space Network, Goldstone: NASA/JPL-Caltech · distances not to scale")


def answer(c, t, dur, cues):
    c.paste(backdrop("PIA26275.jpg", .35))
    c.paste(kenburns(load("PIA26275.jpg"), 1080, 860, t / dur, 1.0, 1.14, .5, .5), (0, 370))
    d = ImageDraw.Draw(c)
    pill(d, 540, 270, "20 APR 2024", GREEN, size=54)
    if t >= cues[1]:
        status(d, 540, 1180, "STATUS: READABLE", 46)
    credit(d, "Voyager team at JPL, 20 Apr 2024: NASA/JPL-Caltech")


def instruments(c, t, dur, cues):
    photo(c, "PIA17036.jpg", t / dur, 1.0, 1.12, .45, .5, dim=.6)
    d = ImageDraw.Draw(c)
    pill(d, 540, 290, "JUNE 2024", AMBER, size=48)
    names = ["MAGNETOMETER", "PLASMA WAVES", "CHARGED PARTICLES", "COSMIC RAYS"]
    for i, n in enumerate(names):
        y = 420 + i * 160
        on = t > .35 + i * .4
        d.rounded_rectangle((130, y, 930, y + 125), 22, fill=(10, 16, 30), outline=GREEN if on else (60, 70, 100), width=5)
        d.ellipse((165, y + 40, 210, y + 85), fill=GREEN if on else (50, 55, 75))
        text(d, (245, y + 62), n, 52, WHITE if on else GREY, "head", "lm")
    text(d, (540, 1095), "Some have since been switched off to save power", 30, GREY, "body")
    credit(d, "Artist concept: NASA/JPL-Caltech")


def lightday(c, t, dur, cues):
    photo(c, "PIA17049.jpg", t / dur, 1.25, 1.0, .5, .5)
    d = ImageDraw.Draw(c)
    if t >= cues[2]:
        text(d, (540, 320), "1 LIGHT-DAY", 180, AMBER, stroke=5)
        text(d, (540, 455), "≈ 16.1 BILLION MILES · 18 NOV 2026", 46, WHITE, stroke=3)
    else:
        pill(d, 540, 320, "NOVEMBER 2026", AMBER, size=50)
    if t >= cues[4]:
        pill(d, 540, 1110, "48 HOURS PER QUESTION + ANSWER", WHITE, size=36)
    credit(d, "Artist concept: NASA/JPL-Caltech")


SCENES = {f.__name__: f for f in [hook, launch, gibberish, poke, deadchip, nospare, relocate, nosim, signal, answer, instruments, lightday]}
