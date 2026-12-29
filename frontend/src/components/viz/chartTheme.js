import { useEffect, useState } from 'react'
import { useTheme } from '@/context/ThemeContext'

function readVar(name, fallback) {
  if (typeof window === 'undefined') return fallback
  const v = getComputedStyle(document.documentElement).getPropertyValue(name).trim()
  return v ? `rgb(${v})` : fallback
}

function build() {
  return {
    brand: readVar('--brand', 'rgb(79 70 229)'),
    success: readVar('--success', 'rgb(22 163 74)'),
    warning: readVar('--warning', 'rgb(202 138 4)'),
    danger: readVar('--danger', 'rgb(220 38 38)'),
    grid: readVar('--border', 'rgb(226 231 239)'),
    axis: readVar('--fg-subtle', 'rgb(100 116 139)'),
    fg: readVar('--fg', 'rgb(15 23 42)'),
    fgMuted: readVar('--fg-muted', 'rgb(71 85 105)'),
    surface: readVar('--surface', 'rgb(255 255 255)'),
    palette: ['#6366f1', '#0ea5e9', '#14b8a6', '#f59e0b', '#8b5cf6', '#64748b'],
  }
}

/** Reads concrete color strings from the CSS token vars; recomputes on theme flip. */
export function useChartTheme() {
  const { theme } = useTheme()
  const [t, setT] = useState(build)
  useEffect(() => {
    // Defer a frame so the .dark class toggle has landed before we read vars.
    const id = requestAnimationFrame(() => setT(build()))
    return () => cancelAnimationFrame(id)
  }, [theme])
  return t
}

/** Shared axis props for a calm, minimal look. */
export function axisProps(theme) {
  return {
    stroke: theme.axis,
    tick: { fill: theme.axis, fontSize: 12 },
    tickLine: false,
    axisLine: { stroke: theme.grid },
  }
}
