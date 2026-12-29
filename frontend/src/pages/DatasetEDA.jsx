import { motion } from 'framer-motion'
import { Database, Table2, BarChart3 } from 'lucide-react'
import { useApi } from '@/hooks/useApi'
import { api } from '@/lib/api'
import { formatInt } from '@/lib/format'
import { stagger, fadeUp } from '@/lib/motion'
import { SectionHeader } from '@/components/ui/SectionHeader'
import { KpiCard } from '@/components/ui/KpiCard'
import { Tabs } from '@/components/ui/Tabs'
import { Disclosure } from '@/components/ui/Disclosure'
import { LoadingState, ErrorState } from '@/components/ui/feedback'
import { ChartCard } from '@/components/viz/ChartCard'
import {
  PriceHistogram,
  AreaPriceScatter,
  TopLocationsBar,
  LocationPriceBar,
  BhkDistribution,
  AreaTypeBar,
  CorrelationHeatmap,
} from '@/components/viz/EdaCharts'

export function DatasetEDA() {
  const { data, loading, error, reload } = useApi(() => api.eda(), [])

  if (loading) return <LoadingState message="Loading dataset analysis…" />
  if (error || !data) return <ErrorState message="Could not load dataset information." detail={error?.message} onRetry={reload} />

  const { overview: ov, target_stats: ts, cleaning, charts, dictionary } = data

  return (
    <div className="space-y-10">
      <SectionHeader
        eyebrow="Dataset & EDA"
        title="Understanding the data"
        description="Every figure below is derived from the actual cleaned Bengaluru listing dataset — not synthetic data."
      />

      {/* Overview KPIs */}
      <motion.div variants={stagger} initial="hidden" animate="show" className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <motion.div variants={fadeUp}>
          <KpiCard label="Raw rows" value={formatInt(ov.rows_raw)} icon={<Database className="h-4 w-4" />} tone="neutral" />
        </motion.div>
        <motion.div variants={fadeUp}>
          <KpiCard label="Clean rows" value={formatInt(ov.rows_clean)} context={`${formatInt(ov.n_features_model)} model features`} icon={<Table2 className="h-4 w-4" />} tone="brand" />
        </motion.div>
        <motion.div variants={fadeUp}>
          <KpiCard label="Locations" value={formatInt(ov.n_locations)} context="Bengaluru localities" icon={<Database className="h-4 w-4" />} tone="warning" />
        </motion.div>
        <motion.div variants={fadeUp}>
          <KpiCard label="Median price" value={ts.median_display} context={`Mean: ${ts.mean_display}`} icon={<BarChart3 className="h-4 w-4" />} tone="success" />
        </motion.div>
      </motion.div>

      {/* Cleaning Steps */}
      <Disclosure summary={`Data cleaning pipeline — from ${formatInt(ov.rows_raw)} to ${formatInt(ov.rows_clean)} rows`}>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-line text-left text-xs font-semibold uppercase tracking-wider text-fg-subtle">
                <th className="py-2.5 pr-4">Step</th>
                <th className="py-2.5 text-right">Rows</th>
              </tr>
            </thead>
            <tbody>
              {cleaning.map((s) => (
                <tr key={s.key} className="border-b border-line/50">
                  <td className="py-2.5 pr-4 text-fg">{s.step}</td>
                  <td className="py-2.5 text-right num font-medium text-fg-muted">
                    {s.kind === 'drop' ? (
                      <span className="text-danger">−{formatInt(s.value)}</span>
                    ) : (
                      formatInt(s.value)
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Disclosure>

      {/* Chart Tabs */}
      <Tabs
        items={[
          {
            id: 'distribution',
            label: 'Price distribution',
            icon: <BarChart3 className="h-4 w-4" />,
            content: (
              <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
                <ChartCard title="Price distribution" subtitle="Listings within 1st–99th percentile" height={320} interpretation={`The distribution is right-skewed: most listings are below ${ts.median_display}, with a long tail of premium properties.`}>
                  <PriceHistogram data={charts.price_hist} />
                </ChartCard>
                <ChartCard title="Area vs price" subtitle="Scatter sample" height={320} interpretation={`Sample of ${charts.area_vs_price_note.n} listings. Price generally increases with built-up area, but location and configuration matter too.`}>
                  <AreaPriceScatter data={charts.area_vs_price} />
                </ChartCard>
              </div>
            ),
          },
          {
            id: 'locations',
            label: 'Locations',
            icon: <Database className="h-4 w-4" />,
            content: (
              <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
                <ChartCard title="Top locations by listing count" subtitle="Top 12 localities" height={360} interpretation="Whitefield, Sarjapur Road, and Electronic City dominate the dataset, reflecting active newer corridors.">
                  <TopLocationsBar data={charts.top_locations} />
                </ChartCard>
                <ChartCard title="Median price by location" subtitle="Where is demand highest?" height={360} interpretation="Premium locations command significantly higher medians — geography drives pricing as much as size.">
                  <LocationPriceBar data={charts.location_price} />
                </ChartCard>
              </div>
            ),
          },
          {
            id: 'features',
            label: 'Features',
            icon: <Table2 className="h-4 w-4" />,
            content: (
              <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
                <ChartCard title="BHK distribution" subtitle="Room configuration breakdown" height={300} interpretation="2 BHK and 3 BHK units dominate the market, with 4+ BHK being relatively rare.">
                  <BhkDistribution data={charts.bhk_dist} />
                </ChartCard>
                <ChartCard title="Area type breakdown" subtitle="How area is measured" height={300} interpretation="Super built-up area is the most common measurement convention in the dataset.">
                  <AreaTypeBar data={charts.area_type_dist} />
                </ChartCard>
                <ChartCard title="Correlation heatmap" subtitle="Pearson correlations between numeric features" height={300} interpretation="Price correlates most with area and BHK. Bath and balcony are moderately correlated with each other and with size.">
                  <CorrelationHeatmap data={charts.correlation} />
                </ChartCard>
              </div>
            ),
          },
        ]}
      />

      {/* Data dictionary */}
      <Disclosure summary={`Data dictionary — ${dictionary.length} columns`}>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-line text-left text-xs font-semibold uppercase tracking-wider text-fg-subtle">
                <th className="py-2.5 pr-4">Column</th>
                <th className="py-2.5 pr-4">Type</th>
                <th className="py-2.5 pr-4">Role</th>
                <th className="py-2.5">Description</th>
              </tr>
            </thead>
            <tbody>
              {dictionary.map((d) => (
                <tr key={d.column} className="border-b border-line/50">
                  <td className="py-2.5 pr-4 font-medium text-fg">{d.column}</td>
                  <td className="py-2.5 pr-4 text-fg-muted">{d.dtype}</td>
                  <td className="py-2.5 pr-4 text-fg-muted">{d.role}</td>
                  <td className="py-2.5 text-fg-muted">{d.description}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Disclosure>
    </div>
  )
}
