import { useId, useState } from 'react'
import { cn } from '@/lib/cn'

/**
 * Tooltip — shows on hover AND focus (keyboard + touch accessible). The trigger
 * is focusable and linked via aria-describedby, so it is not hover-only.
 */
export function Tooltip({ content, children, className, side = 'top' }) {
  const [open, setOpen] = useState(false)
  const id = useId()
  return (
    <span
      className={cn('relative inline-flex', className)}
      onMouseEnter={() => setOpen(true)}
      onMouseLeave={() => setOpen(false)}
      onFocus={() => setOpen(true)}
      onBlur={() => setOpen(false)}
      tabIndex={0}
      aria-describedby={open ? id : undefined}
    >
      {children}
      <span
        role="tooltip"
        id={id}
        className={cn(
          'pointer-events-none absolute left-1/2 z-50 w-max max-w-[240px] -translate-x-1/2 rounded-lg',
          'border border-line-strong bg-fg px-2.5 py-1.5 text-xs font-medium leading-snug text-bg shadow-soft',
          'transition-all duration-150',
          side === 'top' ? 'bottom-full mb-2' : 'top-full mt-2',
          open ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-1',
        )}
      >
        {content}
      </span>
    </span>
  )
}
