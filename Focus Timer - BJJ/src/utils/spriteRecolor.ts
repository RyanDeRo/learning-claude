import { BeltColor } from '@/types/progression'
import { SkinTone } from '@/types/avatar'
import { FRAME_W } from '@/constants/spriteConfig'

/**
 * Paints a fighter sheet in the user's skin tone and belt color.
 *
 * WHY in the app: 6 skin tones × 5 belts would mean shipping 30 copies of every
 * animation. Shipping one and repainting it takes a moment on load instead.
 * The belt math comes from tools/sprite-pipeline/recolor_belt.py.
 */
type RGB = [number, number, number]

const BELTS: Record<BeltColor, RGB> = {
  white: [0xf2, 0xf2, 0xf2],
  blue: [0x1f, 0x4f, 0xd1],
  purple: [0x6a, 0x2d, 0xa8],
  brown: [0x6b, 0x3e, 0x1e],
  black: [0x1a, 0x1a, 0x1a],
  coral: [0xc8, 0x2c, 0x2c],
}

// [hue shift in degrees, saturation ×, brightness ×] relative to the drawn tone (3).
// Tuned so each tone lands on its swatch in AvatarConfigFields.tsx.
const TONES: Record<SkinTone, RGB> = {
  1: [-2, 0.42, 1.02],
  2: [0, 0.6, 0.97],
  3: [0, 1, 1],
  4: [-3, 0.96, 0.82],
  5: [-6, 0.92, 0.63],
  6: [-7, 0.88, 0.47],
}

// A coral belt is red and white panels. Panel width in sprite pixels.
const CORAL_PANEL = 6

const clamp = (n: number, lo = 0, hi = 255) => Math.min(hi, Math.max(lo, n))

function paint([r, g, b]: RGB, tone: SkinTone, belt: BeltColor): RGB {
  // How much magenta is in this pixel? (belt edges are magenta blended with outline or gi)
  const score = Math.min(r, b) - g
  if (score >= 12 && Math.abs(r - b) <= 60) {
    const t = clamp(score / 255, 0, 1)
    const color = BELTS[belt]
    if (t >= 0.7) {
      const shade = clamp(Math.max(r, b) / 255, 0.5, 1.15)
      return color.map((c) => clamp(c * shade)) as RGB
    }
    const neutral = clamp(g / (1 - t))
    return color.map((c) => (1 - t) * neutral + t * c) as RGB
  }

  // Skin: warm hue, clearly saturated, not near-black
  const max = Math.max(r, g, b)
  const d = max - Math.min(r, g, b)
  const sat = max ? d / max : 0
  if (tone === 3 || max !== r || d === 0 || sat < 0.235 || max < 40) return [r, g, b]
  const hue = (60 * (g - b)) / d
  if (hue < 0 || hue > 56) return [r, g, b]

  const [dh, sm, vm] = TONES[tone]
  const h = (((hue + dh) % 360) + 360) % 360
  const v = clamp(max * vm)
  const s = clamp(sat * sm, 0, 1)
  const f = (n: number) => {
    const k = (n + h / 60) % 6
    return v - v * s * Math.max(0, Math.min(k, 4 - k, 1))
  }
  return [f(5), f(3), f(1)]
}

const cache = new Map<string, Promise<HTMLCanvasElement>>()

export function loadSheet(src: string, tone: SkinTone, belt: BeltColor): Promise<HTMLCanvasElement> {
  const key = `${src}|${tone}|${belt}`
  const cached = cache.get(key)
  if (cached) return cached

  const promise = (async () => {
    const img = new Image()
    img.src = src
    await img.decode()
    const canvas = document.createElement('canvas')
    canvas.width = img.naturalWidth
    canvas.height = img.naturalHeight
    const ctx = canvas.getContext('2d', { willReadFrequently: true })!
    ctx.drawImage(img, 0, 0)
    const image = ctx.getImageData(0, 0, canvas.width, canvas.height)
    const px = image.data
    const seen = new Map<number, RGB>() // sheets only have a few dozen colors
    for (let i = 0; i < px.length; i += 4) {
      if (!px[i + 3]) continue
      let color = belt
      if (belt === 'coral') {
        const n = i / 4
        const x = (n % canvas.width) % FRAME_W
        const y = Math.floor(n / canvas.width)
        if (Math.floor((x + y) / CORAL_PANEL) % 2) color = 'white'
      }
      const id = (px[i] << 16) | (px[i + 1] << 8) | px[i + 2] | (color === belt ? 0 : 1 << 24)
      let out = seen.get(id)
      if (!out) seen.set(id, (out = paint([px[i], px[i + 1], px[i + 2]], tone, color)))
      px[i] = out[0]
      px[i + 1] = out[1]
      px[i + 2] = out[2]
    }
    ctx.putImageData(image, 0, 0)
    return canvas
  })()
  promise.catch(() => cache.delete(key)) // a failed download can be retried
  cache.set(key, promise)
  return promise
}
