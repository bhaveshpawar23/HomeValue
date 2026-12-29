/**
 * format.js — Indian-currency & number formatting.
 * A faithful port of utils/formatting.py so client-side rendering
 * (count-up animations, chart tooltips) matches the backend's display strings.
 */

const DASH = '—'

function grouped(n, decimals) {
  return n.toLocaleString('en-US', {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  })
}

/** Render a value given in *lakhs* as '₹XX.XX Lakh' or '₹X.XX Crore'. */
export function formatLakhs(valueInLakhs, decimals = 2) {
  if (valueInLakhs === null || valueInLakhs === undefined || Number.isNaN(valueInLakhs)) return DASH
  const v = Number(valueInLakhs)
  if (Math.abs(v) >= 100) return `₹${grouped(v / 100, decimals)} Crore`
  return `₹${grouped(v, decimals)} Lakh`
}

/** Compact lakh label for tight spaces: '₹82.4L' / '₹1.16Cr'. */
export function formatLakhsCompact(valueInLakhs) {
  if (valueInLakhs === null || valueInLakhs === undefined || Number.isNaN(valueInLakhs)) return DASH
  const v = Number(valueInLakhs)
  if (Math.abs(v) >= 100) return `₹${grouped(v / 100, 2)}Cr`
  return `₹${grouped(v, v >= 10 ? 1 : 2)}L`
}

/** Format a plain rupee amount with Indian digit grouping (##,##,###). */
export function formatInr(rupees) {
  if (rupees === null || rupees === undefined || Number.isNaN(rupees)) return DASH
  const n = Math.round(Number(rupees))
  const sign = n < 0 ? '-' : ''
  const s = String(Math.abs(n))
  if (s.length <= 3) return `${sign}₹${s}`
  const last3 = s.slice(-3)
  let rest = s.slice(0, -3)
  const parts = []
  while (rest.length > 2) {
    parts.unshift(rest.slice(-2))
    rest = rest.slice(0, -2)
  }
  if (rest) parts.unshift(rest)
  return `${sign}₹${parts.join(',')},${last3}`
}

export function lakhsToRupees(valueInLakhs) {
  return Number(valueInLakhs) * 100_000
}

export function formatPct(value, decimals = 1, signed = true) {
  if (value === null || value === undefined || Number.isNaN(value)) return DASH
  const v = Number(value)
  const sign = signed && v > 0 ? '+' : ''
  return `${sign}${v.toFixed(decimals)}%`
}

export function formatInt(value) {
  if (value === null || value === undefined || Number.isNaN(value)) return DASH
  return Math.round(Number(value)).toLocaleString('en-US')
}

export function formatSqft(value) {
  if (value === null || value === undefined || Number.isNaN(value)) return DASH
  return `${Math.round(Number(value)).toLocaleString('en-US')} sq.ft`
}
