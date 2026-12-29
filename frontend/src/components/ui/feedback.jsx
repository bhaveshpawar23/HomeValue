import { useState } from 'react'
import { AlertCircle, ChevronDown, Inbox, Loader2 } from 'lucide-react'
import { cn } from '@/lib/cn'
import { Button } from '@/components/ui/Button'

// ---- Skeletons ----
export function Skeleton({ className }) {
  return <div className={cn('skeleton', className)} aria-hidden />
}

export function SkeletonText({ lines = 3, className }) {
  return (
    <div className={cn('space-y-2', className)} aria-hidden>
      {Array.from({ length: lines }).map((_, i) => (
        <Skeleton key={i} className={cn('h-3.5', i === lines - 1 ? 'w-2/3' : 'w-full')} />
      ))}
    </div>
  )
}

export function SkeletonCard({ className }) {
  return (
    <div className={cn('card p-5', className)}>
      <Skeleton className="h-4 w-24" />
      <Skeleton className="mt-4 h-8 w-32" />
      <Skeleton className="mt-3 h-3 w-40" />
    </div>
  )
}

// ---- Loading ----
export function LoadingState({ message = 'Loading…', className }) {
  return (
    <div className={cn('flex flex-col items-center justify-center gap-3 py-12 text-fg-subtle', className)}>
      <Loader2 className="h-6 w-6 animate-spin text-brand" />
      <p className="text-sm font-medium">{message}</p>
    </div>
  )
}

// ---- Error ----
export function ErrorState({ title = 'Something went wrong', message, detail, onRetry, className }) {
  const [showDetail, setShowDetail] = useState(false)
  return (
    <div className={cn('card flex flex-col items-center gap-3 px-6 py-10 text-center', className)}>
      <span className="flex h-11 w-11 items-center justify-center rounded-full bg-danger-weak text-danger">
        <AlertCircle className="h-5 w-5" />
      </span>
      <div>
        <p className="text-base font-semibold text-fg">{title}</p>
        <p className="mx-auto mt-1 max-w-md text-sm text-fg-muted">{message}</p>
      </div>
      {onRetry && (
        <Button variant="secondary" size="sm" onClick={onRetry} className="mt-1">Try again</Button>
      )}
      {detail && (
        <div className="mt-2 w-full max-w-md">
          <button
            onClick={() => setShowDetail((s) => !s)}
            className="mx-auto flex items-center gap-1 text-xs font-medium text-fg-subtle hover:text-fg-muted"
          >
            <ChevronDown className={cn('h-3.5 w-3.5 transition-transform', showDetail && 'rotate-180')} />
            Technical details
          </button>
          {showDetail && (
            <pre className="mt-2 overflow-x-auto rounded-lg bg-surface-2 p-3 text-left text-[0.7rem] leading-relaxed text-fg-muted">
              {detail}
            </pre>
          )}
        </div>
      )}
    </div>
  )
}

// ---- Empty ----
export function EmptyState({ icon, title, description, action, className }) {
  return (
    <div className={cn('flex flex-col items-center justify-center gap-4 px-6 py-14 text-center', className)}>
      <span className="flex h-14 w-14 items-center justify-center rounded-2xl bg-brand-weak text-brand">
        {icon ?? <Inbox className="h-6 w-6" />}
      </span>
      <div>
        <p className="text-base font-semibold text-fg">{title}</p>
        {description && <p className="mx-auto mt-1.5 max-w-sm text-sm leading-relaxed text-fg-muted">{description}</p>}
      </div>
      {action}
    </div>
  )
}
