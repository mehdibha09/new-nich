"""Automated checks on a finished episode. Usage: python3 channel/pipeline/qa.py <episode dir>

Writes qa.md and build/final_sheet.jpg (frames taken from the encoded MP4; always look at it).
"""
import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

from faster_whisper import WhisperModel
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from make import ffmpeg  # noqa: E402

ep = Path(sys.argv[1]).resolve()
video = str(ep / "final.mp4")
spec = json.loads((ep / "episode.json").read_text())
timing = json.loads((ep / "timing.json").read_text())


def run(*args):
    return subprocess.run([ffmpeg(), "-hide_banner", *args], capture_output=True, text=True).stderr


info = run("-i", video)
h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info).groups()
duration = int(h) * 3600 + int(m) * 60 + float(s)
loud = run("-i", video, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-")
summary = loud[loud.rfind("Summary:"):]
lufs = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summary).group(1))
peak = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", summary).group(1))
black = run("-i", video, "-vf", "blackdetect=d=0.1:pix_th=0.05:pic_th=0.999", "-an", "-f", "null", "-").count("black_start")
frozen = re.findall(r"freeze_duration: ([\d.]+)", run("-i", video, "-vf", "freezedetect=n=-60dB:d=2.5", "-an", "-f", "null", "-"))
silent = run("-i", video, "-vn", "-af", "silencedetect=n=-45dB:d=0.8", "-f", "null", "-").count("silence_start")

wav = str(ep / "build" / "qa.wav")
run("-y", "-i", video, "-vn", "-ac", "1", "-ar", "16000", wav)
segments, _ = WhisperModel("small.en", device="cpu", compute_type="int8").transcribe(wav, language="en", word_timestamps=True, condition_on_previous_text=False)
words = [w for seg in segments for w in seg.words]
heard = " ".join(w.word.strip() for w in words)


def normalise(s):
    return re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ")).split()


script = " ".join(c[0] for sc in spec["scenes"] for c in sc["chunks"]).replace("*", "").replace("22½", "22 and a half")
matcher = difflib.SequenceMatcher(None, normalise(script), normalise(heard), autojunk=False)
score = matcher.ratio()
diffs = [f"{op}: script={normalise(script)[a:b]} heard={normalise(heard)[c:d]}" for op, a, b, c, d in matcher.get_opcodes() if op != "equal"]
longest_caption = max(c["end"] - c["start"] for c in timing["captions"])
shortest_caption = min(c["end"] - c["start"] for c in timing["captions"])

checks = [
    ("Resolution 1080x1920", "1080x1920" in info, "1080x1920"),
    ("30 fps, H.264, AAC", "30 fps" in info and "h264" in info and "aac" in info, "ok"),
    ("Duration 61-90 s", 61 <= duration <= 90, f"{duration:.1f} s"),
    ("Loudness -14 LUFS (±1.5)", abs(lufs + 14) <= 1.5, f"{lufs} LUFS"),
    ("True peak <= -1 dBTP", peak <= -1.0, f"{peak} dBFS"),
    ("No black frames", black == 0, str(black)),
    ("No frozen picture over 2.5 s", not frozen, str(frozen or "none")),
    ("No silent gaps over 0.8 s", silent == 0, str(silent)),
    ("Speech matches script (>= 90%)", score >= .9, f"{score:.0%}"),
    ("Captions 0.3-2.6 s each", shortest_caption >= .3 and longest_caption <= 2.6, f"{shortest_caption:.2f}-{longest_caption:.2f} s"),
    ("First caption at 0 s", timing["captions"][0]["start"] < .05, f"{timing['captions'][0]['start']:.2f} s"),
    ("Voice at least 12 dB above music/SFX", timing.get("voice_over_bed_db", 0) >= 12, f"{timing.get('voice_over_bed_db')} dB"),
    ("File under 100 MB (GitHub limit)", Path(video).stat().st_size < 100e6, f"{Path(video).stat().st_size / 1e6:.1f} MB"),
]
report = [f"# QA report: {spec['id']}", "", "| Check | Result | Value |", "|---|---|---|"]
report += [f"| {n} | {'PASS' if ok else 'FAIL'} | {v} |" for n, ok, v in checks]
report += ["", "## Transcript of the final mix (whisper small.en)", "", heard, "", "## Differences from script (usually number formatting)", ""]
report += [f"- {d}" for d in diffs] or ["- none"]
notes = ep / "qa-notes.md"
if notes.exists():
    report += ["", notes.read_text()]
(ep / "qa.md").write_text("\n".join(report) + "\n")
print("\n".join(report))

# frames from the encoded file, one every ~2.7 s
sheet = Image.new("RGB", (6 * 360, 4 * 640), "white")
for i in range(24):
    t = 0 if i == 0 else duration * i / 24
    out = str(ep / "build" / "f.png")
    run("-y", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", out)
    cell = Image.open(out).resize((356, 634))
    ImageDraw.Draw(cell).text((8, 610), f"{t:.1f}s", fill="white")
    sheet.paste(cell, (i % 6 * 360, i // 6 * 640))
sheet.save(ep / "build" / "final_sheet.jpg", quality=85)
