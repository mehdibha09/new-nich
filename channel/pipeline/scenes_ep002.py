"""Scenes for episode 002 (Voyager 1 data dropout, 2026). Same signature and safe area as visuals.py."""
import math
import random

from PIL import ImageDraw

from visuals import (AMBER, GREEN, GREY, RED, WHITE, credit, ease, grid_bg, mark, photo, pill, stars, status, text, craft, earth)


def silent_hook(c, t, dur, cues):
    photo(c, "PIA21839.jpg", t / dur, 1.04, 1.2, .72, .5)
    d = ImageDraw.Draw(c)
    text(d, (540, 330), "NO DATA", 190, RED, stroke=6)
    text(d, (540, 460), "16 BILLION MILES FROM HOME", 50, WHITE, stroke=3)
    if t >= cues[4]:
        k = 1 + .5 * (1 - ease((t - cues[4]) / .18))
        pill(d, 540, 1100, "CLUE: 1981", AMBER, size=int(76 * k), kind="head")
    credit(d, "Artist concept: NASA/JPL-Caltech")


def _wave(d, y, t, flat):
    pts = [(x, y + math.sin(x / 22 - t * 14) * 60 * (1 if flat else .6 + .4 * math.sin(x / 7 + t * 9))) for x in range(120, 961, 6)]
    d.line(pts, fill=GREEN if flat else AMBER, width=7, joint="curve")


def carrier(c, t, dur, cues):
    c.paste(grid_bg())
    d = ImageDraw.Draw(c)
    stopped = t >= cues[1]
    pill(d, 540, 290, "14 NOV 2026", AMBER, size=48)
    text(d, (540, 430), "DATA", 70, GREY)
    if stopped:
        d.line((120, 580, 960, 580), fill=RED, width=8)
        pill(d, 540, 580, "STOPPED", RED, WHITE, 52, "head")
    else:
        _wave(d, 580, t, False)
    text(d, (540, 780), "CARRIER SIGNAL", 70, GREY)
    _wave(d, 930, t, True)
    if t >= cues[3]:
        status(d, 540, 1100, "STILL ARRIVING", 42)
    text(d, (540, 1190), "illustration", 28, GREY, "body")


def twodays(c, t, dur, cues):
    c.paste(stars())
    d = ImageDraw.Draw(c)
    earth(d, 170, 640, 80)
    craft(d, 850, 640, 1.1)
    d.line((270, 640, 760, 640), fill=(50, 60, 90), width=4)
    reply, end = cues[7], cues[9]
    if t < cues[4]:
        pill(d, 540, 1010, "18 NOV 2026 · 1 LIGHT-DAY", AMBER, size=44)
    if t < reply:
        x = 270 + 490 * min(1, t / reply)
        d.ellipse((x - 26, 614, x + 26, 666), fill=AMBER)
        pill(d, max(250, min(830, x)), 540, "COMMAND", AMBER, size=38)
    else:
        x = 760 - 490 * min(1, (t - reply) / max(end - reply, .1))
        d.ellipse((x - 26, 614, x + 26, 666), fill=GREEN)
        pill(d, max(250, min(830, x)), 540, "REPLY", GREEN, size=38)
    text(d, (170, 760), "EARTH", 34, GREY, "mono")
    text(d, (850, 780), "VOYAGER 1", 34, GREY, "mono")
    hours = 24 * min(1, t / reply) + 24 * max(0, min(1, (t - reply) / max(end - reply, .1)))
    text(d, (540, 320), f"{int(hours):02d} h", 190, WHITE, stroke=4)
    if t >= cues[10]:
        pill(d, 540, 1010, "2 DAYS PER QUESTION", RED, WHITE, 66, "head")


def twice(c, t, dur, cues):
    photo(c, "PIA13277.jpg", t / dur, 1.0, 1.14, .5, .5, dim=.4)
    d = ImageDraw.Draw(c)
    text(d, (540, 320), "SIGNAL, BUT NO DATA", 76, WHITE, stroke=4)
    for i, (year, at) in enumerate([("1981", cues[2]), ("2023", cues[3]), ("2026", 0)]):
        y = 440 + i * 230
        if t < at:
            continue
        col = RED if year == "2026" else AMBER
        d.rounded_rectangle((180, y, 900, y + 190), 26, fill=(10, 14, 28), outline=col, width=6)
        text(d, (230, y + 95), year, 110, col, anchor="lm")
        label = "NOW" if year == "2026" else ("CAUSE " + ("A" if year == "1981" else "B") if t >= cues[5] else "FAULT")
        text(d, (850, y + 95), label, 44, WHITE, "mono", "rm")
    credit(d, "Goldstone antenna: NASA/JPL-Caltech")


