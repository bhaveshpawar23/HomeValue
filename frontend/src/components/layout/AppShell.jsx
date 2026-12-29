import { useState } from 'react'
import { Outlet } from 'react-router-dom'
import { DesktopSidebar } from '@/components/layout/DesktopSidebar'
import { MobileHeader } from '@/components/layout/MobileHeader'
import { NavigationDrawer } from '@/components/layout/NavigationDrawer'
import { PageTransition } from '@/components/layout/PageTransition'

/** AppShell — sidebar + mobile header + drawer around the routed page. */
export function AppShell() {
  const [menuOpen, setMenuOpen] = useState(false)
  return (
    <div className="min-h-screen bg-bg">
      <DesktopSidebar />
      <NavigationDrawer open={menuOpen} onClose={() => setMenuOpen(false)} />
      <div className="lg:pl-[264px]">
        <MobileHeader onOpenMenu={() => setMenuOpen(true)} />
        <main className="app-container py-8 sm:py-10 lg:py-12">
          <PageTransition>
            <Outlet />
          </PageTransition>
        </main>
      </div>
    </div>
  )
}
