import { api } from '@/lib/api'
import { useApi } from '@/hooks/useApi'
import { Skeleton } from '@/components/ui/feedback'
import { cn } from '@/lib/cn'

/** ModelStatusCard — live model readiness + name + headline metric. */
export function ModelStatusCard({ className }) {
  const { data, loading, error } = useApi(() => api.summary(), [])

  if (loading) {
    return (
      <div className={cn('rounded-xl border border-line bg-surface-2/60 p-3.5', className)}>
        <Skeleton className="h-3 w-20" />
        <Skeleton className="mt-2 h-4 w-32" />
        <Skeleton className="mt-2 h-3 w-16" />
      </div>
    )
  }

  const ready = !!data?.model_ready && !error
  return (
    <div className={cn('rounded-xl border border-line bg-surface-2/60 p-3.5', className)}>
      <div className="flex items-center gap-2">
        <span className={cn('h-2 w-2 shrink-0 rounded-full', ready ? 'bg-success' : 'bg-warning')}>
          {ready && <span className="block h-2 w-2 animate-ping rounded-full bg-success/60" />}
        </span>
        <span className="text-xs font-semibold uppercase tracking-wide text-fg-subtle">
          {ready ? 'Model ready' : 'Model unavailable'}
        </span>
      </div>

      {ready && data && (
        <>
          <div className="mt-2 truncate text-sm font-semibold text-fg" title={data.best_model_full}>
            {data.best_model}
          </div>
          <div className="num mt-1 text-xs text-fg-muted">
            Test R² <span className="font-semibold text-fg">{data.metrics.R2.toFixed(3)}</span>
          </div>
        </>
      )}
    </div>
  )
}
