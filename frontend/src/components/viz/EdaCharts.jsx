import {
  Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Scatter, ScatterChart,
  Tooltip, XAxis, YAxis, ZAxis,
} from 'recharts'
import { formatInt, formatLakhsCompact } from '@/lib/format'
import { prefersReducedMotion } from '@/lib/motion'
import { axisProps, useChartTheme } from '@/components/viz/chartTheme'
import { makeTooltip } from '@/components/viz/ChartTooltip'

const anim = () => (prefersReducedMotion() ? 0 : 400)

// ---------------------------------------------------------------- Price distribution
export function PriceHistogram({ data }) {
  const t = useChartTheme()
  const Tip = makeTooltip(
    (p) => [{ label: 'Listings', value: formatInt(p.count), color: t.brand }],
    (p) => `${formatLakhsCompact(p.x0)} – ${formatLakhsCompact(p.x1)}`,
  )
  return (
    <ResponsiveContainer width="100%" height="100%">
      <BarChart data={data.bins} margin={{ top: 8, right: 8, bottom: 4, left: 4 }}>
        <CartesianGrid vertical={false} stroke={t.grid} strokeDasharray="3 3" />
        <XAxis dataKey="mid" {...axisProps(t)} tickFormatter={(v) => formatLakhsCompact(v)} minTickGap={28} />
        <YAxis {...axisProps(t)} tickFormatter={(v) => formatInt(v)} width={44} />
        <Tooltip content={<Tip />} cursor={{ fill: t.brand, fillOpacity: 0.06 }} />
        <Bar dataKey="count" fill={t.brand} radius={[3, 3, 0, 0]} animationDuration={anim()} />
      </BarChart>
    </ResponsiveContainer>
  )
}

// ---------------------------------------------------------------- Area vs price scatter
export function AreaPriceScatter({ data }) {
  const t = useChartTheme()
  const Tip = makeTooltip((p) => [
    { label: 'Area', value: `${formatInt(p.sqft)} sqft` },
    { label: 'Price', value: formatLakhsCompact(p.price), color: t.brand },
    ...(p.bhk ? [{ label: 'Config', value: `${p.bhk} BHK` }] : []),
  ], () => 'Property')
  return (
    <ResponsiveContainer width="100%" height="100%">
      <ScatterChart margin={{ top: 8, right: 12, bottom: 12, left: 4 }}>
        <CartesianGrid stroke={t.grid} strokeDasharray="3 3" />
        <XAxis
          type="number" dataKey="sqft" name="Area" {...axisProps(t)}
          tickFormatter={(v) => formatInt(v)} minTickGap={28}
          label={{ value: 'Built-up area (sqft)', position: 'insideBottom', offset: -6, fill: t.axis, fontSize: 12 }}
        />
        <YAxis
          type="number" dataKey="price" name="Price" {...axisProps(t)}
          tickFormatter={(v) => formatLakhsCompact(v)} width={52}
        />
        <ZAxis range={[26, 26]} />
        <Tooltip content={<Tip />} cursor={{ strokeDasharray: '3 3' }} />
        <Scatter data={data} fill={t.brand} fillOpacity={0.5} animationDuration={anim()} />
      </ScatterChart>
    </ResponsiveContainer>
  )
}

// ---------------------------------------------------------------- Top locations (count)
export function TopLocationsBar({ data }) {
  const t = useChartTheme()
  const Tip = makeTooltip((p) => [{ label: 'Listings', value: formatInt(p.count), color: t.brand }], (p) => p.location)
  return (
    <ResponsiveContainer width="100%" height="100%">
      <BarChart data={data} layout="vertical" margin={{ top: 4, right: 16, bottom: 4, left: 8 }}>
        <CartesianGrid horizontal={false} stroke={t.grid} strokeDasharray="3 3" />
        <XAxis type="number" {...axisProps(t)} tickFormatter={(v) => formatInt(v)} />
        <YAxis type="category" dataKey="location" {...axisProps(t)} width={116} tick={{ fill: t.fgMuted, fontSize: 12 }} />
        <Tooltip content={<Tip />} cursor={{ fill: t.brand, fillOpacity: 0.06 }} />
        <Bar dataKey="count" fill={t.brand} radius={[0, 3, 3, 0]} animationDuration={anim()} barSize={14} />
      </BarChart>
    </ResponsiveContainer>
  )
}

