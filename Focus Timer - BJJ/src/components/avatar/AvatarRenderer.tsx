import { useEffect, useRef, useState } from 'react'
import { ANIMATIONS, AvatarState, FRAME_H, FRAME_W } from '@/constants/spriteConfig'
import { useAvatarStore } from '@/store/avatarStore'
import { useProgressionStore } from '@/store/progressionStore'
import { BeltColor } from '@/types/progression'
import { loadSheet } from '@/utils/spriteRecolor'

interface AvatarRendererProps {
  state: AvatarState
  /** Width in px, or 'fill' to stretch to the parent's size (used inside DojoScene) */
  size?: number | 'fill'
  /** Belt to wear. Defaults to the user's current rank */
  belt?: BeltColor
  /** Promotion only: the belt worn before the swap */
  oldBelt?: BeltColor
  /** Promotion only: fires at the moment the new belt appears */
  onBeltSwap?: () => void
  /** Fires once when a play-once animation finishes */
  onDone?: () => void
}

const sheetPath = (fighter: string, state: AvatarState) => `/fighters/${fighter}/${state}.png`

export function AvatarRenderer({ state, size = 120, belt, oldBelt, onBeltSwap, onDone }: AvatarRendererProps) {
  const { presetId, skinTone } = useAvatarStore((s) => s.avatarConfig)
  const rankBelt = useProgressionStore((s) => s.currentBelt.color)
  const newBelt = belt ?? rankBelt
  const startBelt = oldBelt ?? newBelt

  const canvasRef = useRef<HTMLCanvasElement>(null)
  const onDoneRef = useRef(onDone)
  onDoneRef.current = onDone
  const onBeltSwapRef = useRef(onBeltSwap)
  onBeltSwapRef.current = onBeltSwap

  // A play-once animation hands over to another one (celebration → idle)
  const [handedOver, setHandedOver] = useState<{ from: AvatarState; to: AvatarState } | null>(null)
  const playing = handedOver?.from === state ? handedOver.to : state

  useEffect(() => setHandedOver(null), [state])

  useEffect(() => {
    const anim = ANIMATIONS[playing]
    const src = sheetPath(presetId, playing)
    let raf = 0
    let cancelled = false

    // Get the follow-up sheet ready so there's no gap at the hand-over
    if (anim.then) loadSheet(sheetPath(presetId, anim.then), skinTone, newBelt).catch(() => {})

    Promise.all([loadSheet(src, skinTone, startBelt), loadSheet(src, skinTone, newBelt)])
      .then(([before, after]) => {
        const ctx = canvasRef.current?.getContext('2d')
        if (cancelled || !ctx) return

        const draw = (frame: number, step: number) => {
          const sheet = step < (anim.newBeltFromStep ?? 0) ? before : after
          ctx.clearRect(0, 0, FRAME_W, FRAME_H)
          ctx.drawImage(sheet, frame * FRAME_W, 0, FRAME_W, FRAME_H, 0, 0, FRAME_W, FRAME_H)
        }

        const finish = () => {
          onDoneRef.current?.()
          if (anim.then) setHandedOver({ from: playing, to: anim.then })
        }

        if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
          draw(anim.still, anim.steps.length)
          if (!anim.loop) onDoneRef.current?.()
          return
        }

        // requestAnimationFrame stops by itself while the app is hidden or the
        // phone is locked, so nothing runs in the background.
        let step = 0
        let last = performance.now()
        let shown = 0
        draw(anim.steps[0][0], 0)
        const tick = (now: number) => {
          shown += Math.min(now - last, 100) // don't skip ahead after a pause
          last = now
          if (shown >= anim.steps[step][1]) {
            shown = 0
            step += 1
            if (step === anim.steps.length) {
              if (!anim.loop) return finish()
              step = 0
            }
            draw(anim.steps[step][0], step)
            if (step === anim.newBeltFromStep) onBeltSwapRef.current?.()
          }
          raf = requestAnimationFrame(tick)
        }
        raf = requestAnimationFrame(tick)
      })
      .catch((err) => {
        console.error(`Could not load fighter sheet ${src}`, err)
        if (!cancelled && !anim.loop) onDoneRef.current?.() // never block the screen on art
      })

    return () => {
      cancelled = true
      cancelAnimationFrame(raf)
    }
  }, [playing, presetId, skinTone, newBelt, startBelt])

  return (
    <canvas
      ref={canvasRef}
      width={FRAME_W}
      height={FRAME_H}
      role="img"
      aria-label={`Your fighter, ${playing}`}
      className="block"
      style={{
        imageRendering: 'pixelated',
        ...(size === 'fill'
          ? { width: '100%', height: '100%' }
          : { width: size, height: (size * FRAME_H) / FRAME_W }),
      }}
    />
  )
}
