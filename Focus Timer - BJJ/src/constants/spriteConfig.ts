/**
 * Everything the app knows about fighter animations lives here.
 *
 * Each animation is ONE image: frames side by side, 128×160 px each, at
 * /fighters/{fighterId}/{animation}.png (made by tools/sprite-pipeline/slice_sheet.py).
 * The belt in the file is magenta and the skin is the original tone;
 * spriteRecolor.ts paints both when the sheet loads.
 */
export type AvatarState = 'idle' | 'training' | 'celebration' | 'discouraged' | 'promotion'

export const FRAME_W = 128
export const FRAME_H = 160

/** [frame number in the sheet, how long it stays on screen in ms] */
export type Step = [frame: number, ms: number]

export interface Animation {
  steps: Step[]
  /** true = repeat forever. false = play once, then fire onDone */
  loop: boolean
  /** Animation to switch to after playing once (default: hold the last frame) */
  then?: AvatarState
  /** Frame shown when the user's device asks for reduced motion */
  still: number
  /** Promotion only: from this step on, wear the NEW belt */
  newBeltFromStep?: number
}

// Some frames are skipped on purpose: the AI drew them with a heavier outline,
// so they would flash (idle 0+4, celebration 4, promotion 0+4, discouraged 0+7).
export const ANIMATIONS: Record<AvatarState, Animation> = {
  idle: {
    steps: [
      [2, 1100], [1, 900], [2, 1000], [3, 130], [2, 900], [1, 900], [2, 1100],
      [5, 260], [6, 520], [5, 200], [7, 500],
    ],
    loop: true,
    still: 2,
  },
  training: {
    steps: [[6, 260], [7, 220], [6, 200], [1, 220], [6, 200], [2, 170], [3, 360], [4, 260], [5, 190]],
    loop: true,
    still: 6,
  },
  celebration: {
    steps: [[0, 700], [1, 180], [2, 110], [3, 130], [5, 220], [6, 110], [7, 1500]],
    loop: false,
    then: 'idle',
    still: 7,
  },
  discouraged: {
    steps: [[1, 700], [2, 320], [3, 1000], [4, 700], [3, 800], [4, 600], [5, 1300], [6, 650]],
    loop: true,
    still: 3,
  },
  promotion: {
    steps: [[1, 600], [2, 800], [3, 1500], [5, 420], [6, 500], [7, 1900]],
    loop: false,
    then: 'idle',
    still: 7,
    newBeltFromStep: 2,
  },
}
