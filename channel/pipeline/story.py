"""Data-driven renderer for vertical Shorts and 16:9 long videos.

Usage:  python3 channel/pipeline/story.py <episode dir> [--stills] [--qa] [--reuse-audio]
Input:  <dir>/story.json   Outputs: final.mp4, cover.jpg, captions.srt, timing.json, chapters.txt

Script markup: {shown|spoken} gives a different on-screen and spoken form, *word* highlights a caption word.
"""
import argparse
import difflib
import json
import math
import random
import re
import subprocess
import sys
from functools import lru_cache
from multiprocessing import get_context
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
import visuals as V  # noqa: E402

FPS = 30
TOKEN = re.compile(r"\*?\{[^|}]*\|[^}]*\}[.,:;?!]?\*?|\S+")
S = {}  # per-process render state


def ffmpeg():
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


# ---------- script -> narrator chunks ----------

def chunks(text, size):
    out, shown, spoken = [], [], []
    for raw in TOKEN.findall(text):
        hi = "*" in raw
        tok = raw.replace("*", "")
        m = re.match(r"\{([^|]*)\|([^}]*)\}(.*)", tok)
        a, b = (m[1] + m[3], m[2] + m[3]) if m else (tok, tok)
        shown.append(f"*{a}*" if hi else a)
        spoken.append(b)
        if len(shown) >= size or re.search(r"[.,:;?!]$", a):
            out.append([" ".join(shown), " ".join(spoken)])
            shown, spoken = [], []
    if shown:
        out.append([" ".join(shown), " ".join(spoken)])
    # never leave a single orphan word: join it to the caption it belongs to
    merged = []
    for c in out:
        if merged and len(c[0].split()) == 1 and not re.search(r"[.,:;?!]\*?$", merged[-1][0]):
            merged[-1] = [merged[-1][0] + " " + c[0], merged[-1][1] + " " + c[1]]
        else:
            merged.append(c)
    return merged


def audio_spec(spec):
    size = 3 if spec["format"] == "short" else 6
    return {"voice": spec["voice"], "speed": spec["speed"], "scenes": [
        {"visual": s.get("sfx", "plain"), "pause": s.get("pause", .25), "chunks": chunks(s["text"], size)}
        for s in spec["scenes"]]}


# ---------- drawing helpers ----------

@lru_cache(maxsize=24)
def load(name):
    im = Image.open(S["images"] / name).convert("RGB")
    im.thumbnail((2600, 2600))
    return im


