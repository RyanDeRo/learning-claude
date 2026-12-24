"""Cut the painted dojo into layers the app can move separately.

    tools/sprite-pipeline/.venv/bin/python tools/dojo/split_layers.py

In:  art examples/dojo/home.jpg (one flat painting)
Out: public/dojos/home/
  room.webp         the room: sky cut out of the window, bags painted out
  bag-left.webp     each bag alone, so it can swing
  bag-right.webp
  bamboo-left.webp  a copy of the leaves, laid over the painted ones to rustle
  bamboo-right.webp
  clouds.webp       drawn by this script; repeats sideways without a seam

Every box below is (left, top, right, bottom) in pixels of the painting.
The same boxes are listed in src/constants/dojoConfig.ts, which places the layers.
"""
import numpy as np
from PIL import Image, ImageDraw

SRC, OUT = "art examples/dojo/home.jpg", "public/dojos/home/"
BAGS = {"bag-left": (324, 150, 418, 588), "bag-right": (1244, 108, 1330, 584)}
# chain: (centre x, y where it splits in two, y where the leather starts)
CHAIN = {"bag-left": (370, 226, 278), "bag-right": (1287, 232, 284)}
BAMBOO = {"bamboo-left": (128, 225, 310, 535), "bamboo-right": (1504, 275, 1612, 548)}
WINDOW = [(0, 45), (218, 158), (218, 330), (140, 330), (62, 284), (0, 328)]  # sky, down to the mountain ridge

im = Image.open(SRC).convert("RGB")
rgb = np.asarray(im).astype(int)
hsv = np.asarray(im.convert("HSV")).astype(int)
hue, sat, val = hsv[..., 0], hsv[..., 1], hsv[..., 2]
H, W = val.shape


def grow(m, n=1):
    for _ in range(n):
        g = m.copy()
        g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
        m = g
    return m


def save(name, colors, mask, box=None):
    out = np.dstack([colors, np.where(mask, 255, 0)]).astype(np.uint8)
    img = Image.fromarray(out)
    (img.crop(box) if box else img).save(f"{OUT}{name}.webp", quality=88, method=6)


room = rgb.copy()
for name, (l, t, r, b) in BAGS.items():
    mask = np.zeros((H, W), bool)
    cx, split, top = CHAIN[name]
    # chain: grey metal and black outline. Only look close to where it hangs.
    for y in range(t, top):
        reach = 7 if y < split else 9 + (y - split) * 26 // (top - split)
        x0, x1 = cx - reach, cx + reach + 1
        mask[y, x0:x1] = ((sat[y] < 70) | (val[y] < 75))[x0:x1]
    # body: from the first to the last dark pixel of each row (keeps the white logo)
    for y in range(top, b):
        dark = np.flatnonzero(val[y, l:r] < 80)
        if len(dark) > 30:
            mask[y, l + dark[0]:l + dark[-1] + 1] = True
    save(name, rgb, mask, (l, t, r, b))
    # paint the wall over the hole: each half is filled from its own side
    hole = grow(mask, 2)
    for y in range(t, b):
        xs = np.flatnonzero(hole[y, l:r]) + l
        if not len(xs):
            continue
        a, z = xs[0], xs[-1]
        mid = (a + z) // 2
        for x in xs:
            room[y, x] = rgb[y, a - 1 - (x - a) % 5] if x <= mid else rgb[y, z + 1 + (z - x) % 5]

for name, (l, t, r, b) in BAMBOO.items():
    mask = np.zeros((H, W), bool)
    mask[t:b, l:r] = ((hue > 32) & (hue < 75) & (sat > 110) & (val > 60))[t:b, l:r]
    if name == "bamboo-left":
        mask[430:, :188] = False                      # treetops outside the window
    save(name, rgb, mask, (l, t, r, b))

shape = Image.new("L", (W, H))
ImageDraw.Draw(shape).polygon(WINDOW, fill=255)
R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
blue = (B > R + 45) & (G > R + 20) & (val > 190)     # open sky
cloud = (val > 205) & (sat < 60) & (B > R - 30)        # white cloud
sky = (np.asarray(shape) > 0) & (blue | cloud)
save("room", room, ~sky)

# Clouds: overlapping circles on a coarse grid, so they come out chunky like the rest
CW, CH, PX = 200, 60, 4
yy, xx = np.mgrid[0:CH, 0:CW]
rng = np.random.default_rng(7)
body, light = np.zeros((CH, CW), bool), np.zeros((CH, CW), bool)
for cx, base, size in [(28, 26, 11), (88, 48, 14), (138, 22, 8), (172, 42, 11)]:
    for i in range(9):
        k = i / 8 - 0.5
        rad = size * (1 - 1.5 * abs(k)) * rng.uniform(0.7, 1.0) + 1.5
        dx = (xx - cx - k * size * 3.4 + CW / 2) % CW - CW / 2   # wraps around the edge
        body |= (dx**2 + (yy - base + rad * 0.6) ** 2 < rad**2) & (yy < base)
        light |= (dx**2 + (yy - base + rad * 0.6 + 2) ** 2 < rad**2) & (yy < base - 2)
colors = np.where(light[..., None], [255, 255, 255], [196, 216, 240])
big = lambda a: a.repeat(PX, 0).repeat(PX, 1)
save("clouds", big(colors), big(body))
