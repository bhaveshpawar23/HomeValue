import { formatLakhsCompact } from '@/lib/format'

/**
 * ValueRangeBar — plots the estimate within its prediction interval so the
 * uncertainty is visible, not just stated. `coverage` labels the interval.
 */
export function ValueRangeBar({ low, value, high, coverage }) {
  const span = high - low
  const pos = span > 0 ? Math.max(0, Math.min(1, (value - low) / span)) : 0.5
  const coveragePercent = coverage == null ? null : coverage > 1 ? coverage : coverage * 100
  return (
    <div>
      <div className="relative h-2 rounded-full bg-gradient-to-r from-brand/15 via-brand/25 to-brand/15">
        <div
          className="absolute top-1/2 h-4 w-4 -translate-x-1/2 -translate-y-1/2 rounded-full border-2 border-surface bg-brand shadow-sm"
          style={{ insetInlineStart: `${pos * 100}%` }}
          aria-hidden
        />
      </div>
      <div className="mt-2 flex items-center justify-between text-xs">
        <span className="num font-medium text-fg-muted">{formatLakhsCompact(low)}</span>
        <span className="text-fg-subtle">
          {coveragePercent != null ? `${Math.round(coveragePercent)}% estimated range` : 'Estimated range'}
        </span>
        <span className="num font-medium text-fg-muted">{formatLakhsCompact(high)}</span>
      </div>
    </div>
  )
}
