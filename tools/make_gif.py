#!/usr/bin/env python3
"""warp11.net brand: joins the rendered button frames into the animated GIFs in badges/gif/.

tools/render_badges.js calls this script after it renders badges/frames/*.png.
"""
import json
import os

from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "badges")


def make_gif(name, spec):
    """Quantizes the frames in `spec` to one shared palette and writes the looping GIF gif/`name`.gif."""
    imgs = [Image.open(os.path.join(OUT, f["svg"].replace(".svg", ".png"))).convert("RGB") for f in spec]
    # one palette from all frames together, with no dither, keeps the pixels crisp and stable
    w, h = imgs[0].size
    sheet = Image.new("RGB", (w, h * len(imgs)))
    for i, im in enumerate(imgs):
        sheet.paste(im, (0, h * i))
    pal = sheet.quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    frames = [im.quantize(palette=pal, dither=Image.Dither.NONE) for im in imgs]
    os.makedirs(os.path.join(OUT, "gif"), exist_ok=True)
    frames[0].save(os.path.join(OUT, "gif", f"{name}.gif"), save_all=True, append_images=frames[1:],
                   duration=[f["ms"] for f in spec], loop=0, optimize=False, disposal=1)


def main():
    """Reads frames.json and writes one GIF for each entry in it."""
    with open(os.path.join(OUT, "frames", "frames.json")) as f:
        gifs = json.load(f)
    for name, spec in gifs.items():
        make_gif(name, spec)


if __name__ == "__main__":
    main()
