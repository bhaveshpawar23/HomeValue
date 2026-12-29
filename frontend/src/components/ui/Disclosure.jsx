import { useState } from 'react'
import { ChevronDown } from 'lucide-react'
import { cn } from '@/lib/cn'

/** Disclosure — progressive disclosure for "How does this work?" etc. */
export function Disclosure({ summary, children, defaultOpen = false, className }) {
  const [open, setOpen] = useState(defaultOpen)
  return (
    <div className={cn('rounded-xl border border-line bg-surface-2/60', className)}>
      <button
        onClick={() => setOpen((s) => !s)}
        aria-expanded={open}
        className="flex w-full items-center justify-between gap-2 px-4 py-3 text-left text-sm font-semibold text-fg
                   hover:text-brand transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/30 rounded-xl"
      >
        {summary}
        <ChevronDown className={cn('h-4 w-4 shrink-0 text-fg-subtle transition-transform duration-200', open && 'rotate-180')} />
      </button>
      {open && (
        <div className="px-4 pb-4 pt-0 text-sm leading-relaxed text-fg-muted animate-fade-up">{children}</div>
      )}
    </div>
  )
}
