import { createContext, useCallback, useContext, useEffect, useState } from 'react'

const Ctx = createContext(null)
const KEY = 'smarthouse-theme'

export function ThemeProvider({ children }) {
  const [theme, setThemeState] = useState(() =>
    typeof document !== 'undefined' && document.documentElement.classList.contains('dark')
      ? 'dark'
      : 'light',
  )

  const apply = useCallback((t) => {
    document.documentElement.classList.toggle('dark', t === 'dark')
    document.querySelector('meta[name="theme-color"]')?.setAttribute(
      'content', t === 'dark' ? '#080b17' : '#0e1530',
    )
    try {
      localStorage.setItem(KEY, t)
    } catch {
      /* ignore */
    }
  }, [])

  useEffect(() => {
    apply(theme)
  }, [theme, apply])

  const setTheme = useCallback((t) => setThemeState(t), [])
  const toggle = useCallback(() => setThemeState((t) => (t === 'dark' ? 'light' : 'dark')), [])

  return <Ctx.Provider value={{ theme, toggle, setTheme }}>{children}</Ctx.Provider>
}

export function useTheme() {
  const ctx = useContext(Ctx)
  if (!ctx) throw new Error('useTheme must be used within ThemeProvider')
  return ctx
}
