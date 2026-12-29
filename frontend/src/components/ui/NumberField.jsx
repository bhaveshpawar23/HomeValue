import { Minus, Plus } from 'lucide-react'
import { cn } from '@/lib/cn'

/** NumberField — numeric input with a unit suffix and optional +/- steppers. */
export function NumberField({
  id, value, onChange, min, max, step = 1, unit, placeholder, invalid, steppers = false,
}) {
  const clamp = (n) => {
    if (Number.isNaN(n)) return min ?? 0
    if (min !== undefined) n = Math.max(min, n)
    if (max !== undefined) n = Math.min(max, n)
    return n
  }

  const stepBtn = 'flex h-11 w-11 shrink-0 items-center justify-center text-fg-muted transition-colors hover:bg-surface-2 hover:text-brand disabled:opacity-40 disabled:hover:bg-transparent'

  return (
    <div
      className={cn(
        'flex items-stretch overflow-hidden rounded-xl border bg-surface shadow-sm transition-colors',
        'focus-within:border-brand focus-within:ring-2 focus-within:ring-brand/25',
        invalid ? 'border-danger' : 'border-line',
      )}
    >
      {steppers && (
        <button
          type="button"
          aria-label="Decrease"
          className={cn(stepBtn, 'border-r border-line')}
          onClick={() => onChange(clamp(value - step))}
          disabled={min !== undefined && value <= min}
        >
          <Minus className="h-4 w-4" />
        </button>
      )}
      <input
        id={id}
        type="number"
        inputMode="decimal"
        value={Number.isFinite(value) ? value : ''}
        min={min}
        max={max}
        step={step}
        placeholder={placeholder}
        onChange={(e) => onChange(e.target.value === '' ? NaN : Number(e.target.value))}
        onBlur={(e) => onChange(clamp(Number(e.target.value)))}
        className={cn(
          'num w-full min-w-0 bg-transparent px-3.5 text-sm text-fg outline-none placeholder:text-fg-subtle',
          steppers && 'text-center',
        )}
        style={{ minHeight: 44 }}
      />
      {unit && <span className="flex items-center pr-3.5 text-sm font-medium text-fg-subtle">{unit}</span>}
      {steppers && (
        <button
          type="button"
          aria-label="Increase"
          className={cn(stepBtn, 'border-l border-line')}
          onClick={() => onChange(clamp(value + step))}
          disabled={max !== undefined && value >= max}
        >
          <Plus className="h-4 w-4" />
        </button>
      )}
    </div>
  )
}
