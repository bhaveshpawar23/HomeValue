import { cn } from '@/lib/cn'

export function Card({ interactive, as: Tag = 'div', className, children, ...rest }) {
  return (
    <Tag className={cn('card', interactive && 'card-interactive', className)} {...rest}>
      {children}
    </Tag>
  )
}

/** Consistent card title row: optional icon tile + title/subtitle + action. */
export function CardHeader({ title, subtitle, icon, action, className }) {
  return (
    <div className={cn('flex items-start justify-between gap-3', className)}>
      <div className="flex items-start gap-3 min-w-0">
        {icon && (
          <span className="mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-brand-weak text-brand">
            {icon}
          </span>
        )}
        <div className="min-w-0">
          <h3 className="text-base font-semibold leading-tight text-fg">{title}</h3>
          {subtitle && <p className="mt-0.5 text-sm text-fg-subtle">{subtitle}</p>}
        </div>
      </div>
      {action && <div className="shrink-0">{action}</div>}
    </div>
  )
}
