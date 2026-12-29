import { Link } from 'react-router-dom'
import { Home } from 'lucide-react'
import { cn } from '@/lib/cn'

/** Brand — the SmartHouse AI wordmark + mark. */
export function Brand({ compact = false, className }) {
  return (
    <Link
      to="/"
      className={cn('group flex items-center gap-2.5 focus-visible:outline-none', className)}
      aria-label="SmartHouse AI — home"
    >
      <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-brand to-brand-strong text-white shadow-sm ring-1 ring-black/5">
        <Home className="h-[18px] w-[18px]" />
      </span>
      {!compact && (
        <span className="leading-tight">
          <span className="block font-display text-[0.95rem] font-bold tracking-tight text-fg">SmartHouse AI</span>
          <span className="block text-xs text-fg-subtle">Property Intelligence</span>
        </span>
      )}
    </Link>
  )
}
