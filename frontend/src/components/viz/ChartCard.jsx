import { cn } from '@/lib/cn'

/**
 * ChartCard — frames every chart consistently: title, optional subtitle, the
 * plot area at a reserved height (no layout shift on load), and a short honest
 * interpretation line beneath it.
 */
export function ChartCard({
  title, subtitle, interpretation, action, height = 300, children, className,
}) {
  return (
    <section className={cn('card p-5 sm:p-6', className)}>
      <div className="mb-4 flex items-start justify-between gap-3">
        <div className="min-w-0">
          <h3 className="text-base font-semibold text-fg">{title}</h3>
          {subtitle && <p className="mt-0.5 text-sm text-fg-subtle">{subtitle}</p>}
        </div>
        {action && <div className="shrink-0">{action}</div>}
      </div>
      <div style={{ height }} className="w-full">
        {children}
      </div>
      {interpretation && (
        <p className="mt-4 border-t border-line pt-4 text-sm leading-relaxed text-fg-muted">
          {interpretation}
        </p>
      )}
    </section>
  )
}
