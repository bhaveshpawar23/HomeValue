import { useEffect, useState } from 'react'
import { useCountUp } from '@/hooks/useCountUp'
import { prefersReducedMotion } from '@/lib/motion'

const TONE_COLOR = {
  good: 'rgb(var(--success))',
  fair: 'rgb(var(--warning))',
  over: 'rgb(var(--danger))',
}

/**
 * InvestmentScoreRing — the score reveal. The arc sweeps 0→score once on
 * mount and the number counts up in step; both honor reduced-motion.
 */
export function InvestmentScoreRing({
  score, tone, size = 176, stroke = 14,
}) {
  const pct = Math.max(0, Math.min(100, score)) / 100
  const r = (size - stroke) / 2
  const c = 2 * Math.PI * r
  const target = c * (1 - pct)
  const reduce = prefersReducedMotion()

  const [mounted, setMounted] = useState(reduce)
  useEffect(() => {
    const id = requestAnimationFrame(() => setMounted(true))
    return () => cancelAnimationFrame(id)
  }, [])

  const shown = useCountUp(score, 950, true)
  const color = TONE_COLOR[tone]

  return (
    <div className="relative inline-flex items-center justify-center" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90">
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" strokeWidth={stroke} style={{ stroke: 'rgb(var(--surface-2))' }} />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={r}
          fill="none"
          strokeWidth={stroke}
          strokeLinecap="round"
          strokeDasharray={c}
          strokeDashoffset={mounted ? target : c}
          style={{
            stroke: color,
            transition: reduce ? undefined : 'stroke-dashoffset 950ms cubic-bezier(0.22, 1, 0.36, 1)',
          }}
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <div className="flex items-baseline">
          <span className="num font-display text-5xl font-bold tabular-nums text-fg">{Math.round(shown)}</span>
          <span className="num ml-0.5 text-lg font-semibold text-fg-subtle">/100</span>
        </div>
        <span className="mt-1 text-xs font-medium uppercase tracking-wide text-fg-subtle">Investment score</span>
      </div>
    </div>
  )
}
