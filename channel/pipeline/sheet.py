"""Review sheet from the encoded MP4: 2 s steps for the first 30 s, then every 6 s.
Usage: python3 channel/pipeline/sheet.py <episode dir>   -> build/review-sheet.jpg
"""
import json
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw

ep = Path(sys.argv[1])
total = json.loads((ep / "timing.json").read_text())["total"]
times = [*range(0, 30, 2), *range(30, int(total), 6)]
sheet = Image.new("RGB", (5 * 384, (len(times) + 4) // 5 * 216), "white")
frame = str(ep / "build" / "f.png")
for i, t in enumerate(times):
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-ss", str(t), "-i", str(ep / "final.mp4"),
                    "-frames:v", "1", frame], check=True)
    cell = Image.open(frame).resize((380, 214))
    d = ImageDraw.Draw(cell)
    d.rectangle((0, 188, 46, 204), fill=(200, 0, 0))
    d.text((5, 190), f"{t}s", fill="white")
    sheet.paste(cell, (i % 5 * 384, i // 5 * 216))
sheet.save(ep / "build" / "review-sheet.jpg", quality=85)
