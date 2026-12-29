import { cn } from '@/lib/cn'

/** Field — consistent label + optional unit hint + helper/error text. */
export function Field({ id, label, hint, helper, error, required, children, className }) {
  return (
    <div className={cn('min-w-0', className)}>
      <label htmlFor={id} className="mb-1.5 flex items-baseline justify-between gap-2">
        <span className="text-sm font-medium text-fg">
          {label}
          {required && <span className="text-brand"> *</span>}
        </span>
        {hint && <span className="text-xs text-fg-subtle">{hint}</span>}
      </label>
      {children}
      {error ? (
        <p className="mt-1.5 text-xs font-medium text-danger">{error}</p>
      ) : (
        helper && <p className="mt-1.5 text-xs leading-snug text-fg-subtle">{helper}</p>
      )}
    </div>
  )
}
