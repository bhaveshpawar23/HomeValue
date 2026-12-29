import { CheckCircle2, MinusCircle, AlertTriangle } from 'lucide-react'
import { cn } from '@/lib/cn'

const toneClasses = {
  neutral: 'bg-surface-2 text-fg-muted border-line',
  brand: 'bg-brand-weak text-brand border-brand/20',
  success: 'bg-success-weak text-success border-success/25',
  warning: 'bg-warning-weak text-warning border-warning/25',
  danger: 'bg-danger-weak text-danger border-danger/25',
}

export function Badge({ children, tone = 'neutral', className, icon }) {
  return (
    <span
      className={cn(
        'inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-semibold',
        toneClasses[tone],
        className,
      )}
    >
      {icon}
      {children}
    </span>
  )
}

// ---- Verdict (investment) ----
export const verdictMeta = {
  good: { label: 'Good Potential', tone: 'success', Icon: CheckCircle2 },
  fair: { label: 'Fairly Priced', tone: 'neutral', Icon: MinusCircle },
  over: { label: 'Overpriced', tone: 'danger', Icon: AlertTriangle },
}

export function VerdictBadge({ tone, title, note, size = 'sm', className }) {
  const meta = verdictMeta[tone]
  const Icon = meta.Icon
  const surface = {
    good: 'bg-success-weak border-success/25',
    fair: 'bg-surface-2 border-line',
    over: 'bg-danger-weak border-danger/25',
  }
  const fg = {
    good: 'text-success',
    fair: 'text-fg-muted',
    over: 'text-danger',
  }
  if (size === 'sm') {
    return <Badge tone={meta.tone} icon={<Icon className="h-3.5 w-3.5" />} className={className}>{title ?? meta.label}</Badge>
  }
  return (
    <div className={cn('flex items-start gap-3 rounded-2xl border p-4', surface[tone], className)}>
      <span className={cn('flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-surface', fg[tone])}>
        <Icon className="h-5 w-5" />
      </span>
      <div className="min-w-0">
        <p className={cn('text-base font-bold', fg[tone])}>{title ?? meta.label}</p>
        {note && <p className="mt-0.5 text-sm leading-snug text-fg-muted">{note}</p>}
      </div>
    </div>
  )
}
