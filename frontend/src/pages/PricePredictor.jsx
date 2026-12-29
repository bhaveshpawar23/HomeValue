import { useCallback, useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { LineChart, Sparkles } from 'lucide-react'
import { api } from '@/lib/api'
import { useProperty } from '@/context/PropertyContext'
import { validateProperty, hasErrors } from '@/lib/validate'
import { useApi } from '@/hooks/useApi'
import { stagger, fadeUp } from '@/lib/motion'
import { SectionHeader } from '@/components/ui/SectionHeader'
import { Button } from '@/components/ui/Button'
import { ErrorState } from '@/components/ui/feedback'
import { PropertyForm } from '@/components/product/PropertyForm'
import { PredictionResult } from '@/components/product/PredictionResult'

export function PricePredictor() {
  const navigate = useNavigate()
  const { property: ctxProp, setProperty: ctxSetProperty, setLastPrediction } = useProperty()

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

  // Seed from API defaults
  useEffect(() => {
    if (!options) return
    const d = options.defaults
    setProperty((prev) =>
      prev.location ? prev : { ...prev, location: d.location, area_type: d.area_type, total_sqft: d.total_sqft, bath: d.bath, balcony: d.balcony, bhk: d.bhk },
    )
  }, [options])

  const onChange = useCallback((patch) => {
    setProperty((prev) => ({ ...prev, ...patch }))
    setErrors((current) => {
      const next = { ...current }
      Object.keys(patch).forEach((key) => delete next[key])
      return next
    })
    setResult(null)
  }, [])

  const onSubmit = useCallback(async () => {
    if (!options) return
    const errs = validateProperty(property, options)
    setErrors(errs)
    if (hasErrors(errs)) return
    setSubmitting(true)
    setSubmitErr(null)
    try {
      const res = await api.predict(property)
      setResult(res)
      ctxSetProperty(property)
      setLastPrediction(res)
    } catch (e) {
      const msg = e instanceof Error ? e.message : 'Something went wrong.'
      setSubmitErr(msg)
    } finally {
      setSubmitting(false)
    }
  }, [property, options, ctxSetProperty, setLastPrediction])

  const handleAnalyze = useCallback(() => {
    ctxSetProperty(property)
    navigate('/invest')
  }, [property, ctxSetProperty, navigate])

  if (optLoading) {
    return (
      <div className="flex items-center justify-center py-24">
        <div className="text-sm text-fg-muted">Loading form options…</div>
      </div>
    )
  }

  if (optErr || !options) {
    return <ErrorState message="Could not load form options." detail={optErr?.message} />
  }

  return (
    <div className="space-y-8">
      <SectionHeader
        eyebrow="Price Predictor"
        title="Estimate fair market value"
        description="Enter the property details below. The model will estimate a fair market value with a prediction range."
      />

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-[minmax(0,1fr)_minmax(0,420px)]">
        {/* Form */}
        <motion.div variants={stagger} initial="hidden" animate="show">
          <motion.div variants={fadeUp} className="card p-6 sm:p-7">
            <PropertyForm value={property} onChange={onChange} options={options} errors={errors} />
            <div className="mt-8 flex flex-wrap items-center gap-3 border-t border-line pt-6">
              <Button variant="primary" size="lg" loading={submitting} onClick={onSubmit}>
                <Sparkles className="h-4 w-4" /> Get valuation
              </Button>
              {result && (
                <Button variant="secondary" size="lg" onClick={handleAnalyze}>
                  <LineChart className="h-4 w-4" /> Analyze this property
                </Button>
              )}
            </div>
            {submitErr && (
              <p className="mt-4 text-sm text-danger">{submitErr}</p>
            )}
          </motion.div>
        </motion.div>

        {/* Result */}
        <motion.div variants={fadeUp} initial="hidden" animate="show">
          {result ? (
            <PredictionResult result={result} onAnalyze={handleAnalyze} />
          ) : (
            <div className="card flex flex-col items-center justify-center p-8 text-center">
              <span className="flex h-14 w-14 items-center justify-center rounded-2xl bg-brand-weak text-brand">
                <Sparkles className="h-6 w-6" />
              </span>
              <p className="mt-4 text-sm font-semibold text-fg">Your valuation will appear here</p>
              <p className="mt-1 max-w-xs text-sm text-fg-muted">
                Fill in the property details and press "Get valuation" to see the AI-estimated fair market value.
              </p>
            </div>
          )}
        </motion.div>
      </div>
    </div>
  )
}
