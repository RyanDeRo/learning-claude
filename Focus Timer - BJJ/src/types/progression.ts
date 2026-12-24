/**
 * Progression system types
 *
 * 🎓 THE BELT SYSTEM:
 * BJJ uses colored belts with 4 stripes per belt. Black belts have 10 degrees instead.
 * Each stripe requires multiple sessions to earn.
 * This is a long-term progression system (months to years).
 */

// Belt colors in BJJ progression order
export type BeltColor =
  | 'white'
  | 'blue'
  | 'purple'
  | 'brown'
  | 'black'
  | 'coral'  // Ultimate rank

// Belt rank with stripes (called degrees on a black belt)
export interface BeltRank {
  color: BeltColor
  stripes: number  // 0-4, or 0-10 on a black belt
}

// Single unlock (gear, decoration, etc.)
export interface Unlock {
  id: string
  name: string
  description: string
  type: 'gear' | 'decoration' | 'lesson'
  unlockedAt?: number  // Timestamp when unlocked
}

// User progression state
export interface ProgressionState {
  totalXP: number
  currentBelt: BeltRank
  unlockedItems: Unlock[]
  completedSessions: number
  totalFocusTime: number  // Total minutes focused
  currentStreak: number    // Consecutive days
  longestStreak: number
}
