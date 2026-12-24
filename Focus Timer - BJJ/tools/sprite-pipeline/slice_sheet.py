"""
Turn one AI-generated sprite sheet (grid of poses, plain background, magenta belt)
into a game-ready horizontal strip of same-size frames.

Usage: python slice_sheet.py <sheet> <out.png> --rows 2 --cols 4 [--belt blue] [--stand 332]

- Background: flood-filled from the edges, so the white gi inside the dark outline is safe.
- Scale: ONE factor for the whole sheet, so the fighter never changes size between frames.
- Ground: the lowest foot of each frame sits on the same line, and the feet are centered.
- --stand: standing height in the SHEET's pixels. Pass the same value for every sheet of a
  fighter, or a sheet full of crouches would be scaled up to fill the frame.
- Belt: comes out pure magenta (the app repaints it), or a rank color with --belt for previews.
- Color: ONE shared palette for all frames, which stops colors flickering.
"""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image
from recolor_belt import BELTS, belt_masks, recolor

FW, FH, PAD = 128, 160, 4


def flood(bg):
    seen = np.zeros_like(bg); seen[0], seen[-1], seen[:, 0], seen[:, -1] = bg[0], bg[-1], bg[:, 0], bg[:, -1]
    while True:
        g = seen.copy()
        g[1:] |= seen[:-1]; g[:-1] |= seen[1:]; g[:, 1:] |= seen[:, :-1]; g[:, :-1] |= seen[:, 1:]
        g &= bg
        if (g == seen).all(): return seen
        seen = g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sheet"); ap.add_argument("out")
    ap.add_argument("--rows", type=int, default=2); ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--belt", choices=BELTS); ap.add_argument("--stand", type=float); ap.add_argument("--height", type=int, default=140)
    a = ap.parse_args()
    im = np.array(Image.open(a.sheet).convert("RGB")).astype(int)
    key = np.median(np.concatenate([im[:8].reshape(-1, 3), im[-8:].reshape(-1, 3)]), 0)
    fg = ~flood(np.abs(im - key).max(2) < 26)
    e = fg.copy()                                   # trim 1px: removes the light halo outside the outline
    e[1:] &= fg[:-1]; e[:-1] &= fg[1:]; e[:, 1:] &= fg[:, :-1]; e[:, :-1] &= fg[:, 1:]
    fg = e
    h, w = im.shape[0] // a.rows, im.shape[1] // a.cols
    # split rows/columns at the emptiest line near each grid boundary
    def cuts(prof, n, size):
        out = [0]
        for i in range(1, n):
            c, r = i * size, size // 6
            out.append(c - r + int(np.argmin(prof[c - r:c + r])))
        return out + [len(prof)]
    ry = cuts(fg.sum(1), a.rows, h); cells = []
    for r in range(a.rows):
        cx = cuts(fg[ry[r]:ry[r + 1]].sum(0), a.cols, w)
        for c in range(a.cols):
            m = np.zeros_like(fg); m[ry[r]:ry[r + 1], cx[c]:cx[c + 1]] = fg[ry[r]:ry[r + 1], cx[c]:cx[c + 1]]
            ys, xs = np.where(m); 
            solid = np.where(m.sum(1) > 12)[0]; y0, y1 = solid[0], solid[-1] + 1
            low = xs[ys > y1 - (y1 - y0) * .12]
            cells.append((m, y0, y1, (low.min() + low.max()) / 2))
            print(f"frame {len(cells)}: height {y1 - y0}, feet x {cells[-1][3] - c * w:.0f}")
    scale = a.height / (a.stand or max(c[2] - c[1] for c in cells))
    frames = []
    for m, y0, y1, fx in cells:
        rgba = np.dstack([im, m * 255]).astype(np.uint8)
        cw, ch = FW / scale, FH / scale
        x0, yb = fx - cw / 2, y1 + PAD / scale        # center on the feet
        box = (x0, yb - ch, x0 + cw, yb)
        prem = rgba.astype(float); prem[..., :3] *= (m[..., None])
        chans = [np.array(Image.fromarray(prem[..., i].astype(np.float32)).transform((FW, FH), Image.EXTENT, box, Image.BICUBIC) if scale > 1 else
                 Image.fromarray(prem[..., i].astype(np.float32)).crop(tuple(round(v) for v in box)).resize((FW, FH), Image.BOX)) for i in range(4)]
        al = chans[3] / 255
        rgb = np.dstack(chans[:3]) / np.maximum(al, 1e-3)[..., None]
        out = np.dstack([np.clip(rgb, 0, 255), (al > .5) * 255]).astype(np.uint8); out[al <= .5] = 0
        frames.append(out)
    strip = np.concatenate(frames, 1)
    rgb, t, k, kb = belt_masks(strip)
    strip = recolor(strip, rgb, t, k, kb, BELTS[a.belt] if a.belt else (255, 0, 255))
    op = strip[..., 3] > 0
    pal = Image.fromarray(strip[op][:, :3].reshape(1, -1, 3)).quantize(64, Image.Quantize.MEDIANCUT, dither=0)
    strip[op, :3] = np.array(pal.convert("RGB")).reshape(-1, 3)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    # 64 colors + transparent fit in one palette: far smaller than full-color PNG
    Image.fromarray(strip).quantize(65, Image.Quantize.FASTOCTREE, dither=0).save(a.out, optimize=True)


if __name__ == "__main__":
    main()
