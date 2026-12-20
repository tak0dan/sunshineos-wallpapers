#!/usr/bin/env python3
"""Render restrained logo-led wallpaper variants from each Sun's transparent logo."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter


ROOT = Path(__file__).resolve().parents[1]
PALETTES = {
    "sol": ((15, 13, 20), (240, 145, 35)),
    "sirius": ((7, 15, 29), (35, 155, 255)),
    "betelgeuse": ((7, 19, 13), (55, 190, 85)),
    "capella": ((22, 18, 8), (238, 185, 35)),
    "polaris": ((13, 16, 23), (190, 220, 244)),
    "canopus": ((19, 10, 28), (160, 95, 235)),
    "eirwen": ((6, 17, 30), (82, 218, 255)),
    "eliz": ((27, 8, 20), (238, 112, 175)),
    "midra": ((10, 9, 5), (232, 171, 24)),
    "priorus": ((18, 8, 28), (205, 143, 45)),
}
SIZES = ((1920, 1080), (3840, 2160))


def render(sun: str, size: tuple[int, int]) -> Image.Image:
    width, height = size
    base, accent = PALETTES[sun]
    cx, cy = int(width * 0.77), int(height * 0.66)
    image = Image.new("RGB", size, base).convert("RGBA")
    glow = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(glow)
    radius = int(width * 0.20)
    draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=(*accent, 22))
    glow = glow.filter(ImageFilter.GaussianBlur(max(10, width // 70)))
    image = Image.alpha_composite(image, glow)

    logo_path = ROOT / sun / "logo.png"
    logo = Image.open(logo_path).convert("RGBA")
    target_height = int(height * 0.36)
    logo.thumbnail((int(width * 0.33), target_height), Image.Resampling.LANCZOS)
    x, y = int(width * 0.68), int(height * 0.52)
    x = min(x, width - logo.width - int(width * 0.08))
    y = min(y, height - logo.height - int(height * 0.08))

    alpha = logo.getchannel("A")
    glow_layer = Image.new("RGBA", size, (0, 0, 0, 0))
    logo_glow = Image.new("RGBA", logo.size, (*accent, 0))
    logo_glow.putalpha(alpha.filter(ImageFilter.GaussianBlur(max(10, width // 100))).point(lambda a: a // 4))
    glow_layer.alpha_composite(logo_glow, (x, y))
    image = Image.alpha_composite(image.convert("RGBA"), glow_layer)
    image.alpha_composite(logo, (x, y))
    return image.convert("RGB")


def main() -> None:
    for sun in PALETTES:
        for width, height in SIZES:
            path = ROOT / sun / "collection" / f"logo-minimal-{width}x{height}.jpg"
            path.parent.mkdir(parents=True, exist_ok=True)
            render(sun, (width, height)).save(path, "JPEG", quality=94, optimize=True, progressive=True)


if __name__ == "__main__":
    main()