@lru_cache(maxsize=24)
def blurred(name, w, h):
    small = V.kenburns(load(name), w // 8, h // 8, 0).filter(ImageFilter.GaussianBlur(5))
    return Image.blend(Image.new("RGB", (w, h), V.BG), small.resize((w, h), Image.BICUBIC), .35)


@lru_cache(maxsize=4)
def starfield(w, h):
    r = random.Random(3)
    im = Image.new("RGB", (w, h), V.BG)
    d = ImageDraw.Draw(im)
    for _ in range(w * h // 5000):
        x, y, v = r.randrange(w), r.randrange(h), r.randrange(40, 150)
        d.ellipse((x, y, x + r.choice([1, 2, 2, 3]), y + 2), fill=(v, v, v + 25))
    return im


@lru_cache(maxsize=4)
def shade(w, h, top, bottom):
    g = Image.new("L", (1, h), 0)
    for y in range(h):
        a = 0
        if y < top:
            a = int(190 * (1 - y / top))
        if y > bottom:
            a = int(215 * min(1, (y - bottom) / (h * .17)))
        g.putpixel((0, y), a)
    return g.resize((w, h))


def fitted(d, xy, s, size, fill, maxw, stroke=6, kind="head"):
    while size > 24 and d.textlength(s, font=V.font(kind, size)) > maxw:
        size -= 4
    V.text(d, xy, s, size, fill, kind, "mm", stroke)


# ---------- diagrams, drawn on a 1000 x 900 panel ----------

def d_fit(d, t, p, v):
    """A square filter that will not go into a round hole."""
    cx = 500
    d.ellipse((cx - 185, 450, cx + 185, 820), outline=V.WHITE, width=14, fill=(4, 6, 12))
    V.text(d, (cx, 870), "LUNAR MODULE: ROUND", 44, V.GREY)
    bounce = abs(math.sin(t * 4.2)) ** .6
    y = 110 + 120 * (1 - bounce)
    d.rounded_rectangle((cx - 165, y, cx + 165, y + 330), 14, fill=(70, 78, 100), outline=V.AMBER, width=12)
    for k in range(1, 5):
        d.line((cx - 165 + k * 66, y + 12, cx - 165 + k * 66, y + 318), fill=(110, 118, 140), width=8)
    V.text(d, (cx, 50), "COMMAND MODULE: SQUARE", 44, V.AMBER)
    if bounce < .45:
        V.mark(d, cx + 320, 500, False, V.RED, 70, 26)


def d_list(d, t, p, v):
    items = v["items"]
    for i, item in enumerate(items):
        k = V.ease((p * 1.25 - i / len(items)) * 6)
        if k <= 0:
            continue
        y = 120 + i * 170
        x = 60 + (1 - k) * 300
        d.rounded_rectangle((x, y, x + 880, y + 140), 20, fill=(16, 22, 40), outline=(70, 84, 120), width=4)
        V.mark(d, x + 85, y + 70, not v.get("bad"), V.RED if v.get("bad") else V.GREEN, 34, 14)
        V.text(d, (x + 170, y + 70), item, 70, V.WHITE, "head", "lm")


def d_co2(d, t, p, v):
    """CO2 level: climbs, then falls once the adapter is connected (values: Apollo 13 Mission Report)."""
    d.rounded_rectangle((40, 60, 960, 800), 28, fill=(4, 6, 12), outline=(60, 70, 100), width=4)
    V.text(d, (500, 125), "CARBON DIOXIDE IN THE CABIN", 48, V.GREY)
    base, top = 720, 260
    pts = [(0, 1.5), (.25, 5), (.45, 10), (.6, 14.9), (.68, 6), (.76, 1.6), (1, 1.2)]
    q = min(1, p * 1.4) if v.get("mode") == "fall" else .6 * min(1, p * 1.4)
    line = []
    for i in range(101):
        u = i / 100
        if u > q:
            break
        for (a, x), (b, y) in zip(pts, pts[1:]):
            if a <= u <= b:
                val = x + (y - x) * (u - a) / (b - a)
        line.append((90 + 820 * u, base - (base - top) * val / 15))
    col = V.GREEN if q > .68 else V.RED
    if len(line) > 1:
        d.line(line, fill=col, width=16, joint="curve")
        x, y = line[-1]
        d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=col)
    d.line((90, base, 910, base), fill=(70, 84, 120), width=4)
    label = "DOWN AGAIN" if q > .74 else "RISING"
    V.text(d, (500, 200), label, 70, col)
    V.text(d, (500, 765), "simplified: peak 14.9 mm Hg", 30, V.GREY, "body")


def d_computers(d, t, p, v):
    rows = [("CCS", "COMMANDS"), ("AACS", "POINTING"), ("FDS", "DATA")]
    for i, (a, b) in enumerate(rows):
        y = 90 + i * 250
        on = v.get("on") == a
        col = V.AMBER if on else (80, 96, 140)
        d.rounded_rectangle((70, y, 930, y + 200), 26, fill=(16, 22, 40), outline=col, width=12 if on else 5)
        V.text(d, (130, y + 100), a, 100, col if on else V.WHITE, "head", "lm")
        V.text(d, (880, y + 100), b, 56, V.WHITE, "head", "rm")
        if on and int(t * 3) % 2 == 0:
            d.ellipse((430, y + 80, 470, y + 120), fill=V.AMBER)
    V.text(d, (500, 860), "each one has a backup", 36, V.GREY, "body")


def d_memory(d, t, p, v):
    """Illustrative memory grid: dead block, then code split into free space."""
    cols, rows, cell = 22, 18, 40
    ox, oy = 60, 90
    r = random.Random(5)
    used = {(y, x): r.random() < .7 for y in range(rows) for x in range(cols)}
    dead = [(y, x) for y in range(7, 10) for x in range(8, 12)]
    free = [k for k, u in used.items() if not u and k not in dead]
    targets = free[3::len(free) // len(dead)][:len(dead)]
    mode = v.get("mode", "dead")
    for (y, x), u in used.items():
        fill = (46, 90, 160) if u else (20, 28, 48)
        if mode == "moved":
            if (y, x) in dead:
                fill = (60, 20, 24)
            elif (y, x) in targets:
                fill = V.AMBER if int(t * 2 + x) % 5 else V.WHITE
        elif (y, x) in dead and mode != "healthy":
            fill = RED_A if int(t * 5) % 2 == 0 else (110, 20, 20)
        d.rectangle((ox + x * cell, oy + y * cell, ox + x * cell + cell - 7, oy + y * cell + cell - 7), fill=fill)
    if mode == "split":
        for i, ((y0, x0), (y1, x1)) in enumerate(zip(dead, targets)):
            k = V.ease((p - .1 - i * .04) * 3.5)
            if k <= 0:
                continue
            x = ox + (x0 + (x1 - x0) * k) * cell
            y = oy + (y0 + (y1 - y0) * k) * cell
            d.rectangle((x, y, x + cell - 7, y + cell - 7), fill=V.AMBER)
    V.text(d, (500, 40), "FLIGHT DATA SYSTEM MEMORY", 48, V.GREY)
    V.text(d, (500, 865), "simplified diagram, not real addresses", 32, V.GREY, "body")


RED_A = V.RED


def d_signal(d, t, p, v):
    V.earth(d, 120, 420, 90)
    V.craft(d, 850, 420, 1.2)
    d.line((230, 420, 760, 420), fill=(60, 72, 110), width=5)
    back = v.get("mode") == "back"
    q = min(1, p * 1.15)
    x = 760 - 530 * q if back else 230 + 530 * q
    col = V.GREEN if back else V.AMBER
    d.ellipse((x - 30, 390, x + 30, 450), fill=col)
    V.text(d, (120, 570), "EARTH", 44, V.GREY)
    V.text(d, (850, 590), "VOYAGER 1", 44, V.GREY)
    V.text(d, (500, 180), v.get("top", "SIGNAL TRAVEL TIME"), 60, V.WHITE)
    total = v.get("hours", 22.5)
    V.text(d, (500, 720), f"{total * q:04.1f} HOURS", 130, col)


def d_binary(d, t, p, v):
    d.rounded_rectangle((40, 40, 960, 860), 28, fill=(4, 6, 12), outline=(60, 70, 100), width=4)
    V.text(d, (90, 100), "DOWNLINK // VOYAGER 1", 40, V.GREY, "mono", "lm")
    r = random.Random(int(t * 8))
    mode = v.get("mode", "broken")
    for row in range(11):
        if mode == "ok":
            line = ["TEMP   OK", "POWER  OK", "MEMORY OK", "RADIO  OK", "STATUS GOOD"][row % 5]
            if row / 11 > p * 1.6:
                break
            V.text(d, (180, 200 + row * 55), line, 44, V.GREEN, "mono", "lm")
        elif mode == "carrier":
            pts = [(70 + i * 4, 450 + 130 * math.sin(i / 7 - t * 9)) for i in range(216)]
            d.line(pts, fill=V.AMBER, width=8)
            V.text(d, (500, 730), "CARRIER ONLY. NO DATA.", 50, V.RED)
            break
        else:
            bits = "01" * 15 if row % 3 else "".join(r.choice("01") for _ in range(30))
            V.text(d, (500, 200 + row * 55), bits, 42, V.RED, "mono")


def d_timeline(d, t, p, v):
    years = [("1981", "BAD SETTINGS"), ("2023", "DEAD CHIP"), ("2026", "BAD SETTINGS")]
    d.line((170, 100, 170, 800), fill=(70, 84, 120), width=10)
    for i, (year, cause) in enumerate(years):
        if p * 3.6 < i:
            break
        y = 150 + i * 300
        d.ellipse((140, y - 30, 200, y + 30), fill=V.AMBER)
        V.text(d, (260, y - 10), year, 130, V.WHITE, "head", "lm")
        shown = cause if (i < 2 or v.get("solved")) else "?"
        V.text(d, (260, y + 100), f"DATA STOPS: {shown}", 48, V.GREY, "head", "lm")


DIAGRAMS = {"fit": d_fit, "list": d_list, "co2": d_co2, "computers": d_computers,
            "memory": d_memory, "signal": d_signal, "binary": d_binary, "timeline": d_timeline}


# ---------- one scene ----------

def scene_image(v, t, dur, w, h):
    """Background + visual of one scene, without captions."""
    short = h > w
    p = min(1.0, t / max(dur, .01))
    if "img" in v:
        im = load(v["img"])
        z0, z1 = v.get("z", [1.0, 1.12])
        fx, fy = v.get("f", [.5, .5])
        if v.get("fit") == "contain":
            c = blurred(v["img"], w, h).copy()
            bw, bh = (w, int(h * .6)) if short else (int(w * .9), int(h * .86))
            scale = min(bw / im.width, bh / im.height)
            fw, fh = int(im.width * scale) & ~1, int(im.height * scale) & ~1
            c.paste(V.kenburns(im, fw, fh, p, 1.0, 1.08, fx, fy), ((w - fw) // 2, int(h * (.46 if short else .45)) - fh // 2))
        else:
            c = V.kenburns(im, w, h, p, z0, z1, fx, fy)
        if v.get("side"):
            c = blurred(v["img"], w, h).copy()
            scale = h * .8 / im.height
            fw, fh = int(im.width * scale) & ~1, int(im.height * scale) & ~1
            c.paste(V.kenburns(im, fw, fh, p, 1.0, 1.1), (int(w * .3) - fw // 2, int(h * .45) - fh // 2))
            sd = ImageDraw.Draw(c)
            for i, line in enumerate(v["side"]):
                k = V.ease((t - .25 - i * .35) * 4)
                if k > 0:
                    fitted(sd, (w * .69 + (1 - k) * 160, h * .36 + i * 210), line, 190, V.AMBER if i else V.WHITE, w * .46, 8)
        if v.get("dim"):
            c = Image.blend(Image.new("RGB", (w, h), V.BG), c, v["dim"])
        c.paste(Image.new("RGB", (w, h), V.BG), (0, 0), shade(w, h, int(h * .27), int(h * (.56 if short else .68))))
    else:
        c = starfield(w, h).copy()
        # a slow drift keeps title cards and diagrams from looking frozen
        c = c.resize((w, h), Image.BILINEAR, box=(p * 18, p * 10, w - 18 + p * 18, h - 10 + p * 10))
    d = ImageDraw.Draw(c)
    if v.get("diagram"):
        panel = Image.new("RGBA", (1000, 900), (0, 0, 0, 0))
        DIAGRAMS[v["diagram"]](ImageDraw.Draw(panel), t, p, v)
        if short:
            c.paste(panel, (40, 330), panel)
        else:
            panel = panel.resize((956, 860), Image.LANCZOS)
            c.paste(panel, ((w - 956) // 2, 40), panel)
        d = ImageDraw.Draw(c)
    if v.get("big") and p >= v.get("big_at", 0):
        k = 1 + .25 * (1 - V.ease((t - v.get("big_at", 0) * dur) / .2)) if v.get("big_at") else 1
        lines = v["big"]
        size = int((150 if short else 200) * k)
        gap = int(size * 1.12)
        y = v.get("y", 420 if short else 470) - gap * (len(lines) - 1) / 2
        for i, line in enumerate(lines):
            col = (V.RED if v.get("red") else V.AMBER) if i == len(lines) - 1 else V.WHITE
            fitted(d, (w / 2, y + i * gap), line, size, col, w - (140 if short else 240), 9)
        if v.get("sub"):
            fitted(d, (w / 2, y + len(lines) * gap - 20), v["sub"], 52, V.WHITE, w - 160, 4)
    if v.get("label"):
        col = V.RED if v.get("red") else V.AMBER
        V.pill(d, w / 2, 290 if short else 80, v["label"], col, V.WHITE if v.get("red") else (0, 0, 0), 44 if short else 36)
    if v.get("credit"):
        if short:
            V.text(d, (60, 1545), v["credit"], 24, (170, 175, 190), "body", "lm")
        else:
            V.text(d, (w - 30, h - 24), v["credit"], 22, (170, 175, 190), "body", "rm", 2)
    return c


def shot_at(v, t, dur, cues):
    """Split a scene into its shots, cutting on the caption change nearest each even division."""
    shots = v.get("shots")
    if not shots:
        return v, t, dur
    edges = [0.0]
    for i in range(1, len(shots)):
        want = dur * i / len(shots)
        near = min(cues or [want], key=lambda c: abs(c - want))
        cut = near if abs(near - want) < 1.2 and near > edges[-1] + 1 else want
        edges.append(cut)
    edges.append(dur)
    i = max(k for k in range(len(shots)) if edges[k] <= t or k == 0)
    return shots[i], t - edges[i], edges[i + 1] - edges[i]


def push_in(c, z):
    w, h = c.size
    dx, dy = w * (1 - 1 / z) / 2, h * (1 - 1 / z) / 2
    return c.resize((w, h), Image.BILINEAR, box=(dx, dy, w - dx, h - dy))


def long_caption(c, cap, words, t):
    """Large caption with the word being spoken lit up (timing estimated from letter count)."""
    d = ImageDraw.Draw(c)
    w, h = c.size
    size = 62
    while True:
        f = V.font("body", size)
        space = size * .28
        widths = [d.textlength(x, font=f) for x, _ in words]
        width = sum(widths) + space * (len(words) - 1)
        if width <= 1760 or size <= 40:
            break
        size -= 4
    said = (t - cap["start"]) / max(.1, (cap["end"] - cap["start"]) * .92)
    total = sum(len(x) + 1 for x, _ in words)
    x, y, seen = w / 2 - width / 2, 975, 0
    d.rounded_rectangle((x - 28, y - 50, x + width + 28, y + 50), 18, fill=(0, 0, 0))
    for (word, hi), ww in zip(words, widths):
        now = seen / total <= said < (seen + len(word) + 1) / total
        seen += len(word) + 1
        d.text((x, y), word, font=f, fill=V.AMBER if now or hi else V.WHITE, anchor="lm")
        x += ww + space


def caption(c, t):
    cap = next((x for x in S["captions"] if x["start"] <= t < x["end"]), None)
    if not cap:
        return
    d = ImageDraw.Draw(c)
    w, h = c.size
    short = h > w
    words, hi = [], False
    for word in cap["text"].split():
        hi = hi or word.startswith("*")
        words.append((word.replace("*", ""), hi))
        if word.endswith("*"):
            hi = False
    if not short:
        return long_caption(c, cap, words, t)
    kind, size = "head", 112
    if short:
        words = [(x.upper(), y) for x, y in words]
    maxw = 880
    while True:
        f = V.font(kind, size)
        space = size * .28
        width = sum(d.textlength(x, font=f) for x, _ in words) + space * (len(words) - 1)
        if width <= maxw or size <= 34:
            break
        size -= 4
    x, y = 530 - width / 2, 1365
    for word, h_ in words:
        d.text((x, y), word, font=f, fill=V.AMBER if h_ else V.WHITE, anchor="lm", stroke_width=9, stroke_fill=(0, 0, 0))
        x += d.textlength(word, font=f) + space


def frame(n):
    t = n / FPS
    scenes = S["scenes"]
    i = next((i for i, s in enumerate(scenes) if s["start"] <= t < s["end"]), len(scenes) - 1)
    s = scenes[i]
    w, h = S["size"]
    v, since, length = shot_at(S["visuals"][i], t - s["start"], s["end"] - s["start"], s["cues"])
    c = scene_image(v, since, length, w, h)
    if h < w and "img" not in v:
        c = push_in(c, 1.0 + .07 * min(1.0, since / max(length, .01)))  # diagrams never sit still
    if t > .2 and since < .18:
        z = 1 + (.07 if h > w else .03) * (1 - V.ease(since / .18))
        dx, dy = w * (1 - 1 / z) / 2, h * (1 - 1 / z) / 2
        c = c.resize((w, h), Image.BILINEAR, box=(dx, dy, w - dx, h - dy))
    caption(c, t)
    d = ImageDraw.Draw(c)
    if h > w:
        V.text(d, (60, 180), "PATCHED", 44, V.AMBER, anchor="lm", stroke=2)
        d.rectangle((0, 0, int(w * t / S["total"]), 8), fill=V.AMBER)
    else:
        V.text(d, (36, 44), "PATCHED", 36, V.AMBER, anchor="lm", stroke=2)
        title = S["chapters"][i]
        if title and i and t - s["start"] < 3.5:
            f = V.font("head", 46)
            tw = d.textlength(title.upper(), font=f)
            x = w - (tw + 60) * V.ease((t - s["start"]) / .3)
            d.rectangle((x, 130, w, 206), fill=V.AMBER)
            d.text((x + 28, 168), title.upper(), font=f, fill=(0, 0, 0), anchor="lm")
    return c


def init(ep_dir, spec, timing):
    S.update(timing)
    S["images"] = Path(ep_dir) / "images"
    S["size"] = (1080, 1920) if spec["format"] == "short" else (1920, 1080)
    S["visuals"] = [s["v"] for s in spec["scenes"]]
    S["chapters"] = [s.get("chapter") for s in spec["scenes"]]


def frame_bytes(n):
    return frame(n).tobytes()


def cover(ep, spec):
    v = spec["cover"]
    w, h = (1080, 1920) if spec["format"] == "short" else (1280, 720)
    im = load(v["img"])
    fx, fy = v.get("f", [.5, .5])
    z = v.get("zoom", 1.0)
    c = V.kenburns(im, w, h, 0, z, z, fx, fy)
    d = ImageDraw.Draw(c)
    if spec["format"] == "short":
        c.paste(Image.new("RGB", (w, h), V.BG), (0, 0), shade(w, h, 500, 960))
        for i, line in enumerate(v["lines"]):
            fitted(d, (540, 1150 + i * 180), line, 180, V.AMBER if i == len(v["lines"]) - 1 else V.WHITE, 940, 10)
    else:
        grad = Image.new("L", (w, 1))
        for x in range(w):
            grad.putpixel((x, 0), int(235 * max(0, min(1, (820 - x) / 420))))
        c.paste(Image.new("RGB", (w, h), V.BG), (0, 0), grad.resize((w, h)))
        d = ImageDraw.Draw(c)
        for i, line in enumerate(v["lines"]):
            V.text(d, (50, 190 + i * 170), line, 150, V.AMBER if i == len(v["lines"]) - 1 else V.WHITE, "head", "lm", 7)
    c.save(ep / "cover.jpg", quality=92)


def stamp(s):
    ms = int(round(s * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def qa(ep, spec, timing):
    video = str(ep / "final.mp4")

    def run(*a):
        return subprocess.run([ffmpeg(), "-hide_banner", *a], capture_output=True, text=True).stderr

    info = run("-i", video)
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info).groups()
    dur = int(h) * 3600 + int(m) * 60 + float(s)
    loud = run("-i", video, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-")
    summary = loud[loud.rfind("Summary:"):]
    lufs = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summary)[1])
    peak = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", summary)[1])
    black = run("-i", video, "-vf", "blackdetect=d=0.1:pix_th=0.05:pic_th=0.999", "-an", "-f", "null", "-").count("black_start")
    silent = run("-i", video, "-vn", "-af", "silencedetect=n=-45dB:d=1.2", "-f", "null", "-").count("silence_start")
    from faster_whisper import WhisperModel

    wav = str(ep / "build" / "qa.wav")
    run("-y", "-i", video, "-vn", "-ac", "1", "-ar", "16000", wav)
    segs, _ = WhisperModel("small.en", device="cpu", compute_type="int8").transcribe(wav, language="en", condition_on_previous_text=False)
    heard = " ".join(x.text.strip() for x in segs)

    def norm(x):
        return re.sub(r"[^a-z0-9 ]", "", x.lower().replace("-", " ")).split()

    script = " ".join(c[0] for sc in audio_spec(spec)["scenes"] for c in sc["chunks"]).replace("*", "")
    sm = difflib.SequenceMatcher(None, norm(script), norm(heard), autojunk=False)
    lo, hi = (25, 45) if spec["format"] == "short" else (210, 345)
    size = Path(video).stat().st_size / 1e6
    checks = [
        ("Resolution", ("1080x1920" if spec["format"] == "short" else "1920x1080") in info, spec["format"]),
        (f"Duration {lo}-{hi} s", lo <= dur <= hi, f"{dur:.1f} s"),
        ("Loudness -14 LUFS (±1.5)", abs(lufs + 14) <= 1.5, f"{lufs} LUFS"),
        ("True peak <= -1 dBTP", peak <= -1.0, f"{peak} dBFS"),
        ("No black frames", black == 0, black),
        ("No silent gap over 1.2 s", silent == 0, silent),
        ("Speech matches script >= 88%", sm.ratio() >= .88, f"{sm.ratio():.0%}"),
        ("Voice >= 12 dB above music/SFX", timing["voice_over_bed_db"] >= 12, f"{timing['voice_over_bed_db']} dB"),
        ("File under 100 MB", size < 100, f"{size:.1f} MB"),
    ]
    longest = 0.0
    for sc, tm in zip(spec["scenes"], timing["scenes"]):
        length = tm["end"] - tm["start"]
        at = 0.0
        while at < length - .01:
            _, since, part = shot_at(sc["v"], at, length, tm["cues"])
            longest = max(longest, part)
            at += max(.1, part - since)
    if spec["format"] == "long":
        checks.append(("No picture held over 8 s", longest <= 8, f"{longest:.1f} s"))
    out = [f"# QA: {spec['id']}", "", "| Check | Result | Value |", "|---|---|---|"]
    out += [f"| {n} | {'PASS' if ok else 'FAIL'} | {val} |" for n, ok, val in checks]
    out += ["", "Not checked by machine: a person should listen once on a phone speaker.", "", "## Differences between script and transcript", ""]
    a, b = norm(script), norm(heard)
    out += [f"- script `{' '.join(a[i:j])}` / heard `{' '.join(b[k:m_])}`" for op, i, j, k, m_ in sm.get_opcodes() if op != "equal"]
    (ep / "qa.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--qa", action="store_true", help="only check an existing final.mp4")
    ap.add_argument("--reuse-audio", action="store_true")
    a = ap.parse_args()
    ep = Path(a.episode).resolve()
    spec = json.loads((ep / "story.json").read_text())
    build = ep / "build"
    build.mkdir(exist_ok=True)
    if a.qa:
        return qa(ep, spec, json.loads((ep / "timing.json").read_text()))

    if a.reuse_audio and (ep / "timing.json").exists() and (build / "mix.wav").exists():
        timing = json.loads((ep / "timing.json").read_text())
    else:
        import audio

        voice, scenes, captions = audio.narrate(audio_spec(spec))
        ratio = audio.mix_master(voice, scenes, str(build / "mix.wav"))
        timing = {"total": len(voice) / audio.SR, "scenes": scenes, "captions": captions, "voice_over_bed_db": round(ratio, 1)}
        (ep / "timing.json").write_text(json.dumps(timing, indent=1))
    srt = [f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text'].replace('*', '')}\n" for i, c in enumerate(timing["captions"], 1)]
    (ep / "captions.srt").write_text("\n".join(srt))
    chapters = [f"{int(t['start']) // 60}:{int(t['start']) % 60:02} {s['chapter']}" for s, t in zip(spec["scenes"], timing["scenes"]) if s.get("chapter")]
    if chapters:
        (ep / "chapters.txt").write_text("\n".join(chapters) + "\n")
    print(f"duration {timing['total']:.1f}s")
    init(ep, spec, timing)
    cover(ep, spec)
    w, h = S["size"]

    if a.stills:
        times = [0.0]
        for sc, tm in zip(spec["scenes"], timing["scenes"]):
            n = len(sc["v"].get("shots", [1]))
            times += [tm["start"] + (tm["end"] - tm["start"]) * (k + .7) / n for k in range(n)]
        cells = [frame(int(x * FPS)) for x in times]
        tw, th = (270, 480) if h > w else (384, 216)
        cols = 6 if h > w else 5
        sheet = Image.new("RGB", (cols * (tw + 6), math.ceil(len(cells) / cols) * (th + 6)), "white")
        for i, c in enumerate(cells):
            sheet.paste(c.resize((tw, th)), (i % cols * (tw + 6), i // cols * (th + 6)))
        sheet.save(build / "stills.jpg", quality=82)
        return

    cmd = [ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
           "-i", str(build / "mix.wav"), "-af", "loudnorm=I=-14:TP=-2:LRA=11", "-ar", "48000",
           "-c:v", "libx264", "-preset", "medium", "-crf", "21" if h > w else "24", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", str(ep / "final.mp4")]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with get_context("spawn").Pool(3, initializer=init, initargs=(str(ep), spec, timing)) as pool:
        for b in pool.imap(frame_bytes, range(int(timing["total"] * FPS)), chunksize=6):
            proc.stdin.write(b)
    proc.stdin.close()
    if proc.wait():
        raise SystemExit("ffmpeg failed")
    print("wrote", ep / "final.mp4")


if __name__ == "__main__":
    main()
