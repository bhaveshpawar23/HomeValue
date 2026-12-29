import { ArrowDown, ArrowUp, Minus } from 'lucide-react'
import { formatInt } from '@/lib/format'
import { cn } from '@/lib/cn'

function valueText(d) {
  if (d.value === null || d.value === undefined) return null
  if (d.feature === 'total_sqft') return `${formatInt(Number(d.value))} sqft`
  if (d.feature === 'bhk') return `${d.value} BHK`
  if (d.feature === 'bath') return `${d.value} bath`
  if (d.feature === 'balcony') return `${d.value} balcony`
  return String(d.value)
}

const DIR = {
  above: { Icon: ArrowUp, label: 'Above typical' },
  below: { Icon: ArrowDown, label: 'Below typical' },
  at: { Icon: Minus, label: 'About typical' },
}

/**
 * DriverBars — explainability. Bar length = the factor's global influence
 * on the model (permutation importance, normalised). The tag shows where THIS
 * property sits versus typical listings.
 */
export function DriverBars({ drivers }) {
  return (
    <div className="space-y-4">
      {drivers.map((d) => {
        const v = valueText(d)
        const dir = d.direction && d.direction in DIR ? DIR[d.direction] : null
        return (
          <div key={d.feature}>
            <div className="mb-1.5 flex items-baseline justify-between gap-3">
              <span className="text-sm font-medium text-fg">{d.label}</span>
              {v && <span className="num text-sm font-semibold text-fg-muted">{v}</span>}
            </div>
            <div className="flex items-center gap-3">
              <div className="h-2 flex-1 overflow-hidden rounded-full bg-surface-2">
                <div
                  className="h-full rounded-full bg-brand transition-[width] duration-700 ease-smooth"
                  style={{ width: `${Math.max(4, Math.round(d.share * 100))}%` }}
                />
              </div>
              {dir && (
                <span className={cn(
                  'inline-flex shrink-0 items-center gap-1 rounded-md bg-surface-2 px-2 py-0.5 text-xs font-medium text-fg-subtle',
                )}>
                  <dir.Icon className="h-3 w-3" />
                  {dir.label}
                </span>
              )}
            </div>
          </div>
        )
      })}
    </div>
  )
}
