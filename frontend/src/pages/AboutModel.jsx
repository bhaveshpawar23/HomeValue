import { motion } from 'framer-motion'
import { BookOpen, Cpu, Database, Layers, Settings2, Target, Zap } from 'lucide-react'
import { useApi } from '@/hooks/useApi'
import { api } from '@/lib/api'
import { stagger, fadeUp } from '@/lib/motion'
import { SectionHeader } from '@/components/ui/SectionHeader'
import { KpiCard } from '@/components/ui/KpiCard'
import { Badge } from '@/components/ui/Badge'
import { LoadingState, ErrorState } from '@/components/ui/feedback'
import { Disclosure } from '@/components/ui/Disclosure'

export function AboutModel() {
  const { data, loading, error, reload } = useApi(() => api.models(), [])

  if (loading) return <LoadingState message="Loading model details…" />
  if (error || !data) return <ErrorState message="Could not load model data." detail={error?.message} onRetry={reload} />

  return (
    <div className="space-y-10">
      <SectionHeader
        eyebrow="About the Model"
        title="How the valuation model works"
        description="Technical details about the machine learning pipeline behind SmartHouse AI."
      />

      {/* Model info KPIs */}
      <motion.div variants={stagger} initial="hidden" animate="show" className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <motion.div variants={fadeUp}>
          <KpiCard label="Algorithm" value={data.best_model} context={data.best_model_full} icon={<Cpu className="h-4 w-4" />} tone="brand" valueClassName="text-lg" />
        </motion.div>
        <motion.div variants={fadeUp}>
          <KpiCard label="Test R²" value={data.test_metrics.R2?.toFixed(4)} context="Variance explained" icon={<Target className="h-4 w-4" />} tone="success" />
        </motion.div>
        <motion.div variants={fadeUp}>
          <KpiCard label="Test MAE" value={`${data.test_metrics.MAE?.toFixed(2)} L`} context="Median absolute error" icon={<Zap className="h-4 w-4" />} tone="warning" />
        </motion.div>
        <motion.div variants={fadeUp}>
          <KpiCard label="Primary Metric" value={data.primary_metric} context={data.selection} icon={<Settings2 className="h-4 w-4" />} tone="neutral" />
        </motion.div>
      </motion.div>

      {/* Architecture */}
      <Disclosure summary="Model Architecture" defaultOpen>
        <div className="space-y-4">
          <p>
            SmartHouse AI uses <strong>{data.best_model_full}</strong> — a gradient boosting algorithm
            that builds an ensemble of decision trees sequentially. Each tree corrects the errors of
            the previous ones, resulting in a powerful predictive model.
          </p>
          <p>
            Gradient Boosting was chosen because it handles tabular data exceptionally well, captures
            non-linear relationships between features, and is robust to outliers in housing data.
          </p>
        </div>
      </Disclosure>

      {/* Training Pipeline */}
      <Disclosure summary="Training Pipeline" defaultOpen>
        <div className="space-y-4">
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            {[
              { step: '1', title: 'Data Collection', desc: 'Raw Bengaluru housing listings from public datasets.' },
              { step: '2', title: 'Cleaning', desc: 'Remove duplicates, handle missing values, filter outliers.' },
              { step: '3', title: 'Feature Engineering', desc: 'Location encoding, area normalization, derived features.' },
              { step: '4', title: 'Model Training', desc: 'Train multiple algorithms, compare performance.' },
              { step: '5', title: 'Hyperparameter Tuning', desc: 'Optimize model parameters with cross-validation.' },
              { step: '6', title: 'Evaluation', desc: 'Test-set metrics, cross-validation, permutation importance.' },
            ].map((s) => (
              <div key={s.step} className="flex gap-3 rounded-xl border border-line bg-surface-2/60 p-4">
                <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-brand-weak text-xs font-bold text-brand">
                  {s.step}
                </span>
                <div>
                  <p className="text-sm font-semibold text-fg">{s.title}</p>
                  <p className="mt-0.5 text-xs text-fg-muted">{s.desc}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </Disclosure>

      {/* Hyperparameters */}
      {data.tuning.best_params && Object.keys(data.tuning.best_params).length > 0 && (
        <Disclosure summary="Best Hyperparameters">
          <div className="flex flex-wrap gap-2">
            {Object.entries(data.tuning.best_params).map(([k, v]) => (
              <span key={k} className="chip">
                <span className="text-fg-subtle">{k}:</span>
                <span className="font-medium text-fg">{String(v)}</span>
              </span>
            ))}
          </div>
        </Disclosure>
      )}

      {/* Feature Importance */}
      {data.importance && data.importance.length > 0 && (
        <Disclosure summary="Feature Importance" defaultOpen>
          <p className="mb-4 text-sm text-fg-muted">
            Permutation importance measures how much model accuracy drops when each feature is randomly shuffled.
            Higher values indicate the model relies more heavily on that input.
          </p>
          <div className="space-y-3">
            {data.importance.map((f, i) => (
              <div key={f.feature}>
                <div className="mb-1 flex items-baseline justify-between gap-3">
                  <span className="text-sm font-medium text-fg">{f.label}</span>
                  <span className="num text-sm font-semibold text-fg-muted">{f.importance.toFixed(4)}</span>
                </div>
                <div className="h-2 overflow-hidden rounded-full bg-surface-2">
                  <div
                    className="h-full rounded-full bg-brand transition-[width] duration-500"
                    style={{ width: `${Math.max(4, Math.round((f.importance / data.importance[0].importance) * 100))}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </Disclosure>
      )}

      {/* Limitations */}
      <Disclosure summary="Limitations & Disclaimers">
        <div className="space-y-3">
          <p className="text-sm text-fg-muted">
            This model provides <strong>estimates</strong>, not guarantees. Real estate prices are
            influenced by many factors that may not be captured in the training data, including:
          </p>
          <ul className="list-disc pl-5 text-sm text-fg-muted space-y-1">
            <li>Negotiation dynamics between buyer and seller</li>
            <li>Micro-location factors (floor, facing, view)</li>
            <li>Market timing and economic conditions</li>
            <li>Property condition and recent renovations</li>
            <li>Legal encumbrances or title issues</li>
            <li>Local infrastructure development</li>
          </ul>
          <p className="text-sm text-fg-muted">
            Use this tool as one input in your decision-making process, not as the sole basis
            for investment decisions.
          </p>
        </div>
      </Disclosure>
    </div>
  )
}
