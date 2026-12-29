import { useCallback, useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { ArrowDownRight, ArrowUpRight, LineChart, Sparkles, Info } from 'lucide-react'
import { api } from '@/lib/api'
import { useProperty } from '@/context/PropertyContext'
import { validateProperty, validateListing, hasErrors } from '@/lib/validate'
import { useApi } from '@/hooks/useApi'
import { formatLakhsCompact, formatPct } from '@/lib/format'
import { stagger, fadeUp } from '@/lib/motion'
import { SectionHeader } from '@/components/ui/SectionHeader'
import { Button } from '@/components/ui/Button'
import { Field } from '@/components/ui/Field'
import { NumberField } from '@/components/ui/NumberField'
import { LoadingState, ErrorState } from '@/components/ui/feedback'
import { PropertyForm } from '@/components/product/PropertyForm'
import { InvestmentScoreRing } from '@/components/viz/InvestmentScoreRing'
import { VerdictBadge } from '@/components/ui/Badge'
import { DriverBars } from '@/components/viz/DriverList'
import { ValueRangeBar } from '@/components/viz/ValueRangeBar'
import { cn } from '@/lib/cn'

export function InvestmentAnalyzer() {
  const { property: ctxProp, listingPrice: ctxListing, setProperty: ctxSetProperty, setLastPrediction } = useProperty()

  const { data: options, loading: optLoading, error: optErr } = useApi(() => api.options(), [])

  const [property, setProperty] = useState(
    ctxProp ?? {
      area_type: '',
      location: '',
      total_sqft: 1200,
      bath: 2,
      balcony: 1,
      bhk: 2,
      ready: true,
    },
  )
  const [listingPrice, setListingPrice] = useState(ctxListing ?? 80)
  const [errors, setErrors] = useState({})
  const [result, setResult] = useState(null)
  const [submitting, setSubmitting] = useState(false)
  const [submitErr, setSubmitErr] = useState(null)

  // Seed from context
  useEffect(() => {
    if (ctxProp) setProperty(ctxProp)
    if (ctxListing) setListingPrice(ctxListing)
  }, [ctxProp, ctxListing])

  // Seed from API defaults
  useEffect(() => {
    if (!options || ctxProp) return
    const d = options.defaults
    setProperty((prev) =>
      prev.location ? prev : { ...prev, location: d.location, area_type: d.area_type, total_sqft: d.total_sqft, bath: d.bath, balcony: d.balcony, bhk: d.bhk },
    )
    if (d.listing_price != null) setListingPrice((prev) => prev ?? d.listing_price)
  }, [options, ctxProp])

  const onChange = useCallback((patch) => {
    setProperty((prev) => ({ ...prev, ...patch }))
    setErrors({})
    setResult(null)
  }, [])

  const onSubmit = useCallback(async () => {
    if (!options) return
    const errs = validateProperty(property, options)
    const listingErr = validateListing(listingPrice)
    if (listingErr) errs.listing_price = listingErr
    setErrors(errs)
    if (hasErrors(errs)) return
    setSubmitting(true)
    setSubmitErr(null)
    try {
      const res = await api.investment(property, listingPrice)
      setResult(res)
      ctxSetProperty(property)
    } catch (e) {
      const msg = e instanceof Error ? e.message : 'Something went wrong.'
      setSubmitErr(msg)
    } finally {
      setSubmitting(false)
    }
  }, [property, listingPrice, options, ctxSetProperty])

  if (optLoading) {
    return <LoadingState message="Loading analyzer…" />
  }

  if (optErr || !options) {
    return <ErrorState message="Could not load form options." detail={optErr?.message} />
  }

  return (
    <div className="space-y-8">
      <SectionHeader
        eyebrow="Investment Analyzer"
        title="Is this property worth the asking price?"
        description="Compare the listing price against the model's estimated market value and get an investment score."
      />

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-[minmax(0,1fr)_minmax(0,460px)]">
        {/* Form */}
        <motion.div variants={stagger} initial="hidden" animate="show">
          <motion.div variants={fadeUp} className="card p-6 sm:p-7">
            <PropertyForm
              value={property}
              onChange={onChange}
              options={options}
              errors={errors}
              marketExtra={
                <Field id="f-listing" label="Asking price" required error={errors.listing_price}
                  hint="in Lakhs" helper="The listing price to compare against">
                  <NumberField id="f-listing" value={listingPrice} min={0.1} step={1} unit="Lakhs"
                    invalid={!!errors.listing_price} placeholder="e.g. 80"
                    onChange={(v) => { setListingPrice(v); setResult(null); setErrors({}); }} />
                </Field>
              }
            />
            <div className="mt-8 flex flex-wrap items-center gap-3 border-t border-line pt-6">
              <Button variant="primary" size="lg" loading={submitting} onClick={onSubmit}>
                <LineChart className="h-4 w-4" /> Analyze investment
              </Button>
            </div>
            {submitErr && (
              <p className="mt-4 text-sm text-danger">{submitErr}</p>
            )}
          </motion.div>
        </motion.div>

        {/* Result */}
        <motion.div variants={fadeUp} initial="hidden" animate="show">
          {result ? (
            <InvestmentResult result={result} />
          ) : (
            <div className="card flex flex-col items-center justify-center p-8 text-center">
              <span className="flex h-14 w-14 items-center justify-center rounded-2xl bg-brand-weak text-brand">
                <LineChart className="h-6 w-6" />
              </span>
              <p className="mt-4 text-sm font-semibold text-fg">Investment analysis will appear here</p>
              <p className="mt-1 max-w-xs text-sm text-fg-muted">
                Enter the property details and asking price, then press "Analyze investment."
              </p>
            </div>
          )}
        </motion.div>
      </div>
    </div>
  )
}

function InvestmentResult({ result }) {
  const gapPositive = result.gap.lakhs >= 0
  return (
    <div className="space-y-6">
      {/* Score ring */}
      <div className="card flex flex-col items-center p-6 sm:p-8">
        <InvestmentScoreRing score={result.score} tone={result.tone} />
        <div className="mt-4">
          <VerdictBadge tone={result.tone} size="lg" note={result.band_note} />
        </div>
      </div>

      {/* Price comparison */}
      <div className="card p-5 sm:p-6">
        <h3 className="mb-4 text-sm font-semibold text-fg">Price Comparison</h3>
        <div className="grid grid-cols-2 gap-4">
          <div className="rounded-xl border border-line bg-surface-2/60 p-4">
            <p className="text-xs font-semibold uppercase tracking-wider text-fg-subtle">Listing Price</p>
            <p className="mt-1 num text-lg font-bold text-fg">{formatLakhsCompact(result.listing.lakhs)}</p>
          </div>
          <div className="rounded-xl border border-line bg-surface-2/60 p-4">
            <p className="text-xs font-semibold uppercase tracking-wider text-fg-subtle">Predicted Value</p>
            <p className="mt-1 num text-lg font-bold text-brand">{formatLakhsCompact(result.predicted.lakhs)}</p>
          </div>
        </div>

        <div className="mt-4 flex items-center gap-3">
          <span className={cn(
            'flex h-9 w-9 items-center justify-center rounded-full',
            gapPositive ? 'bg-success-weak text-success' : 'bg-danger-weak text-danger',
          )}>
            {gapPositive ? <ArrowUpRight className="h-4 w-4" /> : <ArrowDownRight className="h-4 w-4" />}
          </span>
          <div>
            <div className="num text-sm font-semibold text-fg">
              {formatPct(result.gap.pct)} valuation gap
            </div>
            <div className="text-xs text-fg-subtle">{result.gap.display}</div>
          </div>
        </div>

        <div className="mt-4">
          <ValueRangeBar
            low={result.range.low.lakhs}
            value={result.predicted.lakhs}
            high={result.range.high.lakhs}
            coverage={result.range.coverage}
          />
        </div>

        <p className="mt-4 flex items-center gap-1.5 text-xs text-fg-subtle">
          <Info className="h-3.5 w-3.5" />
          {result.band_note}
        </p>
      </div>

      {/* Drivers */}
      <div className="card p-5 sm:p-6">
        <h3 className="mb-1 text-sm font-semibold text-fg">Why this valuation?</h3>
        <p className="mb-4 text-xs text-fg-subtle">
          Key factors influencing the model's estimate for this property.
        </p>
        <DriverBars drivers={result.drivers} />
      </div>
    </div>
  )
}
