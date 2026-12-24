import { useCallback, useEffect, useState } from 'react'
import { Session } from '@/types/session'
import { DojoScene } from '@/components/gym/DojoScene'
import { LessonCard } from '@/components/journal/LessonCard'
import { useProgressionStore } from '@/store/progressionStore'
import type { BJJLesson } from '@/constants/bjjLessons'

/**
 * The return moment. Plays in order, inside the dojo:
 *   1. celebrate  the fighter finishes a move and raises a fist, XP counts up
 *   2. promote    only when the belt COLOR changed: the new belt is tied on
 *   3. lesson     the technique scroll and the Continue button
 * Tapping the scene skips to the next step.
 */
type Phase = 'celebrate' | 'promote' | 'lesson'

interface RevealScreenProps {
  session: Session
  onContinue: () => void
}

export function RevealScreen({ session, onContinue }: RevealScreenProps) {
  const minutes = Math.floor((session.timeCompleted || 0) / 60)
  const { rankBefore, rankAfter } = session
  const promoted = !!rankBefore && !!rankAfter && rankBefore.color !== rankAfter.color
  const newStripe = !promoted && !!rankBefore && !!rankAfter && rankAfter.stripes > rankBefore.stripes

  const [phase, setPhase] = useState<Phase>('celebrate')
  const next = useCallback(
    () => setPhase((p) => (p === 'celebrate' && promoted ? 'promote' : 'lesson')),
    [promoted]
  )

  const getNextLesson = useProgressionStore((state) => state.getNextLesson)
  const [newLesson, setNewLesson] = useState<BJJLesson | null>(null)

  // Award lesson when screen appears
  useEffect(() => {
    const lesson = getNextLesson()
    setNewLesson(lesson)
  }, [getNextLesson])

  const xp = useCountUp(session.xpEarned ?? 0, phase !== 'celebrate')

  return (
    <div className="fixed inset-0 bg-black bg-opacity-90 flex p-4 z-50 animate-fadeIn overflow-y-auto">
      <div className="bg-pixel-panel p-8 rounded-lg max-w-md w-full text-center animate-slideUp m-auto overflow-hidden">
        <div className="-mx-8 -mt-8 mb-6" onClick={() => phase !== 'lesson' && next()}>
          <DojoScene
            state={phase === 'celebrate' ? 'celebration' : phase === 'promote' ? 'promotion' : 'idle'}
            // Keep the old belt on until the ceremony
            belt={phase === 'celebrate' ? rankBefore?.color : rankAfter?.color}
            oldBelt={phase === 'promote' ? rankBefore?.color : undefined}
            onDone={next}
          />
        </div>

        <h2 className="font-pixel text-xl mb-4 text-pixel-accent">
          {promoted && phase !== 'celebrate' ? `${rankAfter.color.toUpperCase()} BELT!` : 'SESSION COMPLETE!'}
        </h2>

        <div className="space-y-4 mb-6 text-gray-300">
          <p>You focused for <span className="text-white font-bold">{minutes} {minutes === 1 ? 'minute' : 'minutes'}</span></p>
          <p className="text-2xl font-bold text-green-400">+{xp} XP</p>
          {newStripe && phase !== 'celebrate' && (
            <p className="font-bold text-amber-300 animate-slideUp">
              New {rankAfter.color === 'black' ? 'degree' : 'stripe'} on your {rankAfter.color} belt!
            </p>
          )}
        </div>

        {phase === 'lesson' ? (
          <div className="animate-slideUp">
            {newLesson ? (
              <div className="mb-6">
                <img src="/scroll/scroll-open.png" alt="" className="w-40 h-auto mx-auto mb-2" />
                <h3 className="text-lg font-bold text-white mb-4">New Technique Unlocked</h3>
                <LessonCard lesson={newLesson} />
              </div>
            ) : (
              <div className="mb-6 p-6 bg-gray-800 border-2 border-gray-700 rounded-lg">
                <p className="text-gray-400">
                  🎉 You've completed all available lessons! More coming soon.
                </p>
              </div>
            )}

            <button
              onClick={onContinue}
              className="px-8 py-3 bg-pixel-accent text-white font-pixel text-sm rounded hover:bg-opacity-80 transition-all"
            >
              CONTINUE
            </button>
          </div>
        ) : (
          <button onClick={next} className="text-sm text-gray-400 underline">
            Skip
          </button>
        )}
      </div>
    </div>
  )
}

/** Counts from 0 to `target` in about a second. `skip` jumps to the end. */
function useCountUp(target: number, skip: boolean) {
  const [value, setValue] = useState(0)
  useEffect(() => {
    if (skip) return setValue(target)
    let raf = 0
    const start = performance.now() + 900 // wait for the fighter to get up
    const tick = (now: number) => {
      const t = Math.min(1, Math.max(0, (now - start) / 1000))
      setValue(Math.round(target * t))
      if (t < 1) raf = requestAnimationFrame(tick)
    }
    raf = requestAnimationFrame(tick)
    return () => cancelAnimationFrame(raf)
  }, [target, skip])
  return value
}
