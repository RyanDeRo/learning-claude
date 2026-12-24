import { BeltRank } from '@/types/progression'
import { BELT_COLORS, stripeLabel } from '@/constants/beltSystem'

/**
 * Displays current belt rank with stripes.
 *
 * Like a real belt, stripes sit on a bar near the tip: a black bar on colored
 * belts, a red bar on a black belt. (White stripes straight on a white belt
 * would be invisible.)
 */

interface BeltDisplayProps {
  rank: BeltRank
}

const CORAL_PANELS = `repeating-linear-gradient(90deg, ${BELT_COLORS.coral} 0 8px, #f2f2f2 8px 16px)`

export function BeltDisplay({ rank }: BeltDisplayProps) {
  const { color, stripes } = rank
  const isBlack = color === 'black'

  return (
    <div className="flex items-center gap-3 text-left">
      {/* Belt color swatch */}
      <div
        className="w-16 h-8 rounded border-2 border-gray-600 flex justify-end overflow-hidden pr-1.5"
        style={{ background: color === 'coral' ? CORAL_PANELS : BELT_COLORS[color] }}
      >
        {color !== 'coral' && (
          <div
            className={`h-full flex items-center justify-center gap-[2px] ${isBlack ? 'w-11' : 'w-7'}`}
            style={{ background: isBlack ? '#c62828' : '#111' }}
          >
            {Array.from({ length: stripes }).map((_, i) => (
              <div key={i} className={`h-full bg-white ${isBlack ? 'w-[2px]' : 'w-[3px]'}`} />
            ))}
          </div>
        )}
      </div>

      {/* Text label */}
      <div>
        <div className="text-sm font-bold capitalize">{color} Belt</div>
        {stripes > 0 && <div className="text-xs text-gray-400">{stripeLabel(rank)}</div>}
      </div>
    </div>
  )
}
