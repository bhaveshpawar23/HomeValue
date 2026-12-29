import { useEffect, useMemo, useRef, useState } from 'react'
import { Check, ChevronDown, Search } from 'lucide-react'
import { cn } from '@/lib/cn'

/** Select — accessible combobox. Searchable mode filters and caps a large option list. */
export function Select({
  id, value, onChange, options, placeholder = 'Select…', searchable = false, invalid, cap = 60,
}) {
  const [open, setOpen] = useState(false)
  const [query, setQuery] = useState('')
  const [active, setActive] = useState(0)
  const rootRef = useRef(null)
  const inputRef = useRef(null)
  const listRef = useRef(null)

  const filtered = useMemo(() => {
    if (!query.trim()) return options
    const q = query.trim().toLowerCase()
    // Prefer prefix matches, then contains
    const starts = []
    const contains = []
    for (const o of options) {
      const l = o.toLowerCase()
      if (l.startsWith(q)) starts.push(o)
      else if (l.includes(q)) contains.push(o)
    }
    return [...starts, ...contains]
  }, [options, query])

  const shown = filtered.slice(0, cap)
  const overflow = filtered.length - shown.length

  useEffect(() => {
    if (!open) return
    const onDoc = (e) => {
      if (rootRef.current && !rootRef.current.contains(e.target)) setOpen(false)
    }
    document.addEventListener('mousedown', onDoc)
    return () => document.removeEventListener('mousedown', onDoc)
  }, [open])

  useEffect(() => {
    if (open && searchable) inputRef.current?.focus()
    if (open) setActive(0)
  }, [open, searchable])

  // Keep the active option scrolled into view.
  useEffect(() => {
    if (!open) return
    const el = listRef.current?.children[active]
    el?.scrollIntoView({ block: 'nearest' })
  }, [active, open])

  const select = (v) => {
    onChange(v)
    setOpen(false)
    setQuery('')
  }

  const onKeyDown = (e) => {
    if (e.key === 'ArrowDown') {
      e.preventDefault()
      if (!open) return setOpen(true)
      setActive((a) => Math.min(a + 1, shown.length - 1))
    } else if (e.key === 'ArrowUp') {
      e.preventDefault()
      setActive((a) => Math.max(a - 1, 0))
    } else if (e.key === 'Enter') {
      if (open && shown[active]) {
        e.preventDefault()
        select(shown[active])
      }
    } else if (e.key === 'Escape') {
      setOpen(false)
    }
  }

  return (
    <div ref={rootRef} className="relative">
      <button
        id={id}
        type="button"
        role="combobox"
        aria-expanded={open}
        aria-haspopup="listbox"
        onClick={() => setOpen((o) => !o)}
        onKeyDown={onKeyDown}
        className={cn(
          'flex w-full items-center justify-between gap-2 rounded-xl border bg-surface px-3.5 text-left text-sm shadow-sm transition-colors',
          'focus-visible:outline-none focus-visible:border-brand focus-visible:ring-2 focus-visible:ring-brand/25',
          invalid ? 'border-danger' : 'border-line hover:border-line-strong',
        )}
        style={{ minHeight: 44 }}
      >
        <span className={cn('truncate', value ? 'text-fg' : 'text-fg-subtle')}>{value || placeholder}</span>
        <ChevronDown className={cn('h-4 w-4 shrink-0 text-fg-subtle transition-transform', open && 'rotate-180')} />
      </button>

      {open && (
        <div className="absolute z-30 mt-2 w-full overflow-hidden rounded-xl border border-line bg-surface shadow-card-hover animate-fade-up">
          {searchable && (
            <div className="flex items-center gap-2 border-b border-line px-3">
              <Search className="h-4 w-4 shrink-0 text-fg-subtle" />
              <input
                ref={inputRef}
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                onKeyDown={onKeyDown}
                placeholder="Search…"
                className="w-full bg-transparent py-2.5 text-sm text-fg outline-none placeholder:text-fg-subtle"
              />
            </div>
          )}
          <ul ref={listRef} role="listbox" className="max-h-64 overflow-y-auto py-1">
            {shown.length === 0 && (
              <li className="px-3.5 py-3 text-sm text-fg-subtle">No matches found.</li>
            )}
            {shown.map((opt, i) => {
              const selected = opt === value
              return (
                <li
                  key={opt}
                  role="option"
                  aria-selected={selected}
                  onMouseEnter={() => setActive(i)}
                  onMouseDown={(e) => { e.preventDefault(); select(opt) }}
                  className={cn(
                    'flex cursor-pointer items-center justify-between gap-2 px-3.5 py-2 text-sm',
                    i === active ? 'bg-brand-weak text-brand' : 'text-fg',
                  )}
                >
                  <span className="truncate">{opt}</span>
                  {selected && <Check className="h-4 w-4 shrink-0 text-brand" />}
                </li>
              )
            })}
            {overflow > 0 && (
              <li className="px-3.5 py-2 text-xs text-fg-subtle">
                +{overflow.toLocaleString()} more — keep typing to narrow
              </li>
            )}
          </ul>
        </div>
      )}
    </div>
  )
}
