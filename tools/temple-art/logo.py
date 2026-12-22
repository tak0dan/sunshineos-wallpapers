"""Temple logo, cleaned from the draft logo-source.png: the flame "A" in red, open at the apex, around a white
column broken diagonally at the top, which completes the silhouette. The draft is on white, with a hand-drawn
break and a column pasted together from pieces: the background is keyed out, the shaft is one clean extrusion
and the break is redrawn along the drawn outline."""
import pathlib

import numpy as np
from PIL import Image, ImageDraw

SOURCE = pathlib.Path(__file__).with_name("logo-source.png")
BASE_TOP = 986                      # where the drawn base begins
SHAFT = (567, 704)                  # the shaft's sides just above it
TOP_SHAFT = (570, 700)              # and at the break (a slight taper)
GAP = 18                            # clear space between the column and the "A"
BREAK = [(568, 50), (576, 45), (590, 52), (606, 60), (611, 70), (620, 63), (634, 72), (648, 71), (655, 87),
         (668, 92), (674, 99), (687, 104), (696, 122), (700, 143)]


def red_strokes(rgb):
    """Key the red flame strokes out of the white paper, without a white fringe."""
    r, g, b = (rgb[..., i] for i in range(3))
    alpha = np.clip((255 - (g + b) / 2 - 12) / 200, 0, 1)
    alpha[r - g < 25] = 0                              # white, grey and black are not flame
    colour = (rgb - (1 - alpha[..., None]) * 255) / np.maximum(alpha, 0.01)[..., None]
    x = np.arange(rgb.shape[1])
    alpha[:, (x > SHAFT[0] - GAP) & (x < SHAFT[1] + GAP)] = 0
    return np.dstack([np.clip(colour, 0, 255), alpha * 255]).astype(np.uint8)


def column(source):
    """Shaft, break and base on a layer of their own."""
    size = source.size
    layer = Image.new("RGBA", size)
    profile = source.crop((SHAFT[0], 830, SHAFT[1], 831))       # one clean row of the fluting
    straight = profile.resize((profile.width, BASE_TOP - 40))
    # tapered as one quad, so the sides are straight lines: top-left, bottom-left, bottom-right, top-right of the input
    w, h = straight.size
    x0, x1 = TOP_SHAFT[0] - SHAFT[0], TOP_SHAFT[1] - SHAFT[0]
    top_scale = w / (x1 - x0)
    taper = straight.convert("RGBA").transform((w, h), Image.QUAD, (-x0 * top_scale, 0, 0, h, w, h, w + (w - x1) * top_scale, 0),
                                                Image.BICUBIC)
    layer.paste(taper, (SHAFT[0], 40))

    big = lambda points: [(x * 4, y * 4) for x, y in points]
    keep = Image.new("L", (size[0] * 4, size[1] * 4))
    ImageDraw.Draw(keep).polygon(big(BREAK + [(SHAFT[1] + 2, BASE_TOP), (SHAFT[0] - 2, BASE_TOP)]), fill=255)
    keep = keep.resize(size, Image.LANCZOS)
    layer.putalpha(Image.composite(layer.getchannel("A"), Image.new("L", size), keep))

    # the face of the fracture: rough stone, lit from the upper left
    face = Image.new("RGBA", (size[0] * 4, size[1] * 4))
    d = ImageDraw.Draw(face)
    depth = (13, 22, 17, 30, 19, 27, 16, 33, 21, 26, 18, 24, 15, 10)
    low = [(x, y + h) for (x, y), h in zip(BREAK, depth)]
    for i in range(len(BREAK) - 1):
        shade = (196, 172, 214, 184, 160)[i % 5]
        d.polygon(big([BREAK[i], BREAK[i + 1], low[i + 1], low[i]]), fill=(shade, shade, shade + 6, 255))
    d.line(big(BREAK), fill=(236, 236, 240, 255), width=14, joint="curve")
    d.line(big(low), fill=(140, 140, 148, 255), width=8, joint="curve")
    face = face.resize(size, Image.LANCZOS)
    face.putalpha(Image.composite(face.getchannel("A"), Image.new("L", size), layer.getchannel("A")))
    layer.alpha_composite(face)

    # the base is turned stone: symmetrical, its half width read row by row and smoothed
    grey = np.asarray(source.convert("L"))
    rows, halves, middles = [], [], []
    for y in range(BASE_TOP, 1100):
        xs = np.nonzero(grey[y, 500:770] < 244)[0]
        if len(xs) > 40:
            rows.append(y)
            halves.append((xs[-1] - xs[0]) / 2)
            middles.append(500 + (xs[-1] + xs[0]) / 2)
    middle = float(np.median(middles))
    halves = [float(np.median(halves[max(0, i - 3):i + 4])) for i in range(len(halves))]
    outline = [(middle - h, y) for y, h in zip(rows, halves)] + [(middle + h, y) for y, h in zip(rows, halves)][::-1]
    mask = Image.new("L", (size[0] * 4, size[1] * 4))
    ImageDraw.Draw(mask).polygon(big(outline), fill=255)
    mask = mask.resize(size, Image.LANCZOS)
    base = source.convert("RGBA")
    base.putalpha(mask)
    layer.alpha_composite(base)
    return layer


def build(width=512, height=504):
    source = Image.open(SOURCE).convert("RGB")
    art = Image.fromarray(red_strokes(np.asarray(source).astype(float)), "RGBA")
    art.alpha_composite(column(source))
    art = art.crop(art.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox())
    scale = min((width - 16) / art.width, (height - 8) / art.height)
    art = art.resize((round(art.width * scale), round(art.height * scale)), Image.LANCZOS)
    out = Image.new("RGBA", (width, height))
    out.alpha_composite(art, ((width - art.width) // 2, (height - art.height) // 2))
    return out


if __name__ == "__main__":
    l = build()
    l.save("out/logo.png")
    l.resize((256, 252), Image.LANCZOS).save("out/logo-256.png")
    m = Image.new("RGBA", l.size, (255, 255, 255, 0))
    m.putalpha(l.getchannel("A"))
    m.save("out/logo-mono.png")
