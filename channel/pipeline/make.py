"""Build one episode.

Usage:  python3 channel/pipeline/make.py channel/episodes/001-voyager-chip
Flags:  --audio-only   regenerate narration/music and timing, skip video
        --stills       write a contact sheet of frames to <episode>/build/stills.jpg (fast visual check)
Outputs: final.mp4, cover.jpg, captions.srt, timing.json
"""
import argparse
import json
import subprocess
import sys
from multiprocessing import get_context
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import visuals as V  # noqa: E402
import scenes_ep002  # noqa: E402

V.SCENES.update(scenes_ep002.SCENES)

FPS = 30


def ffmpeg():
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


STATE = {}


def init(ep_dir, timing):
    STATE["number"] = int(Path(ep_dir).name.split("-")[0])
    V.IMAGES = Path(ep_dir) / "images"
    STATE.update(timing)


def caption(c, t):
    cap = next((x for x in STATE["captions"] if x["start"] <= t < x["end"]), None)
    if not cap:
        return
    d = ImageDraw.Draw(c)
    words, hi = [], False
    for w in cap["text"].split():
        start = w.startswith("*")
        hi = hi or start
        words.append((w.replace("*", "").upper(), hi))
        if "*" in w[1 if start else 0:]:
            hi = False
    size = 108
    while True:
        f = V.font("head", size)
        space = size * .28
        width = sum(d.textlength(w, font=f) for w, _ in words) + space * (len(words) - 1)
        if width <= 880 or size <= 60:
            break
        size -= 4
    # pop-in: scale up over the first 3 frames
    pop = .86 + .14 * V.ease((t - cap["start"]) / .1)
    f = V.font("head", int(size * pop))
    space = size * pop * .28
    width = sum(d.textlength(w, font=f) for w, _ in words) + space * (len(words) - 1)
    x = 530 - width / 2
    for w, h in words:
        d.text((x, 1365), w, font=f, fill=V.AMBER if h else V.WHITE, anchor="lm", stroke_width=9, stroke_fill=(0, 0, 0))
        x += d.textlength(w, font=f) + space


def frame(n):
    t = n / FPS
    scenes = STATE["scenes"]
    s = next((s for s in scenes if s["start"] <= t < s["end"]), scenes[-1])
    c = Image.new("RGB", (V.W, V.H), V.BG)
    V.SCENES[s["visual"]](c, t - s["start"], s["end"] - s["start"], s["cues"])
    # short punch-in at every cut (not on the first frame, which must be readable)
    since = t - s["start"]
    if s["start"] > 0 and since < .2:
        z = 1 + .07 * (1 - V.ease(since / .2))
        dx, dy = V.W * (1 - 1 / z) / 2, V.H * (1 - 1 / z) / 2
        c = c.resize((V.W, V.H), Image.BILINEAR, box=(dx, dy, V.W - dx, V.H - dy))
    caption(c, t)
    d = ImageDraw.Draw(c)
    V.text(d, (60, 180), "PATCHED", 44, V.AMBER, anchor="lm", stroke=2)
    V.text(d, (232, 182), f"EP. {STATE['number']:02d}", 28, V.WHITE, "mono", "lm", 2)
    d.rectangle((0, 0, int(V.W * t / STATE["total"]), 8), fill=V.AMBER)
    return c


def frame_bytes(n):
    return frame(n).tobytes()


def stamp(s):
    ms = int(round(s * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def cover(ep, spec):
    V.IMAGES = ep / "images"
    c = Image.new("RGB", (V.W, V.H), V.BG)
    V.photo(c, spec["image"], 0, 1.18, 1.18, .72, .45)
    d = ImageDraw.Draw(c)
    # all words sit inside the centre 2:3 area (y 150..1770) that search grids keep
    V.text(d, (540, 330), spec["kicker"], 80, V.WHITE, stroke=5)
    for i, line in enumerate(spec["lines"]):
        V.text(d, (540, 1160 + i * 165), line, 170, V.AMBER if i == 1 else V.WHITE, stroke=9)
    V.pill(d, 540, 455, spec["tag"], V.RED, V.WHITE, 60, "head")
    c.save(ep / "cover.jpg", quality=92)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--audio-only", action="store_true")
    ap.add_argument("--stills", action="store_true")
    a = ap.parse_args()
    ep = Path(a.episode).resolve()
    spec = json.loads((ep / "episode.json").read_text())
    build = ep / "build"
    build.mkdir(exist_ok=True)
    cover(ep, spec["cover"])

    if a.stills and (ep / "timing.json").exists():
        timing = json.loads((ep / "timing.json").read_text())
    else:
        import audio

        voice, scenes, captions = audio.narrate(spec)
        ratio = audio.mix_master(voice, scenes, str(build / "mix.wav"))
        timing = {"total": len(voice) / audio.SR, "scenes": scenes, "captions": captions, "voice_over_bed_db": round(ratio, 1)}
        (ep / "timing.json").write_text(json.dumps(timing, indent=1))
        srt = [f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text'].replace('*', '')}\n" for i, c in enumerate(captions, 1)]
        (ep / "captions.srt").write_text("\n".join(srt))
    print(f"duration {timing['total']:.1f}s")
    if a.audio_only:
        return
    init(ep, timing)

    if a.stills:
        times = []
        for s in timing["scenes"]:
            span = s["end"] - s["start"]
            times += [s["start"] + span * .35, s["end"] - .15]
        times[0] = 0
        sheet = Image.new("RGB", (6 * 360, 4 * 640), "white")
        for i, t in enumerate(times[:24]):
            sheet.paste(frame(int(t * FPS)).resize((356, 634)), (i % 6 * 360, i // 6 * 640))
        sheet.save(build / "stills.jpg", quality=85)
        return

    cmd = [ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{V.W}x{V.H}", "-r", str(FPS), "-i", "-",
           "-i", str(build / "mix.wav"), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(ep / "final.mp4")]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    # "spawn", never "fork": the parent holds TTS/ASR models and their threads, which deadlocks forked workers
    with get_context("spawn").Pool(initializer=init, initargs=(str(ep), timing)) as pool:
        for b in pool.imap(frame_bytes, range(int(timing["total"] * FPS)), chunksize=8):
            proc.stdin.write(b)
    proc.stdin.close()
    if proc.wait():
        raise SystemExit("ffmpeg failed")
    print("wrote", ep / "final.mp4")


if __name__ == "__main__":
    main()
