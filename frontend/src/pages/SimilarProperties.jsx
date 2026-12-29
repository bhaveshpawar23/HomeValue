import { useCallback, useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { Building2, Search } from 'lucide-react'
import { api } from '@/lib/api'
import { useProperty } from '@/context/PropertyContext'
import { useApi } from '@/hooks/useApi'
import { stagger, fadeUp } from '@/lib/motion'
import { SectionHeader } from '@/components/ui/SectionHeader'
import { Button } from '@/components/ui/Button'
import { LoadingState, ErrorState } from '@/components/ui/feedback'
import { PropertyForm } from '@/components/product/PropertyForm'
import { PropertyCard } from '@/components/product/PropertyCard'
import { formatLakhs } from '@/lib/format'

export function SimilarProperties() {
  const { property: ctxProp, setProperty: ctxSetProperty } = useProperty()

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
  const [errors, setErrors] = useState({})
  const [result, setResult] = useState(null)
  const [submitting, setSubmitting] = useState(false)
  const [submitErr, setSubmitErr] = useState(null)

  // Seed from context
  useEffect(() => {
    if (ctxProp) setProperty(ctxProp)
  }, [ctxProp])

  // Seed from API defaults
  useEffect(() => {
    if (!options || ctxProp) return
    const d = options.defaults
    setProperty((prev) =>
      prev.location ? prev : { ...prev, location: d.location, area_type: d.area_type, total_sqft: d.total_sqft, bath: d.bath, balcony: d.balcony, bhk: d.bhk },
    )
  }, [options, ctxProp])

  const onChange = useCallback((patch) => {
    setProperty((prev) => ({ ...prev, ...patch }))
    setErrors({})
    setResult(null)
  }, [])

  const onSubmit = useCallback(async () => {
    if (!options) return
    if (!property.location?.trim()) {
      setErrors({ location: 'Choose a location.' })
      return
    }
    setSubmitting(true)
    setSubmitErr(null)
    try {
      const res = await api.similar(property, 12)
      setResult(res)
      ctxSetProperty(property)
    } catch (e) {
      const msg = e instanceof Error ? e.message : 'Something went wrong.'
      setSubmitErr(msg)
    } finally {
      setSubmitting(false)
    }
  }, [property, options, ctxSetProperty])

  if (optLoading) return <LoadingState message="Loading options…" />
  if (optErr || !options) return <ErrorState message="Could not load form options." detail={optErr?.message} />

  return (
    <div className="space-y-8">
      <SectionHeader
        eyebrow="Similar Properties"
        title="Find comparable listings"
        description="Discover properties similar to yours in the Bengaluru market."
      />

      <div className="card p-6 sm:p-7">
        <PropertyForm value={property} onChange={onChange} options={options} errors={errors} />
        <div className="mt-8 border-t border-line pt-6">
          <Button variant="primary" size="lg" loading={submitting} onClick={onSubmit}>
            <Search className="h-4 w-4" /> Find similar properties
          </Button>
          {submitErr && <p className="mt-4 text-sm text-danger">{submitErr}</p>}
        </div>
      </div>

      {result && (
        <motion.div variants={stagger} initial="hidden" animate="show">
          <div className="mb-4 flex flex-wrap items-center gap-3">
            <span className="eyebrow">{result.count} comparable properties</span>
            {result.median_price != null && (
              <span className="chip">Median price: {formatLakhs(result.median_price)}</span>
            )}
          </div>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 items-stretch">
            {result.items.map((item, i) => (
              <motion.div key={i} variants={fadeUp} className="h-full">
                <PropertyCard item={item} />
              </motion.div>
            ))}
          </div>

          {result.items.length === 0 && (
            <div className="card flex flex-col items-center justify-center p-10 text-center">
              <Building2 className="h-8 w-8 text-fg-subtle" />
              <p className="mt-3 text-sm font-semibold text-fg">No comparable listings found</p>
              <p className="mt-1 text-sm text-fg-muted">Try adjusting the property details.</p>
            </div>
          )}
        </motion.div>
      )}
    </div>
  )
}
