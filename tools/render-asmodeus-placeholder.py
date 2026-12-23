#!/usr/bin/env python3
"""Asmodeus placeholder set: Sol's flame-A silhouette in crimson-to-purple and plain dark scenes.
Replace with real artwork; file names and sizes already follow the other suns."""
import pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parents[1]
CRIMSON, PURPLE, BASE = (0xB8, 0x19, 0x6F), (0x5E, 0x21, 0x8F), (0x14, 0x10, 0x1A)  # from TODO/tasks/18-asmodeus.md (OKLCH, design-math)
SIZES = ((1920, 1080), (3840, 2160))


def logo() -> Image.Image:
    sol = np.asarray(Image.open(ROOT / "sol" / "logo.png").convert("RGBA")).astype(float)
    al = sol[..., 3] / 255
    m = al > 0.02
    reach = np.zeros_like(m)
    for y, x in [(100, 259), (450, 40), (450, 475)]:  # the two flame strokes; Sol's sun motif is dropped
        reach[y, x - 3:x + 3] = m[y, x - 3:x + 3]
    for _ in range(900):
        g = reach.copy()
        g[1:] |= reach[:-1]; g[:-1] |= reach[1:]; g[:, 1:] |= reach[:, :-1]; g[:, :-1] |= reach[:, 1:]
        g &= m
        if (g == reach).all():
            break
        reach = g
    al = np.where(reach, al, 0)
    t = np.linspace(0, 1, 512)[:, None] * np.ones((1, 512))
    lum = (0.2126 * sol[..., 0] + 0.7152 * sol[..., 1] + 0.0722 * sol[..., 2]) / 255
    k = np.clip(0.55 * t + 0.45 * (1 - lum), 0, 1)[..., None]
    rgb = np.array(CRIMSON) * (1 - k) + np.array(PURPLE) * k
    return Image.fromarray(np.dstack([rgb, al * 255]).astype(np.uint8), "RGBA")


def scene(size, variant: int, quiet: bool) -> Image.Image:
    w, h = size
    img = Image.new("RGB", size, BASE)
    px = np.asarray(img).astype(float)
    yy, xx = np.mgrid[0:h, 0:w]
    cx, cy = (0.5, 0.5, 0.3, 0.7, 0.5, 0.77)[variant % 6] * w, (0.5, 0.45, 0.55, 0.5, 0.62, 0.66)[variant % 5] * h
    d = np.hypot(xx - cx, yy - cy) / (0.55 * w)
    glow = np.clip(1 - d, 0, 1) ** 2 * (0.25 if quiet else 0.55)
    mix = np.array(CRIMSON) * (1 - xx[..., None] / w) + np.array(PURPLE) * (xx[..., None] / w)
    img = Image.fromarray(np.clip(px * (1 - glow[..., None]) + mix * glow[..., None], 0, 255).astype(np.uint8))
    lg = logo()
    lg.thumbnail((int(w * (0.20 if quiet else 0.30)), int(h * (0.34 if quiet else 0.5))), Image.LANCZOS)
    img = img.convert("RGBA")
    gl = Image.new("RGBA", img.size, (0, 0, 0, 0))
    halo = Image.new("RGBA", lg.size, (*CRIMSON, 0))
    halo.putalpha(lg.getchannel("A").filter(ImageFilter.GaussianBlur(w // 100)).point(lambda a: a // 3))
    gl.alpha_composite(halo, (int(cx - lg.width / 2), int(cy - lg.height / 2)))
    img = Image.alpha_composite(img, gl)
    img.alpha_composite(lg, (int(cx - lg.width / 2), int(cy - lg.height / 2)))
    return img.convert("RGB")


def main() -> None:
    out = ROOT / "asmodeus"
    (out / "collection").mkdir(parents=True, exist_ok=True)
    lg = logo()
    lg.save(out / "logo.png")
    lg.resize((256, 256), Image.LANCZOS).save(out / "logo-256.png")
    mono = Image.new("RGBA", lg.size, (255, 255, 255, 0)); mono.putalpha(lg.getchannel("A")); mono.save(out / "logo-mono.png")
    for w, h in SIZES:
        for i in range(1, 6):
            scene((w, h), i, False).save(out / f"wallpaper-{i}-{w}x{h}.jpg", quality=92, optimize=True, progressive=True)
        for i, name in enumerate(("abstract", "ascii", "logo-minimal", "minimal", "professional", "unique")):
            scene((w, h), i + 1, True).save(out / "collection" / f"{name}-{w}x{h}.jpg", quality=92, optimize=True, progressive=True)


if __name__ == "__main__":
    main()
