/**
 * ChartTooltip — token-styled tooltip. `rows` maps the raw payload into
 * human-readable label/value pairs so each chart controls its own formatting.
 */
export function makeTooltip(rows, titleOf) {
  return function ChartTooltip({ active, payload, label }) {
    if (!active || !payload || payload.length === 0) return null
    const first = payload[0]?.payload
    const title = titleOf ? titleOf(first) : String(label ?? '')
    return (
      <div className="rounded-lg border border-line bg-surface px-3 py-2 shadow-card-hover">
        {title && <div className="mb-1 text-xs font-semibold text-fg">{title}</div>}
        <div className="space-y-0.5">
          {rows(first).map((r, i) => (
            <div key={i} className="flex items-center gap-2 text-xs">
              {r.color && <span className="h-2 w-2 rounded-full" style={{ background: r.color }} />}
              <span className="text-fg-subtle">{r.label}</span>
              <span className="num ml-auto font-semibold text-fg">{r.value}</span>
            </div>
          ))}
        </div>
      </div>
    )
  }
}
