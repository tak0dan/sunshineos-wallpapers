#!/usr/bin/env python3
"""Temple's logo and wallpapers: the SunshineOS flame mark in the 16 colours of TempleOS, dithered pixel art,
with a temple under a rising sun where Sol has its sunburst. Usage: render-temple.py [SunshineOS logo.png]"""
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[1] / "temple"
BLACK, BLUE, RED, BROWN = (0, 0, 0), (0, 0, 170), (170, 0, 0), (170, 85, 0)
LGRAY, DGRAY, LBLUE, LRED = (170, 170, 170), (85, 85, 85), (85, 85, 255), (255, 85, 85)
YELLOW, WHITE = (255, 255, 85), (255, 255, 255)
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
W, H = 128, 126


def pick(ramp, t, x, y):
    """The ramp colour at t in 0..1, ordered-dithered between neighbours."""
    s = min(max(t, 0.0), 0.999) * (len(ramp) - 1)
    i = int(s)
    return ramp[i + (s - i > (BAYER[y % 4][x % 4] + 0.5) / 16)]


def outer_mark(source):
    """The flame-A of the SunshineOS logo without the sunburst: its largest connected shapes."""
    image = Image.open(source).convert("RGBA")
    image = image.crop(image.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox()).resize((W, H), Image.Resampling.LANCZOS)
    solid = {(x, y) for x in range(W) for y in range(H) if image.getpixel((x, y))[3] > 110}
    parts = []
    while solid:
        todo, part = [solid.pop()], set()
        while todo:
            x, y = todo.pop()
            part.add((x, y))
            for n in ((x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                if n in solid:
                    solid.remove(n)
                    todo.append(n)
        parts.append(part)
    biggest = max(map(len, parts))
    return image, set().union(*(p for p in parts if len(p) > biggest / 4))


def logo(source):
    image, mark = outer_mark(source)
    out = Image.new("RGBA", (W, H))
    light = {p: sum(image.getpixel(p)[:3]) / 765 for p in mark}
    low, high = min(light.values()), max(light.values())
    for x, y in mark:
        # fire from the tip down: yellow, brown, red; the source's own light and folds stay
        t = 0.62 * (1 - y / H) + 0.55 * (light[x, y] - low) / (high - low) - 0.05
        color = pick((RED, BROWN, LRED, YELLOW, YELLOW), t, x, y)
        edge = [(x + dx, y + dy) not in mark for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
        if edge[0] or edge[2]:
            color = WHITE if y < H * 0.45 else YELLOW          # lit edge
        elif edge[1] or edge[3]:
            color = RED                                         # shaded edge
        out.putpixel((x, y), (*color, 255))

    d = ImageDraw.Draw(out)
    cx, sun_y = 63, 70
    for k in range(9):                                          # rays
        a = math.pi * (1 + k / 8)
        length = 22 if k % 2 == 0 else 17
        d.line((cx + 11 * math.cos(a), sun_y + 11 * math.sin(a), cx + length * math.cos(a), sun_y + length * math.sin(a)),
               fill=YELLOW if k % 2 == 0 else BROWN)
    d.pieslice((cx - 8, sun_y - 8, cx + 8, sun_y + 8), 180, 360, fill=YELLOW)
    d.pieslice((cx - 4, sun_y - 4, cx + 4, sun_y + 4), 180, 360, fill=WHITE)
    d.polygon((cx, 72, cx + 19, 83, cx - 19, 83), fill=LGRAY, outline=WHITE)    # pediment
    d.line((cx, 76, cx, 81), fill=DGRAY)
    d.line((cx - 2, 78, cx + 2, 78), fill=DGRAY)
    d.rectangle((cx - 19, 84, cx + 19, 86), fill=WHITE)
    for x in (-17, -8, 5, 14):                                  # columns
        d.rectangle((cx + x, 87, cx + x + 3, 100), fill=LGRAY)
        d.line((cx + x, 87, cx + x, 100), fill=WHITE)
        d.line((cx + x + 3, 87, cx + x + 3, 100), fill=DGRAY)
    for n, color in enumerate((WHITE, LGRAY, DGRAY)):           # steps
        d.rectangle((cx - 21 - 3 * n, 101 + 3 * n, cx + 21 + 3 * n, 103 + 3 * n), fill=color)
    return out


def wallpaper(mark, seed, sky, x, scale):
    """A 320x180 VGA scene, scaled up without smoothing."""
    random.seed(seed)
    w, h, horizon = 320, 180, 132
    image = Image.new("RGB", (w, h))
    for py in range(h):
        for px in range(w):
            image.putpixel((px, py), pick(sky, (py / horizon) ** 2.2, px, py))
    d = ImageDraw.Draw(image)
    for _ in range(110):
        d.point((random.randrange(w), random.randrange(horizon - 30)), fill=random.choice((WHITE, LGRAY, DGRAY, LBLUE)))
    cx = int(w * x)
    for py in range(horizon, h):                                # tiled temple floor in perspective
        depth = (py - horizon + 1) / (h - horizon)
        for px in range(w):
            tile = (int((px - cx) / (6 + 40 * depth) + 1000) + int(6 / (depth + 0.12))) % 2
            image.putpixel((px, py), pick((BLACK, DGRAY, BROWN), depth * 0.75 if tile else depth * 0.2, px, py))
    d.line((0, horizon, w, horizon), fill=BROWN)
    m = mark.resize((round(W * scale), round(H * scale)), Image.Resampling.NEAREST)
    image.paste(m, (cx - m.width // 2, horizon - m.height + 6), m)
    return image.resize((3840, 2160), Image.Resampling.NEAREST)


def main():
    source = sys.argv[1] if len(sys.argv) > 1 else OUT.parent / "sol/logo.png"
    OUT.mkdir(exist_ok=True)
    art = logo(source)
    mark = art.resize((512, 504), Image.Resampling.NEAREST)
    mark.save(OUT / "logo.png", optimize=True)
    art.resize((256, 252), Image.Resampling.NEAREST).save(OUT / "logo-256.png", optimize=True)
    mono = Image.new("RGBA", mark.size, (255, 255, 255, 0))
    mono.putalpha(mark.getchannel("A"))
    mono.save(OUT / "logo-mono.png", optimize=True)
    scenes = (((BLACK, BLUE, RED, BROWN), 0.5, 0.82), ((BLACK, BLACK, BLUE, LBLUE), 0.5, 0.7),
              ((BLACK, RED, BROWN, YELLOW), 0.5, 0.95), ((BLACK, BLUE, DGRAY, LGRAY), 0.72, 0.62),
              ((BLACK, BLACK, DGRAY, BROWN), 0.28, 0.55))
    for n, (sky, x, scale) in enumerate(scenes, 1):
        image = wallpaper(art, n, sky, x, scale)
        image.save(OUT / f"wallpaper-{n}-3840x2160.jpg", quality=92)
        image.resize((1920, 1080), Image.Resampling.NEAREST).save(OUT / f"wallpaper-{n}-1920x1080.jpg", quality=92)


if __name__ == "__main__":
    main()
