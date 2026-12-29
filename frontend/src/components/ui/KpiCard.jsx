import { cn } from '@/lib/cn'
import { Tooltip } from '@/components/ui/Tooltip'

const iconTone = {
  brand: 'bg-brand-weak text-brand',
  success: 'bg-success-weak text-success',
  warning: 'bg-warning-weak text-warning',
  danger: 'bg-danger-weak text-danger',
  neutral: 'bg-surface-2 text-fg-muted',
}

/**
 * KpiCard — strong hierarchy: small label, large focal value, small context,
 * icon tile. Subtle hover elevation only.
 */
export function KpiCard({
  label, value, context, icon, tone = 'brand', valueTooltip, valueClassName, className,
}) {
  const valueEl = (
    <p className={cn('num font-display font-bold leading-none tracking-tight text-fg', valueClassName ?? 'text-[1.75rem]')}>
      {value}
    </p>
  )
  return (
    <div className={cn('card card-interactive flex flex-col gap-3 p-5 h-full', className)}>
      <div className="flex items-center justify-between">
        <p className="text-[0.7rem] font-semibold uppercase tracking-[0.1em] text-fg-subtle">{label}</p>
        {icon && (
          <span className={cn('flex h-8 w-8 items-center justify-center rounded-lg', iconTone[tone])}>{icon}</span>
        )}
      </div>
      <div className="min-w-0">
        {valueTooltip ? (
          <Tooltip content={valueTooltip} className="max-w-full">
            <span className="block min-w-0 truncate">{valueEl}</span>
          </Tooltip>
        ) : (
          valueEl
        )}
        {context && <p className="mt-1.5 text-[0.8rem] leading-snug text-fg-subtle">{context}</p>}
      </div>
    </div>
  )
}
