/**
 * Everything the app knows about a dojo lives here.
 *
 * A dojo is one painting cut into layers (tools/dojo/split_layers.py), so parts
 * of it can move. All positions are pixels of the ORIGINAL painting, which makes
 * them easy to read off in any image viewer. DojoScene.tsx does the math.
 *
 * To add a dojo: make the layers, then add one entry shaped like HOME_DOJO.
 */
export type TimeOfDay = 'morning' | 'day' | 'dusk' | 'night'

/** [left, top, right, bottom] in painting pixels */
export type Box = [number, number, number, number]

interface MovingPart {
  src: string
  box: Box
  motion: 'swing' | 'rustle'
  /** Seconds per back-and-forth. Different numbers keep parts out of sync. */
  seconds: number
}

export interface Light {
  /** CSS background seen through the window */
  sky: string
  /** Color laid over the room. White = no change, darker = darker room. */
  tint: string
  /** 0 to 1: how bright the lamps glow */
  lamps: number
  /** 0 to 1: how visible the clouds are */
  clouds: number
}

export interface Dojo {
  width: number
  height: number
  /** Left edge of what a phone sees. The painting is wider than the screen. */
  cropLeft: number
  room: string
  clouds: string
  /** Where the sky shows through */
  window: Box
  parts: MovingPart[]
  /** Center of each lamp bulb, and the glow's radius */
  lamps: [x: number, y: number, radius: number][]
  light: Record<TimeOfDay, Light>
}

export const HOME_DOJO: Dojo = {
  width: 1672,
  height: 941,
  cropLeft: 76,
  room: '/dojos/home/room.webp',
  clouds: '/dojos/home/clouds.webp',
  window: [0, 40, 220, 340],
  parts: [
    { src: '/dojos/home/bag-left.webp', box: [324, 150, 418, 588], motion: 'swing', seconds: 4.6 },
    { src: '/dojos/home/bag-right.webp', box: [1244, 108, 1330, 584], motion: 'swing', seconds: 5.3 },
    { src: '/dojos/home/bamboo-left.webp', box: [128, 225, 310, 535], motion: 'rustle', seconds: 3.7 },
    { src: '/dojos/home/bamboo-right.webp', box: [1504, 275, 1612, 548], motion: 'rustle', seconds: 4.3 },
  ],
  lamps: [
    [323, 78, 150], [835, 78, 150], [1349, 78, 150], [494, 178, 110], [1177, 178, 110],
  ],
  light: {
    morning: { sky: 'linear-gradient(#8fc4ee, #ffd9b0)', tint: '#fff0e2', lamps: 0.25, clouds: 0.9 },
    day: { sky: 'linear-gradient(#3f96ea, #a8d8f8)', tint: '#ffffff', lamps: 0.15, clouds: 1 },
    dusk: { sky: 'linear-gradient(#5b4a9c, #f08a5a)', tint: '#e8b0a4', lamps: 0.6, clouds: 0.6 },
    night: { sky: 'linear-gradient(#0b1136, #27346e)', tint: '#6a74b4', lamps: 1, clouds: 0.2 },
  },
}

/** Uses the clock on the user's phone. */
export function timeOfDay(date = new Date()): TimeOfDay {
  const h = date.getHours()
  if (h >= 5 && h < 9) return 'morning'
  if (h >= 9 && h < 17) return 'day'
  if (h >= 17 && h < 20) return 'dusk'
  return 'night'
}