def records(c, t, dur, cues):
    photo(c, "PIA21729.jpg", t / dur, 1.0, 1.18, .35, .5)
    d = ImageDraw.Draw(c)
    pill(d, 540, 320, "VOYAGER TESTING, 1976", AMBER, size=44)
    if t >= cues[2]:
        pill(d, 540, 1100, "1981 + 2023 FILES", WHITE, size=54, kind="head")
    credit(d, "Archive photo: NASA/JPL-Caltech")


def _settings(d, t, ok_upto, broken):
    d.rounded_rectangle((100, 420, 940, 1040), 28, fill=(4, 6, 12), outline=(60, 70, 100), width=4)
    text(d, (140, 480), "STATE VECTORS", 44, GREY, "mono", "lm")
    r = random.Random(int(t * 7))
    for i in range(6):
        y = 570 + i * 78
        good = not broken or i < ok_upto
        text(d, (140, y), f"SETTING {i + 1}", 40, WHITE, "mono", "lm")
        value = "OK" if good else "".join(r.choice("#?%&$") for _ in range(4))
        text(d, (780, y), value, 40, GREEN if good else RED, "mono", "rm")
        mark(d, 865, y, good, GREEN if good else RED, 24, 9)


def vectors(c, t, dur, cues):
    c.paste(grid_bg())
    d = ImageDraw.Draw(c)
    text(d, (540, 310), "A LIST OF SETTINGS", 72, AMBER)
    _settings(d, t, 0, t >= cues[5])
    text(d, (540, 1080), "illustration, not real values", 28, GREY, "body")
    if t >= cues[7]:
        pill(d, 540, 1185, "DATA STOPS", RED, WHITE, 66, "head")


def reset(c, t, dur, cues):
    c.paste(grid_bg())
    d = ImageDraw.Draw(c)
    text(d, (540, 310), "THE FIX", 90, GREEN)
    fixed = int(max(0, t - cues[2]) / max(dur - cues[2] - .5, .1) * 6)
    _settings(d, t, fixed, True)
    text(d, (540, 1080), "illustration, not real values", 28, GREY, "body")
    pill(d, 540, 1185, "1. RESET" if t < cues[2] else "2. RESTORE SETTINGS", AMBER, size=56, kind="head")


def back(c, t, dur, cues):
    photo(c, "PIA25137.jpg", t / dur, 1.0, 1.16, .55, .4)
    d = ImageDraw.Draw(c)
    pill(d, 540, 300, "8 DEC 2026", AMBER, size=52)
    if t >= cues[2]:
        status(d, 540, 420, "TELEMETRY BACK", 52)
    credit(d, "Deep Space Network, Madrid: NASA/JPL-Caltech")


def science(c, t, dur, cues):
    photo(c, "PIA04495.jpg", t / dur, 1.18, 1.0, .3, .4)
    d = ImageDraw.Draw(c)
    if t < cues[2]:
        pill(d, 540, 300, "HEALTH CHECK FIRST", WHITE, size=46)
    else:
        pill(d, 540, 300, "19 DEC 2026", AMBER, size=52)
        status(d, 540, 420, "SCIENCE DATA", 52)
    credit(d, "Artist concept: NASA/JPL-Caltech")


def unsolved(c, t, dur, cues):
    c.paste(stars())
    d = ImageDraw.Draw(c)
    bob = math.sin(t * 2) * 12
    text(d, (540, 640 + bob), "?", 620, AMBER, stroke=6)
    text(d, (540, 300), "CAUSE:", 100, WHITE)
    if t >= cues[2]:
        pill(d, 540, 1090, "STILL UNDER INVESTIGATION", RED, WHITE, 56, "head")
        text(d, (540, 1175), "NASA, December 2026", 30, GREY, "body")
    craft(d, 140 + t * 14, 900 - t * 4, .7)


SCENES = {f.__name__: f for f in [silent_hook, carrier, twodays, twice, records, vectors, reset, back, science, unsolved]}