// ---------------------------------------------------------------- Median price by location
export function LocationPriceBar({ data }) {
  const t = useChartTheme()
  const Tip = makeTooltip((p) => [{ label: 'Median price', value: formatLakhsCompact(p.median_price), color: t.palette[2] }], (p) => p.location)
  return (
    <ResponsiveContainer width="100%" height="100%">
      <BarChart data={data} layout="vertical" margin={{ top: 4, right: 16, bottom: 4, left: 8 }}>
        <CartesianGrid horizontal={false} stroke={t.grid} strokeDasharray="3 3" />
        <XAxis type="number" {...axisProps(t)} tickFormatter={(v) => formatLakhsCompact(v)} />
        <YAxis type="category" dataKey="location" {...axisProps(t)} width={116} tick={{ fill: t.fgMuted, fontSize: 12 }} />
        <Tooltip content={<Tip />} cursor={{ fill: t.palette[2], fillOpacity: 0.08 }} />
        <Bar dataKey="median_price" fill={t.palette[2]} radius={[0, 3, 3, 0]} animationDuration={anim()} barSize={14} />
      </BarChart>
    </ResponsiveContainer>
  )
}

// ---------------------------------------------------------------- BHK distribution
export function BhkDistribution({ data }) {
  const t = useChartTheme()
  const Tip = makeTooltip((p) => [{ label: 'Listings', value: formatInt(p.count), color: t.brand }], (p) => `${p.bhk} BHK`)
  return (
    <ResponsiveContainer width="100%" height="100%">
      <BarChart data={data} margin={{ top: 8, right: 8, bottom: 4, left: 4 }}>
        <CartesianGrid vertical={false} stroke={t.grid} strokeDasharray="3 3" />
        <XAxis dataKey="bhk" {...axisProps(t)} />
        <YAxis {...axisProps(t)} tickFormatter={(v) => formatInt(v)} width={44} />
        <Tooltip content={<Tip />} cursor={{ fill: t.brand, fillOpacity: 0.06 }} />
        <Bar dataKey="count" fill={t.brand} radius={[3, 3, 0, 0]} animationDuration={anim()} />
      </BarChart>
    </ResponsiveContainer>
  )
}

// ---------------------------------------------------------------- Area type (count + median)
export function AreaTypeBar({ data }) {
  const t = useChartTheme()
  const Tip = makeTooltip((p) => [
    { label: 'Listings', value: formatInt(p.count), color: t.brand },
    { label: 'Median price', value: formatLakhsCompact(p.median_price) },
  ], (p) => p.area_type)
  return (
    <ResponsiveContainer width="100%" height="100%">
      <BarChart data={data} margin={{ top: 8, right: 8, bottom: 4, left: 4 }}>
        <CartesianGrid vertical={false} stroke={t.grid} strokeDasharray="3 3" />
        <XAxis dataKey="area_type" {...axisProps(t)} interval={0} tick={{ fill: t.axis, fontSize: 11 }} />
        <YAxis {...axisProps(t)} tickFormatter={(v) => formatInt(v)} width={44} />
        <Tooltip content={<Tip />} cursor={{ fill: t.brand, fillOpacity: 0.06 }} />
        <Bar dataKey="count" fill={t.brand} radius={[3, 3, 0, 0]} animationDuration={anim()} />
      </BarChart>
    </ResponsiveContainer>
  )
}

// ---------------------------------------------------------------- Correlation heatmap (custom grid)
export function CorrelationHeatmap({ data }) {
  const { labels, matrix } = data
  const n = labels.length
  const cell = (v) => {
    // Diverging scale: indigo for positive, amber for negative, alpha ~ |v|.
    const a = Math.min(1, Math.abs(v)) * 0.9 + 0.05
    const bg = v >= 0 ? `rgba(99, 102, 241, ${a})` : `rgba(217, 119, 6, ${a})`
    const strong = Math.abs(v) > 0.55
    return { bg, color: strong ? '#fff' : 'rgb(var(--fg-muted))' }
  }
  return (
    <div className="flex h-full items-center justify-center overflow-x-auto">
      <div
        className="grid gap-1 text-center"
        style={{ gridTemplateColumns: `auto repeat(${n}, minmax(44px, 1fr))` }}
      >
        <div />
        {labels.map((l) => (
          <div key={`h-${l}`} className="px-1 pb-1 text-xs font-semibold text-fg-muted">{l}</div>
        ))}
        {matrix.map((row, i) => (
          <ContentsRow key={`r-${i}`} label={labels[i]} row={row} cell={cell} />
        ))}
      </div>
    </div>
  )
}

function ContentsRow({ label, row, cell }) {
  return (
    <>
      <div className="flex items-center justify-end pr-2 text-xs font-semibold text-fg-muted">{label}</div>
      {row.map((v, j) => {
        const c = cell(v)
        return (
          <div
            key={j}
            className="num flex h-11 items-center justify-center rounded-md text-xs font-semibold tabular-nums"
            style={{ background: c.bg, color: c.color }}
            title={`${v}`}
          >
            {v.toFixed(2)}
          </div>
        )
      })}
    </>
  )
}
