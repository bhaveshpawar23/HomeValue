import { Activity, ArrowDownRight, ArrowUpRight, Home } from 'lucide-react'
import { motion } from 'framer-motion'
import { api } from '@/lib/api'
import { useApi } from '@/hooks/useApi'
import { formatInt, formatLakhsCompact } from '@/lib/format'
import { Skeleton } from '@/components/ui/feedback'
import { verdictMeta } from '@/components/ui/Badge'
import { cn } from '@/lib/cn'

/**
 * HeroValuationCard — the product-demonstrating visual in the hero. It does
 * NOT hardcode a valuation; it fetches the app's real default-property analysis
 * so every figure shown is genuine model output.
 */
export function HeroValuationCard() {
  const { data, loading, error } = useApi(async () => {
    const opt = await api.options()
    const d = opt.defaults
    const prop = {
      area_type: d.area_type, location: d.location, total_sqft: d.total_sqft,
      bath: d.bath, balcony: d.balcony, bhk: d.bhk, ready: true,
    }
    if (d.listing_price == null) return { inv: null, prop }
    const inv = await api.investment(prop, d.listing_price)
    return { inv, prop }
  }, [])

  return (
    <div className="group relative w-full max-w-md">
      <div className="absolute -inset-3 -z-10 rounded-3xl bg-gradient-to-br from-brand/10 to-transparent blur-2xl" aria-hidden />
      <motion.div
        className="card p-6 shadow-card-hover transition-transform duration-300 ease-smooth group-hover:-translate-y-1"
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.12 }}
      >
        <div className="mb-4 flex items-center justify-between">
          <span className="eyebrow">Estimated market value</span>
          <span className="chip gap-1.5 text-brand">
            <Activity className="h-3 w-3" /> Live model
          </span>
        </div>

        {loading && <HeroSkeleton />}
        {error && !loading && (
          <p className="py-8 text-sm text-fg-subtle">Model preview unavailable right now.</p>
        )}
        {data && !loading && <HeroBody inv={data.inv} prop={data.prop} />}
      </motion.div>
    </div>
  )
}

function HeroBody({ inv, prop }) {
  const value = inv ? inv.predicted : null
  const meta = inv ? verdictMeta[inv.tone] : null

  return (
    <div>
      <div className="flex items-end justify-between gap-3">
        <div>
          <div className="num font-display text-4xl font-bold tracking-tight text-fg">
            {value ? formatLakhsCompact(value.lakhs) : '—'}
          </div>
          <div className="mt-1.5 flex items-center gap-1.5 text-sm text-fg-muted">
            <Home className="h-3.5 w-3.5 text-fg-subtle" />
            {prop.bhk} BHK · {formatInt(prop.total_sqft)} sqft · {prop.location}
          </div>
        </div>
      </div>

      {inv && meta && (
        <>
          <div className="my-4 h-px bg-line" />
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <span className={cn(
                'flex h-9 w-9 items-center justify-center rounded-full',
                inv.gap.pct >= 0 ? 'bg-success-weak text-success' : 'bg-danger-weak text-danger',
              )}>
                {inv.gap.pct >= 0 ? <ArrowUpRight className="h-4 w-4" /> : <ArrowDownRight className="h-4 w-4" />}
              </span>
              <div className="leading-tight">
                <div className="num text-sm font-semibold text-fg">{inv.gap.pct_display}</div>
                <div className="text-xs text-fg-subtle">vs. asking price</div>
              </div>
            </div>
            <span className={cn(
              'inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-semibold',
              inv.tone === 'good' && 'bg-success-weak text-success',
              inv.tone === 'fair' && 'bg-warning-weak text-warning',
              inv.tone === 'over' && 'bg-danger-weak text-danger',
            )}>
              <meta.Icon className="h-3.5 w-3.5" />
              {inv.band}
            </span>
          </div>
        </>
      )}
    </div>
  )
}

function HeroSkeleton() {
  return (
    <div className="space-y-4">
      <Skeleton className="h-10 w-40" />
      <Skeleton className="h-4 w-52" />
      <div className="h-px bg-line" />
      <div className="flex items-center justify-between">
        <Skeleton className="h-9 w-32" />
        <Skeleton className="h-8 w-28" />
      </div>
    </div>
  )
}
