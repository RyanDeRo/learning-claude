import { useEffect, useState } from 'react'
import { Box, HOME_DOJO, timeOfDay } from '@/constants/dojoConfig'

const dojo = HOME_DOJO
const pct = (part: number, whole: number) => `${(part / whole) * 100}%`

/** Painting pixels to CSS percentages, so the scene scales to any screen */
const place = ([l, t, r, b]: Box) => ({
  left: pct(l, dojo.width),
  top: pct(t, dojo.height),
  width: pct(r - l, dojo.width),
  height: pct(b - t, dojo.height),
})

/**
 * The room behind the fighter, drawn back to front:
 * sky, clouds, room (with a see-through window), moving parts, light, lamps.
 */
export function DojoBackdrop() {
  const [time, setTime] = useState(() => timeOfDay())

  // Re-check the clock every minute so the light changes while the app is open
  useEffect(() => {
    const id = setInterval(() => setTime(timeOfDay()), 60_000)
    return () => clearInterval(id)
  }, [])

  const light = dojo.light[time]
  const sceneWidth = (dojo.height * 4) / 3 // DojoScene is 4:3

  return (
    <div
      className="absolute top-0 h-full max-w-none pointer-events-none isolate"
      style={{ aspectRatio: dojo.width / dojo.height, left: pct(-dojo.cropLeft, sceneWidth) }}
      aria-hidden="true"
    >
      <div className="absolute overflow-hidden" style={{ ...place(dojo.window), background: light.sky }}>
        <div className="dojo-clouds" style={{ backgroundImage: `url(${dojo.clouds})`, opacity: light.clouds }} />
      </div>
      <img src={dojo.room} alt="" className="absolute inset-0 w-full h-full max-w-none" />
      {dojo.parts.map((p) => (
        <img
          key={p.src}
          src={p.src}
          alt=""
          className={`absolute max-w-none dojo-${p.motion}`}
          style={{ ...place(p.box), animationDuration: `${p.seconds}s` }}
        />
      ))}
      <div className="absolute inset-0 mix-blend-multiply" style={{ background: light.tint }} />
      {dojo.lamps.map(([x, y, r]) => (
        <div
          key={x}
          className="absolute mix-blend-screen"
          style={{
            ...place([x - r, y - r, x + r, y + r]),
            opacity: light.lamps,
            background: 'radial-gradient(circle, rgba(255,214,140,0.95), rgba(255,170,80,0.35) 35%, transparent 70%)',
          }}
        />
      ))}
    </div>
  )
}
