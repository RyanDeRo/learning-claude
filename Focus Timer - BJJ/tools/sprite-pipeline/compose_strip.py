"""Build an animation strip out of frames from strips that already exist.

    compose_strip.py public/fighters/woman promotion idle:0 idle:4 idle:5 ...

Used for the woman's promotion: the AI wouldn't draw a belt being taken off, so she
grips her belt, it changes color in the flash, and she pulls the new one tight.
Give 8 frames as animation:number (numbers start at 0).
"""
import sys
from PIL import Image

W, H = 128, 160
folder, name, *frames = sys.argv[1:]
strip = Image.new("RGBA", (W * len(frames), H))
for i, ref in enumerate(frames):
    src, n = ref.split(":")
    sheet = Image.open(f"{folder}/{src}.png").convert("RGBA")
    strip.paste(sheet.crop((int(n) * W, 0, (int(n) + 1) * W, H)), (i * W, 0))
strip.quantize(64, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(f"{folder}/{name}.png", optimize=True)
