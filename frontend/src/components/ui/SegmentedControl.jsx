import { cn } from '@/lib/cn'

/** SegmentedControl — pill-row selector (BHK, ready state). Wraps on mobile. */
export function SegmentedControl({ options, value, onChange, className, ...aria }) {
  return (
    <div
      role="radiogroup"
      aria-label={aria['aria-label']}
      className={cn('flex flex-wrap gap-1.5 rounded-xl border border-line bg-surface-2 p-1.5', className)}
    >
      {options.map((opt) => {
        const active = opt.value === value
        return (
          <button
            key={String(opt.value)}
            type="button"
            role="radio"
            aria-checked={active}
            onClick={() => onChange(opt.value)}
            className={cn(
              'flex-1 rounded-lg px-3 text-sm font-semibold transition-all duration-150',
              'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/40',
              active
                ? 'bg-surface text-brand shadow-sm'
                : 'text-fg-muted hover:text-fg',
            )}
            style={{ minHeight: 40, minWidth: 44 }}
          >
            {opt.label}
          </button>
        )
      })}
    </div>
  )
}
