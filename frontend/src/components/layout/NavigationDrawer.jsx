import { useEffect } from 'react'
import { NavLink } from 'react-router-dom'
import { AnimatePresence, motion, useReducedMotion } from 'framer-motion'
import { X } from 'lucide-react'
import { NAV_ROUTES } from '@/components/layout/nav'
import { Brand } from '@/components/layout/Brand'
import { ModelStatusCard } from '@/components/layout/ModelStatusCard'
import { cn } from '@/lib/cn'

/** NavigationDrawer — mobile slide-in nav with soft backdrop fade. */
export function NavigationDrawer({ open, onClose }) {
  const reduce = useReducedMotion()

  // Close on Escape, and lock body scroll while open.
  useEffect(() => {
    if (!open) return
    const onKey = (e) => e.key === 'Escape' && onClose()
    document.addEventListener('keydown', onKey)
    const prev = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    return () => {
      document.removeEventListener('keydown', onKey)
      document.body.style.overflow = prev
    }
  }, [open, onClose])

  return (
    <AnimatePresence>
      {open && (
        <div className="fixed inset-0 z-50 lg:hidden">
          <motion.div
            className="absolute inset-0 bg-navy/50 backdrop-blur-sm"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: reduce ? 0 : 0.2 }}
            onClick={onClose}
            aria-hidden
          />
          <motion.aside
            className="absolute inset-y-0 left-0 flex w-[82%] max-w-[320px] flex-col border-r border-line bg-surface shadow-card-hover"
            initial={{ x: reduce ? 0 : '-100%' }}
            animate={{ x: 0 }}
            exit={{ x: reduce ? 0 : '-100%' }}
            transition={{ type: 'tween', ease: [0.22, 1, 0.36, 1], duration: reduce ? 0 : 0.24 }}
            role="dialog"
            aria-label="Navigation"
          >
            <div className="flex items-center justify-between px-5 py-5">
              <Brand />
              <button
                type="button"
                onClick={onClose}
                aria-label="Close menu"
                className="inline-flex h-10 w-10 items-center justify-center rounded-xl text-fg-muted transition-colors hover:bg-surface-2 hover:text-fg focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/40"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-2">
              {NAV_ROUTES.map((r) => (
                <NavLink key={r.path} to={r.path} end={r.path === '/'} onClick={onClose}>
                  {({ isActive }) => (
                    <span
                      className={cn(
                        'group flex items-center gap-3 rounded-xl px-3 py-3 text-sm font-medium transition-colors',
                        isActive ? 'bg-brand-weak text-brand' : 'text-fg-muted hover:bg-surface-2 hover:text-fg',
                      )}
                    >
                      <r.Icon className={cn('h-5 w-5 shrink-0', isActive ? 'text-brand' : 'text-fg-subtle')} />
                      {r.label}
                    </span>
                  )}
                </NavLink>
              ))}
            </nav>

            <div className="border-t border-line px-4 py-4">
              <ModelStatusCard />
            </div>
          </motion.aside>
        </div>
      )}
    </AnimatePresence>
  )
}
