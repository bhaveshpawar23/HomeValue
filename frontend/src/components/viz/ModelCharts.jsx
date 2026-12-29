import {
  Bar, BarChart, CartesianGrid, Cell, ErrorBar, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts'
import { prefersReducedMotion } from '@/lib/motion'
import { axisProps, useChartTheme } from '@/components/viz/chartTheme'
import { makeTooltip } from '@/components/viz/ChartTooltip'

const anim = () => (prefersReducedMotion() ? 0 : 400)
const f3 = (v) => v.toFixed(3)

// ---------------------------------------------------------------- Test-set R² by model
export function ModelComparisonChart({ data }) {
  const t = useChartTheme()
  const rows = [...data].sort((a, b) => a.R2 - b.R2)
  const Tip = makeTooltip((p) => [
    { label: 'Test R²', value: f3(p.R2), color: p.is_best ? t.brand : t.axis },
    { label: 'MAE', value: `${p.MAE.toFixed(1)} L` },
    { label: 'RMSE', value: `${p.RMSE.toFixed(1)} L` },
    { label: 'MAPE', value: `${p.MAPE.toFixed(1)}%` },
  ], (p) => p.model)
  return (
    <ResponsiveContainer width="100%" height="100%">
      <BarChart data={rows} layout="vertical" margin={{ top: 4, right: 20, bottom: 4, left: 8 }}>
        <CartesianGrid horizontal={false} stroke={t.grid} strokeDasharray="3 3" />
        <XAxis type="number" domain={[0, 1]} {...axisProps(t)} tickFormatter={f3} />
        <YAxis type="category" dataKey="model" {...axisProps(t)} width={150} tick={{ fill: t.fgMuted, fontSize: 12 }} />
        <Tooltip content={<Tip />} cursor={{ fill: t.brand, fillOpacity: 0.06 }} />
        <Bar dataKey="R2" radius={[0, 3, 3, 0]} animationDuration={anim()} barSize={16}>
          {rows.map((r, i) => (
            <Cell key={i} fill={r.is_best ? t.brand : t.grid} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  )
}

// ---------------------------------------------------------------- Cross-validated R² (mean ± std)
export function CvChart({ data }) {
  const t = useChartTheme()
  const rows = [...data].sort((a, b) => a.R2_mean - b.R2_mean)
  const Tip = makeTooltip((p) => [
    { label: 'CV R² (mean)', value: f3(p.R2_mean), color: p.is_best ? t.brand : t.axis },
    { label: 'Std. dev.', value: `± ${f3(p.R2_std)}` },
  ], (p) => p.model)
  return (
    <ResponsiveContainer width="100%" height="100%">
      <BarChart data={rows} layout="vertical" margin={{ top: 4, right: 20, bottom: 4, left: 8 }}>
        <CartesianGrid horizontal={false} stroke={t.grid} strokeDasharray="3 3" />
        <XAxis type="number" domain={[0, 1]} {...axisProps(t)} tickFormatter={f3} />
        <YAxis type="category" dataKey="model" {...axisProps(t)} width={150} tick={{ fill: t.fgMuted, fontSize: 12 }} />
        <Tooltip content={<Tip />} cursor={{ fill: t.brand, fillOpacity: 0.06 }} />
        <Bar dataKey="R2_mean" radius={[0, 3, 3, 0]} animationDuration={anim()} barSize={16}>
          {rows.map((r, i) => (
            <Cell key={i} fill={r.is_best ? t.brand : t.grid} />
          ))}
          <ErrorBar dataKey="R2_std" direction="x" width={4} strokeWidth={1.5} stroke={t.fgMuted} />
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  )
}

// ---------------------------------------------------------------- Permutation importance
export function ImportanceBars({ data }) {
  const t = useChartTheme()
  const rows = [...data].sort((a, b) => a.importance - b.importance)
  const Tip = makeTooltip((p) => [{ label: 'Importance', value: f3(p.importance), color: t.brand }], (p) => p.label)
  return (
    <ResponsiveContainer width="100%" height="100%">
      <BarChart data={rows} layout="vertical" margin={{ top: 4, right: 20, bottom: 4, left: 8 }}>
        <CartesianGrid horizontal={false} stroke={t.grid} strokeDasharray="3 3" />
        <XAxis type="number" {...axisProps(t)} tickFormatter={f3} />
        <YAxis type="category" dataKey="label" {...axisProps(t)} width={130} tick={{ fill: t.fgMuted, fontSize: 12 }} />
        <Tooltip content={<Tip />} cursor={{ fill: t.brand, fillOpacity: 0.06 }} />
        <Bar dataKey="importance" fill={t.brand} radius={[0, 3, 3, 0]} animationDuration={anim()} barSize={16} />
      </BarChart>
    </ResponsiveContainer>
  )
}
