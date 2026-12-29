import { motion } from 'framer-motion'
import { Gauge, TrendingUp, Settings2 } from 'lucide-react'
import { useApi } from '@/hooks/useApi'
import { api } from '@/lib/api'
import { stagger, fadeUp } from '@/lib/motion'
import { SectionHeader } from '@/components/ui/SectionHeader'
import { KpiCard } from '@/components/ui/KpiCard'
import { Badge } from '@/components/ui/Badge'
import { Tabs } from '@/components/ui/Tabs'
import { Tooltip } from '@/components/ui/Tooltip'
import { LoadingState, ErrorState } from '@/components/ui/feedback'
import { ChartCard } from '@/components/viz/ChartCard'
import { ModelComparisonChart, CvChart, ImportanceBars } from '@/components/viz/ModelCharts'

export function ModelPerformance() {
  const { data, loading, error, reload } = useApi(() => api.models(), [])

  if (loading) return <LoadingState message="Loading model metrics…" />
  if (error || !data) return <ErrorState message="Could not load model data." detail={error?.message} onRetry={reload} />

  const tm = data.test_metrics
  const cv = data.cv_best

  return (
    <div className="space-y-10">
      <SectionHeader
        eyebrow="Model Performance"
        title="How accurate is the model?"
        description="All metrics are computed on a held-out test set and verified with cross-validation. Nothing is fabricated."
      />

      {/* KPI row */}
      <motion.div variants={stagger} initial="hidden" animate="show" className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <motion.div variants={fadeUp}>
          <KpiCard
            label="Test R²"
            value={tm.R2.toFixed(3)}
            context="Proportion of price variance explained"
            icon={<TrendingUp className="h-4 w-4" />}
            tone="brand"
          />
        </motion.div>
        <motion.div variants={fadeUp}>
          <KpiCard
            label="Test MAE"
            value={`${tm.MAE.toFixed(1)} L`}
            context="Median absolute error in lakhs"
            icon={<Gauge className="h-4 w-4" />}
            tone="success"
          />
        </motion.div>
        <motion.div variants={fadeUp}>
          <KpiCard
            label="CV R² (mean)"
            value={cv.R2_mean.toFixed(3)}
            context={`Std: ± ${cv.R2_std.toFixed(3)}`}
            icon={<Settings2 className="h-4 w-4" />}
            tone="warning"
          />
        </motion.div>
        <motion.div variants={fadeUp}>
          <KpiCard
            label="Primary metric"
            value={data.primary_metric}
            context={data.selection}
            icon={<Gauge className="h-4 w-4" />}
            tone="neutral"
          />
        </motion.div>
      </motion.div>

      {/* Best model badge */}
      <div className="flex flex-wrap items-center gap-3">
        <span className="text-sm font-medium text-fg-muted">Best model:</span>
        <Badge tone="brand" icon={<TrendingUp className="h-3 w-3" />}>{data.best_model_full}</Badge>
        {data.tuning.used_tuned && <Badge tone="success">Hyperparameter tuned</Badge>}
      </div>

      {/* Tabs: comparison / CV / importance */}
      <Tabs
        items={[
          {
            id: 'comparison',
            label: 'Test-set comparison',
            icon: <Gauge className="h-4 w-4" />,
            content: (
              <div className="space-y-6">
                <ChartCard
                  title="Test-set R² by model"
                  subtitle="Higher is better"
                  height={Math.max(280, data.comparison.length * 44 + 60)}
                  interpretation={`${data.best_model_full} achieves the highest test R². All models are evaluated on the same held-out split.`}
                >
                  <ModelComparisonChart data={data.comparison} />
                </ChartCard>

                {/* Metrics table */}
                <div className="card overflow-hidden p-5">
                  <h3 className="mb-3 text-sm font-semibold text-fg">Detailed test-set metrics</h3>
                  <div className="overflow-x-auto">
                    <table className="w-full text-sm">
                      <thead>
                        <tr className="border-b border-line text-left text-xs font-semibold uppercase tracking-wider text-fg-subtle">
                          <th className="py-2.5 pr-4">Model</th>
                          <th className="py-2.5 pr-4 text-right">R²</th>
                          <th className="py-2.5 pr-4 text-right">MAE (L)</th>
                          <th className="py-2.5 pr-4 text-right">RMSE (L)</th>
                          <th className="py-2.5 text-right">MAPE (%)</th>
                        </tr>
                      </thead>
                      <tbody>
                        {[...data.comparison].sort((a, b) => b.R2 - a.R2).map((r) => (
                          <tr key={r.model} className={`border-b border-line/50 ${r.is_best ? 'bg-brand-weak/40' : ''}`}>
                            <td className="py-2.5 pr-4 font-medium text-fg">
                              {r.model}
                              {r.is_best && <span className="ml-2 text-xs text-brand">★</span>}
                            </td>
                            <td className="py-2.5 pr-4 text-right num">{r.R2.toFixed(4)}</td>
                            <td className="py-2.5 pr-4 text-right num">{r.MAE.toFixed(2)}</td>
                            <td className="py-2.5 pr-4 text-right num">{r.RMSE.toFixed(2)}</td>
                            <td className="py-2.5 text-right num">{r.MAPE.toFixed(2)}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>
            ),
          },
          {
            id: 'cv',
            label: 'Cross-validation',
            icon: <Settings2 className="h-4 w-4" />,
            content: (
              <div className="space-y-6">
                <ChartCard
                  title="5-fold cross-validated R²"
                  subtitle="Mean ± standard deviation"
                  height={Math.max(280, data.cross_validation.length * 44 + 60)}
                  interpretation="Cross-validation guards against overfitting to a single test split. Low variance (small error bars) indicates stable performance."
                >
                  <CvChart data={data.cross_validation} />
                </ChartCard>

                {/* Tuning details */}
                {data.tuning.used_tuned && data.tuning.best_params && Object.keys(data.tuning.best_params).length > 0 && (
                  <div className="card p-5">
                    <h3 className="mb-3 text-sm font-semibold text-fg">Best hyperparameters</h3>
                    <div className="flex flex-wrap gap-2">
                      {Object.entries(data.tuning.best_params).map(([k, v]) => (
                        <Tooltip key={k} content={String(k)}>
                          <span className="chip">
                            <span className="text-fg-subtle">{k}:</span>
                            <span className="font-medium text-fg">{String(v)}</span>
                          </span>
                        </Tooltip>
                      ))}
                    </div>
                    {data.tuning.default_holdout && data.tuning.tuned_holdout && (
                      <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2">
                        <div className="rounded-xl border border-line bg-surface-2/60 p-4">
                          <p className="text-xs font-semibold uppercase tracking-wider text-fg-subtle">Default holdout</p>
                          <p className="mt-1 num text-lg font-bold text-fg">R² {data.tuning.default_holdout.R2?.toFixed(4) ?? '—'}</p>
                        </div>
                        <div className="rounded-xl border border-line bg-surface-2/60 p-4">
                          <p className="text-xs font-semibold uppercase tracking-wider text-fg-subtle">Tuned holdout</p>
                          <p className="mt-1 num text-lg font-bold text-brand">R² {data.tuning.tuned_holdout.R2?.toFixed(4) ?? '—'}</p>
                        </div>
                      </div>
                    )}
                  </div>
                )}
              </div>
            ),
          },
          {
            id: 'importance',
            label: 'Feature importance',
            icon: <TrendingUp className="h-4 w-4" />,
            content: (
              <ChartCard
                title="Permutation importance"
                subtitle="How much the model relies on each feature"
                height={Math.max(280, data.importance.length * 44 + 60)}
                interpretation="Permutation importance measures how much model accuracy drops when a feature is randomly shuffled. Higher means the model depends more on that input."
              >
                <ImportanceBars data={data.importance} />
              </ChartCard>
            ),
          },
        ]}
      />
    </div>
  )
}
