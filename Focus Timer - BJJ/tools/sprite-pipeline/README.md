# Sprite pipeline

Turns one AI-drawn sheet (8 frames, 2 rows of 4) into the animation strip the app plays.
How to get the AI-drawn sheet: see the `pixel-art` skill.

## One-time setup

```bash
cd tools/sprite-pipeline
python3 -m venv .venv
.venv/bin/pip install Pillow numpy
```

## Slice a sheet

Run from the project folder:

```bash
tools/sprite-pipeline/.venv/bin/python tools/sprite-pipeline/slice_sheet.py \
  "art examples/animation-sheets/male/idle.jpeg" public/fighters/base/idle.png --stand 334
```

It removes the gray background, trims the light edge around the outline, puts every
frame's feet on the same spot, shrinks to 128×160 per frame, and saves a 64-color PNG.

`--stand` is the standing height in the raw image: 334 for the man, 322 for the woman.
Use the same number for every sheet of one fighter.

Skin tones and belts are not made here. The app paints them (`src/utils/spriteRecolor.ts`).

## Reuse frames you already have

`compose_strip.py` builds a new strip from existing ones. The woman's promotion:

```bash
tools/sprite-pipeline/.venv/bin/python tools/sprite-pipeline/compose_strip.py public/fighters/woman promotion \
  idle:0 idle:4 idle:5 idle:5 idle:6 idle:6 celebration:6 celebration:7
```

Run it again if you ever re-slice her idle or celebration sheets.

## Old scripts

`liftsubject`, `normalize.py`, `recolor_skin.py` and `recolor_belt.py` made the still
sprites in `public/sprites/`. They go away together with those files.
