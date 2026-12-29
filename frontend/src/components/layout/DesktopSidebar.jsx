import { NavLink } from 'react-router-dom'
import { NAV_ROUTES } from '@/components/layout/nav'
import { Brand } from '@/components/layout/Brand'
import { ModelStatusCard } from '@/components/layout/ModelStatusCard'
import { ThemeToggle } from '@/components/layout/ThemeToggle'
import { cn } from '@/lib/cn'

/** DesktopSidebar — fixed left rail. Hidden below lg (mobile uses the drawer). */
export function DesktopSidebar() {
  return (
    <aside className="fixed inset-y-0 left-0 z-30 hidden w-[264px] flex-col border-r border-line bg-surface lg:flex">
      <div className="px-5 py-5">
        <Brand />
      </div>

      <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-2">
        {NAV_ROUTES.map((r) => (
          <NavLink key={r.path} to={r.path} end={r.path === '/'}>
            {({ isActive }) => (
              <span
                className={cn(
                  'group relative flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-colors',
                  isActive ? 'bg-brand-weak text-brand' : 'text-fg-muted hover:bg-surface-2 hover:text-fg',
                )}
              >
                {isActive && <span className="absolute left-0 top-1/2 h-5 w-1 -translate-y-1/2 rounded-r-full bg-brand" aria-hidden />}
                <r.Icon className={cn('h-[18px] w-[18px] shrink-0', isActive ? 'text-brand' : 'text-fg-subtle group-hover:text-fg')} />
                {r.label}
              </span>
            )}
          </NavLink>
        ))}
      </nav>

      <div className="space-y-3 border-t border-line px-4 py-4">
        <ModelStatusCard />
        <div className="flex items-center justify-between">
          <span className="text-xs text-fg-subtle">Appearance</span>
          <ThemeToggle />
        </div>
      </div>
    </aside>
  )
}
