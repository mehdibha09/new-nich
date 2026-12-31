"""Draw the channel artwork into channel/launch/. Usage: python3 channel/pipeline/brand.py"""
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from visuals import AMBER, BG, GREY, WHITE, craft, font  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "launch"


def logo(size, transparent=False):
    """A stitched amber patch with a P. Stays readable at 98 px and inside a circle crop."""
    s = 1200
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0) if transparent else BG + (255,))
    patch = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(patch)
    d.rounded_rectangle((250, 250, 950, 950), 150, fill=AMBER)
    for k in range(320, 860, 90):  # stitches on all four sides
        for box in ((k, 300, k + 46, 318), (k, 882, k + 46, 900), (300, k, 318, k + 46), (882, k, 900, k + 46)):
            d.rounded_rectangle(box, 9, fill=BG)
    d.text((600, 600), "P", font=font("head", 450), fill=BG, anchor="mm")
    im.alpha_composite(patch.rotate(8, Image.BICUBIC))
    return im.resize((size, size), Image.LANCZOS)


def space(w, h, seed):
    r = random.Random(seed)
    im = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(im)
    for _ in range(w * h // 5000):
        x, y, v = r.randrange(w), r.randrange(h), r.randrange(40, 150)
        d.ellipse((x, y, x + r.choice([2, 2, 3, 4]), y + 3), fill=(v, v, v + 25))
    return im


def wide(w, h, name_size, seed):
    """Name, promise and schedule, centred so that platform crops keep them."""
    im = space(w, h, seed)
    d = ImageDraw.Draw(im)
    cx, cy, k = w // 2, h // 2, name_size / 190
    badge = logo(int(300 * k), transparent=True)
    name_w = d.textlength("PATCHED", font=font("head", name_size))
    left = cx - (badge.width + name_w) / 2
    im.paste(badge, (int(left), int(cy - 70 * k - badge.height / 2)), badge)
    d.text((left + badge.width, cy - 70 * k), "PATCHED", font=font("head", name_size), fill=WHITE, anchor="lm")
    d.text((cx, cy + 75 * k), "Machines repaired when nobody could reach them", font=font("body", int(46 * k)), fill=WHITE, anchor="mm")
    d.text((cx, cy + 155 * k), "TRUE STORIES  ·  NEW SHORTS WED – SAT", font=font("mono", int(36 * k)), fill=AMBER, anchor="mm")
    return im, d


def main():
    (OUT / "youtube").mkdir(parents=True, exist_ok=True)
    (OUT / "meta").mkdir(parents=True, exist_ok=True)
    logo(800).convert("RGB").save(OUT / "youtube" / "avatar.png")
    logo(300, transparent=True).save(OUT / "youtube" / "watermark.png")
    banner, d = wide(2560, 1440, 190, 4)  # safe area: x 507-2053, y 509-932
    craft(d, 2300, 300, 1.4, GREY)  # decoration for TV screens only
    banner.save(OUT / "youtube" / "banner.jpg", quality=92)
    wide(1640, 624, 150, 8)[0].save(OUT / "meta" / "facebook-cover.jpg", quality=92)
    print("wrote artwork to", OUT)


if __name__ == "__main__":
    main()
