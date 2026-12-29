import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { ArrowRight, BarChart3, Building2, Home as HomeIcon, LineChart, Sparkles } from 'lucide-react'
import { useApi } from '@/hooks/useApi'
import { api } from '@/lib/api'
import { formatInt } from '@/lib/format'
import { stagger, fadeUp } from '@/lib/motion'
import { SectionHeader } from '@/components/ui/SectionHeader'
import { KpiCard } from '@/components/ui/KpiCard'
import { Button } from '@/components/ui/Button'
import { HeroValuationCard } from '@/components/product/HeroValuationCard'
import { WorkflowSteps } from '@/components/product/WorkflowSteps'
import { Skeleton } from '@/components/ui/feedback'

export function Home() {
  const navigate = useNavigate()
  const { data, loading, error } = useApi(() => api.summary(), [])

  return (
    <div className="space-y-10">
      {/* ─── Hero ─── */}
      <section className="hero-surface relative overflow-hidden rounded-3xl px-6 py-10 sm:px-10 sm:py-14 lg:py-16">
        {/* decorative radial */}
        <div className="pointer-events-none absolute -right-32 -top-32 h-[500px] w-[500px] rounded-full bg-brand/10 blur-3xl" aria-hidden />

        <motion.div
          className="relative z-10 flex flex-col items-start gap-8 lg:flex-row lg:items-center lg:justify-between"
          variants={stagger}
          initial="hidden"
          animate="show"
        >
          <motion.div variants={fadeUp} className="max-w-xl">
            <span className="mb-4 inline-flex items-center gap-1.5 rounded-full border border-white/10 bg-white/5 px-3 py-1 text-xs font-medium text-white/70">
              <Sparkles className="h-3 w-3" /> AI-powered property intelligence
            </span>
            <h1 className="font-display text-3xl font-bold leading-tight tracking-tight text-white sm:text-4xl lg:text-[2.75rem]">
              Know the real value of any{' '}
              <span className="bg-gradient-to-r from-blue-300 to-indigo-200 bg-clip-text text-transparent">
                Bengaluru home
              </span>
            </h1>
            <p className="mt-4 max-w-md text-base leading-relaxed text-white/80">
              Estimate fair market value, understand what drives the price, and compare
              an asking price with a model-based valuation.
            </p>

            <div className="mt-6 flex flex-wrap gap-3">
              <Button
                variant="primary"
                size="lg"
                onClick={() => navigate('/predict')}
              >
                Get a valuation <ArrowRight className="h-4 w-4" />
              </Button>
              <Button
                variant="ghost"
                size="lg"
                className="border border-white/20 text-white hover:bg-white/10 hover:text-white"
                onClick={() => navigate('/invest')}
              >
                Analyze investment
              </Button>
            </div>
            <button
              type="button"
              onClick={() => navigate('/predict', { state: { tryExample: true } })}
              className="mt-4 inline-flex items-center gap-1.5 text-sm font-semibold text-white/75 transition-colors hover:text-white"
            >
              Try an example <ArrowRight className="h-3.5 w-3.5" />
            </button>
          </motion.div>

          <motion.div variants={fadeUp} className="w-full max-w-md">
            <HeroValuationCard />
          </motion.div>
        </motion.div>
      </section>

      {/* ─── KPIs ─── */}
      <motion.section
        variants={stagger}
        initial="hidden"
        animate="show"
        className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4 items-stretch"
      >
        {loading ? (
          <>
            {Array.from({ length: 4 }).map((_, i) => (
              <motion.div key={i} variants={fadeUp}>
                <div className="card p-5">
                  <Skeleton className="h-3 w-20" />
                  <Skeleton className="mt-4 h-8 w-28" />
                  <Skeleton className="mt-3 h-3 w-40" />
                </div>
              </motion.div>
            ))}
          </>
        ) : (
          <>
            <motion.div variants={fadeUp} className="h-full">
              <KpiCard
                label="Model"
                value={data?.best_model ?? '—'}
                context={data ? `R² = ${data.metrics.R2.toFixed(3)}` : undefined}
                icon={<Sparkles className="h-4 w-4" />}
                tone="brand"
                valueTooltip={data?.best_model_full}
                valueClassName="text-xl"
              />
            </motion.div>
            <motion.div variants={fadeUp} className="h-full">
              <KpiCard
                label="Test MAE"
                value={data?.metrics.MAE_display ?? '—'}
                context={data ? `${formatInt(data.n_rows_clean)} clean listings` : undefined}
                icon={<BarChart3 className="h-4 w-4" />}
                tone="success"
              />
            </motion.div>
            <motion.div variants={fadeUp} className="h-full">
              <KpiCard
                label="Locations"
                value={data?.n_locations ?? '—'}
                context="Bengaluru localities"
                icon={<Building2 className="h-4 w-4" />}
                tone="warning"
              />
            </motion.div>
            <motion.div variants={fadeUp} className="h-full">
              <KpiCard
                label="Features"
                value={data?.n_features ?? '—'}
                context="Engineered inputs"
                icon={<LineChart className="h-4 w-4" />}
                tone="neutral"
              />
            </motion.div>
          </>
        )}
      </motion.section>

      {error && (
        <div className="rounded-xl border border-danger/20 bg-danger-weak p-4 text-sm text-danger">
          <strong className="font-semibold">Backend unavailable.</strong>{' '}
          Please make sure the API is running on port 8000 and try again.
        </div>
      )}

      {/* ─── Workflow ─── */}
      <section>
        <SectionHeader
          eyebrow="How it works"
          title="Four steps to a smarter decision"
          description="No guesswork. Every number comes from the trained model and real Bengaluru listing data."
        />
        <motion.div
          className="mt-6"
          variants={stagger}
          initial="hidden"
          animate="show"
        >
          <WorkflowSteps />
        </motion.div>
      </section>

      {/* ─── Quick links ─── */}
      <section className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        {[
          { to: '/data', icon: <BarChart3 className="h-5 w-5" />, label: 'Explore the dataset', desc: 'Interactive charts from the cleaned listings.' },
          { to: '/model', icon: <LineChart className="h-5 w-5" />, label: 'Model performance', desc: 'Comparison tables, CV results, and feature importance.' },
          { to: '/about', icon: <HomeIcon className="h-5 w-5" />, label: 'About the model', desc: 'Architecture, training process, and methodology.' },
        ].map((card) => (
          <motion.div key={card.to} variants={fadeUp} initial="hidden" animate="show">
            <button
              onClick={() => navigate(card.to)}
              className="card-interactive group flex w-full items-start gap-4 p-5 text-left"
            >
              <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-brand-weak text-brand transition-colors group-hover:bg-brand group-hover:text-white">
                {card.icon}
              </span>
              <div>
                <p className="text-sm font-semibold text-fg">{card.label}</p>
                <p className="mt-0.5 text-sm text-fg-muted">{card.desc}</p>
              </div>
              <ArrowRight className="ml-auto h-4 w-4 shrink-0 text-fg-subtle transition-transform group-hover:translate-x-0.5 group-hover:text-brand" />
            </button>
          </motion.div>
        ))}
      </section>
    </div>
  )
}
