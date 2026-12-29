import { useState } from 'react'
import { cn } from '@/lib/cn'

/** Accessible tabs with an animated underline and calm active state. */
export function Tabs({ items, initial, className }) {
  const [active, setActive] = useState(initial ?? items[0]?.id)
  const current = items.find((t) => t.id === active) ?? items[0]
  return (
    <div className={className}>
      <div role="tablist" className="flex gap-1 overflow-x-auto border-b border-line -mb-px">
        {items.map((t) => {
          const isActive = t.id === active
          return (
            <button
              key={t.id}
              role="tab"
              aria-selected={isActive}
              onClick={() => setActive(t.id)}
              className={cn(
                'relative flex items-center gap-2 whitespace-nowrap px-4 py-3 text-sm font-medium transition-colors',
                'border-b-2 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/30 rounded-t-lg',
                isActive
                  ? 'border-brand text-brand'
                  : 'border-transparent text-fg-subtle hover:text-fg hover:border-line-strong',
              )}
            >
              {t.icon}
              {t.label}
            </button>
          )
        })}
      </div>
      <div role="tabpanel" className="pt-6 animate-fade-up">
        {current?.content}
      </div>
    </div>
  )
}
