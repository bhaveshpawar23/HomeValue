import { useEffect, useRef, useState } from 'react'
import { prefersReducedMotion } from '@/lib/motion'

/**
 * useCountUp — animate a number from a start value to `target` with easing.
 * Respects prefers-reduced-motion (jumps straight to the target).
 */
export function useCountUp(target, durationMs = 900, enabled = true) {
  const [value, setValue] = useState(enabled ? 0 : target)
  const fromRef = useRef(0)
  const rafRef = useRef()
  const timeoutRef = useRef()

  useEffect(() => {
    if (!enabled || prefersReducedMotion()) {
      setValue(target)
      return
    }
    const from = fromRef.current
    const start = performance.now()
    const easeOutCubic = (t) => 1 - Math.pow(1 - t, 3)

    const tick = (now) => {
      const p = Math.min(1, (now - start) / durationMs)
      const v = from + (target - from) * easeOutCubic(p)
      setValue(v)
      if (p < 1) {
        rafRef.current = requestAnimationFrame(tick)
      } else {
        fromRef.current = target
      }
    }
    timeoutRef.current = setTimeout(() => {
      setValue(target)
      fromRef.current = target
    }, durationMs + 50)
    rafRef.current = requestAnimationFrame(tick)
    return () => {
      if (rafRef.current) cancelAnimationFrame(rafRef.current)
      if (timeoutRef.current) clearTimeout(timeoutRef.current)
      fromRef.current = target
    }
  }, [target, durationMs, enabled])

  return value
}
