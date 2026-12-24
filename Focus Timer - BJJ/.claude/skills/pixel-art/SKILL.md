---
name: pixel-art
description: Create or process FightFocus fighter animations and dojo art — writing AI prompts for 8-frame sprite sheets, slicing them with tools/sprite-pipeline, setting frame timing, and cutting dojo paintings into moving layers. Use when making a new fighter, a new animation, a new dojo, or changing skin tones or belt colors.
paths: "**/*.{png,jpg,jpeg,webp}"
when_to_use: Sprite sheets, AI art prompts for fighters, new characters, new animations, belt colors, skin tones, gym/dojo backgrounds, sprite pipeline
---

# FightFocus art system

If this file and the PRD (7.3a, 7.5) disagree, the PRD wins. Then fix this file.

## The core idea: draw few, script the rest

| Thing | How it's made |
|---|---|
| Fighter (`base` = man, `woman`) | AI-drawn, 5 sheets each |
| Animation (`idle`, `training`, `celebration`, `discouraged`, `promotion`) | One AI image with 8 frames |
| 6 skin tones, 5 belt colors | Painted by the app: `src/utils/spriteRecolor.ts` |
| Speed, frame order, looping | `src/constants/spriteConfig.ts` |

Never ask the AI for one image per skin tone or belt. It can't keep a character identical across that many images.

## Why whole sheets, not single poses

When all 8 frames are drawn in ONE image, the face, outline and proportions match. Poses generated one at a time drift.

## Making a fighter's sheets (Gemini, free)

1. **First sheet: `celebration`.** Attach 1 or 2 pictures of the character that share the same outline thickness. A reference with a heavier outline leaks into some frames.
2. **Other four sheets:** attach ONLY that first sheet, one fresh chat per animation.
3. Save the raw images as `art examples/animation-sheets/{male,female}/{animation}.jpeg`.

```
Generate an image now: a new pixel art sprite sheet for a friendly martial arts video game,
using this same game character in the same layout. 8 animation frames in a grid of 2 rows of 4,
evenly spaced, no text, no borders. [ONE SENTENCE ON THE MOVE], facing the viewer, feet in the
same spot. Frames in order: 1) ..., 2) ..., [up to 8]. Keep the character design, [HAIR], white
uniform, thin outline, pixel size, scale and art style identical to the attached sheet in every
frame. The belt is solid flat magenta #FF00FF. Plain solid light gray background, no shadows.
```

Keep the meaning of each frame number the same as the existing fighters, so one timing setup fits everyone. The sheets in `art examples/animation-sheets/` show the order.

**When Gemini misbehaves:**
- It writes a prompt instead of drawing: reply "Yes, generate that image now, using the attached images as the character reference."
- It errors: describe the character as a "game character", and use calm words. Avoid wording about loosening or removing the belt or uniform.
- It keeps declining a scene: don't fight it. Build the animation from frames you already have with `compose_strip.py` (the woman's `promotion` was made this way).
- It takes 1 to 4 minutes. Don't reload the page.

**Accept a sheet only if:** 8 separate full bodies, same face in all, even outline thickness, belt clearly magenta, no magenta elsewhere.

## Slicing

```bash
tools/sprite-pipeline/.venv/bin/python tools/sprite-pipeline/slice_sheet.py \
  "art examples/animation-sheets/female/idle.jpeg" public/fighters/woman/idle.png --stand 322
```

`--stand` is the fighter's standing height in the raw image. Use ONE number for all of a fighter's sheets (man 334, woman 322), or they change size between animations.

If one frame looks off (heavier outline, odd face), skip it in `spriteConfig.ts` before regenerating the sheet.

## The magenta belt

The gi is white, so a white belt can't be found by color. Magenta appears nowhere else, so the app can find every belt pixel and repaint it, like a green screen. Belt paint runs after skin paint, because brown belts look like skin.

Stripes are never drawn on the fighter. They live on the belt badge (`BeltDisplay`).

## Dojos

One wide painting, cut into layers by `tools/dojo/split_layers.py`, placed by `src/constants/dojoConfig.ts`.

- Phones only see a 4:3 slice of the painting. `cropLeft` picks which slice. Check that anything you animate is inside it.
- The empty space behind a swinging bag is filled by the script. Small swings only, since the fill is rough.
- The four light settings (morning, day, dusk, night) are colors laid over the same painting. No extra art needed.
- For a new dojo: paint it, copy the script's boxes for the new picture, add one entry to `dojoConfig.ts`, and check the feet position in `DojoScene.tsx`.

## Checks before committing

- Every skin tone and belt: no pink fringe, hair and gi unchanged
- Feet stay on one spot, no frame flashes
- Light, dusk and night: fighter still readable
