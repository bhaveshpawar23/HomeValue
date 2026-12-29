import { forwardRef } from 'react'
import { Loader2 } from 'lucide-react'
import { cn } from '@/lib/cn'

const base =
  'inline-flex items-center justify-center gap-2 rounded-xl font-semibold whitespace-nowrap ' +
  'transition-all duration-150 ease-smooth select-none ' +
  'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/40 ' +
  'active:translate-y-px disabled:pointer-events-none disabled:opacity-50'

const variants = {
  primary:
    'bg-brand text-brand-fg shadow-sm hover:bg-brand-strong hover:shadow-card-hover',
  secondary:
    'border border-line-strong bg-surface text-fg hover:bg-surface-2 hover:border-fg-subtle/40',
  ghost: 'text-fg-muted hover:bg-surface-2 hover:text-fg',
  danger: 'bg-danger text-white shadow-sm hover:brightness-95',
}

const sizes = {
  sm: 'h-9 px-3.5 text-sm',
  md: 'h-11 px-5 text-sm',
  lg: 'h-12 px-6 text-[0.95rem]',
}

/** Shared class string so links can render as buttons too. */
export function buttonClasses(variant = 'primary', size = 'md', className) {
  return cn(base, variants[variant], sizes[size], className)
}

export const Button = forwardRef(function Button(
  { variant = 'primary', size = 'md', loading = false, fullWidth = false, className, children, disabled, ...rest },
  ref,
) {
  return (
    <button
      ref={ref}
      disabled={disabled || loading}
      className={cn(buttonClasses(variant, size), fullWidth && 'w-full', className)}
      {...rest}
    >
      {loading && <Loader2 className="h-4 w-4 animate-spin" aria-hidden />}
      {children}
    </button>
  )
})
