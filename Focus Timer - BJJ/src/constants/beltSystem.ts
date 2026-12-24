import { BeltColor, BeltRank } from '@/types/progression'

/**
 * BJJ belt system (PRD 7.4)
 *
 * 🎓 HOW IT WORKS:
 * - White to brown: 4 stripes each, then the next belt
 * - Black: 10 degrees, then coral, the final rank
 * - Rank is worked out from total XP, so ranks can be added without touching saved data
 *
 * To change how long a belt takes, edit XP_FOR_BELT. A 25-minute session earns
 * 100 XP (125 for the first of the day), so one or two a day is about 175 XP.
 */

/** Total XP at each step of a belt. The first number is the belt itself, the rest are stripes. */
const XP_FOR_BELT: Record<BeltColor, number[]> = {
  white: [0, 250, 600, 1000, 1500],
  blue: [2100, 2750, 3500, 4350, 5250], //             about 2 weeks
  purple: [7000, 9600, 13000, 17200, 22200], //        about 6 weeks
  brown: [28000, 34400, 41400, 49000, 57200], //       about 5 months
  black: [
    66000, 75500, 85300, 95400, 105800, 116500, //     about 1 year
    127500, 138800, 150400, 162300, 174500,
  ],
  coral: [187000], //                                  about 3 years
}

export interface BeltStage {
  rank: BeltRank
  xpRequired: number // Total XP needed to reach this stage
}

/** Every rank in order, built from the table above */
export const BELT_PROGRESSION: BeltStage[] = (Object.keys(XP_FOR_BELT) as BeltColor[]).flatMap((color) =>
  XP_FOR_BELT[color].map((xpRequired, stripes) => ({ rank: { color, stripes }, xpRequired }))
)

/** "2 stripes", or "2 degrees" on a black belt */
export function stripeLabel({ color, stripes }: BeltRank): string {
  const word = color === 'black' ? 'degree' : 'stripe'
  return `${stripes} ${word}${stripes === 1 ? '' : 's'}`
}

// Helper: Find current belt stage based on XP
export function getCurrentBeltStage(xp: number): BeltStage {
  // Find the highest stage where xpRequired <= current xp
  for (let i = BELT_PROGRESSION.length - 1; i >= 0; i--) {
    if (xp >= BELT_PROGRESSION[i].xpRequired) {
      return BELT_PROGRESSION[i]
    }
  }
  return BELT_PROGRESSION[0]
}

// Helper: Get next belt stage
export function getNextBeltStage(currentXP: number): BeltStage | null {
  const currentIndex = BELT_PROGRESSION.findIndex((stage) => stage.xpRequired > currentXP)
  return currentIndex >= 0 ? BELT_PROGRESSION[currentIndex] : null
}

// Helper: Calculate progress to next rank (0-1)
export function getProgressToNextRank(xp: number): number {
  const current = getCurrentBeltStage(xp)
  const next = getNextBeltStage(xp)

  if (!next) return 1 // Max rank reached

  const xpIntoCurrentRank = xp - current.xpRequired
  const xpNeededForNextRank = next.xpRequired - current.xpRequired

  return xpIntoCurrentRank / xpNeededForNextRank
}

// Belt colors for display
export const BELT_COLORS: Record<BeltColor, string> = {
  white: '#FFFFFF',
  blue: '#2563EB',
  purple: '#9333EA',
  brown: '#92400E',
  black: '#000000',
  coral: '#DC2626',
}
