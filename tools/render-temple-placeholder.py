#!/usr/bin/env python3
"""Placeholder logo and wallpapers of the Temple sun, until it has artwork of its own. Replace the files in temple/."""
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[1] / "temple"
GOLD, ORANGE = (255, 214, 40), (222, 128, 36)


def logo():
    image = Image.new("RGBA", (2048, 2016))
    d = ImageDraw.Draw(image)
    d.ellipse((784, 60, 1264, 540), fill=GOLD)
    d.polygon((1024, 560, 1940, 1040, 108, 1040), fill=ORANGE)
    d.rectangle((188, 1100, 1860, 1220), fill=GOLD)
    for x in (260, 696, 1152, 1588):
        d.rectangle((x, 1280, x + 200, 1720), fill=ORANGE)
    d.rectangle((108, 1780, 1940, 1940), fill=GOLD)
    return image.resize((512, 504), Image.Resampling.LANCZOS)


def wallpaper(mark, top, bottom, size_of_mark, x):
    w, h = 3840, 2160
    gradient = Image.new("RGB", (1, h))
    for y in range(h):
        gradient.putpixel((0, y), tuple(round(a + (b - a) * y / (h - 1)) for a, b in zip(top, bottom)))
    image = gradient.resize((w, h))
    m = mark.resize((size_of_mark, round(size_of_mark * 504 / 512)), Image.Resampling.LANCZOS)
    image.paste(m, (round(w * x - m.width / 2), (h - m.height) // 2), m)
    return image


def main():
    OUT.mkdir(exist_ok=True)
    mark = logo()
    mark.save(OUT / "logo.png", optimize=True)
    mark.resize((256, 252), Image.Resampling.LANCZOS).save(OUT / "logo-256.png", optimize=True)
    mono = Image.new("RGBA", mark.size, (255, 255, 255, 0))
    mono.putalpha(mark.getchannel("A"))
    mono.save(OUT / "logo-mono.png", optimize=True)
    scenes = (((24, 18, 34), (92, 54, 30), 900, 0.5), ((10, 14, 30), (40, 30, 60), 700, 0.5),
              ((60, 34, 20), (16, 10, 14), 1100, 0.5), ((18, 24, 36), (110, 76, 36), 640, 0.72),
              ((8, 8, 12), (30, 22, 18), 500, 0.28))
    for n, (top, bottom, size, x) in enumerate(scenes, 1):
        image = wallpaper(mark, top, bottom, size, x)
        image.save(OUT / f"wallpaper-{n}-3840x2160.jpg", quality=90)
        image.resize((1920, 1080), Image.Resampling.LANCZOS).save(OUT / f"wallpaper-{n}-1920x1080.jpg", quality=90)


if __name__ == "__main__":
    main()
