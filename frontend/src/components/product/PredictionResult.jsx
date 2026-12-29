import { Info, LineChart, Sparkles } from 'lucide-react'
import { formatLakhsCompact } from '@/lib/format'
import { useCountUp } from '@/hooks/useCountUp'
import { Button } from '@/components/ui/Button'
import { Tooltip } from '@/components/ui/Tooltip'
import { Disclosure } from '@/components/ui/Disclosure'
import { DriverBars } from '@/components/viz/DriverList'
import { ValueRangeBar } from '@/components/viz/ValueRangeBar'

/** PredictionResult — the value reveal: animated figure, range, model, drivers. */
export function PredictionResult({ result, onAnalyze }) {
  const shown = useCountUp(result.predicted.lakhs, 950, true)
  const displayValue = shown || result.predicted.lakhs
  return (
    <div className="card animate-fade-up p-6 sm:p-7">
      <div className="flex items-start justify-between gap-3">
        <span className="eyebrow">Estimated market value</span>
        <Tooltip content={`Model: ${result.model_full}`}>
          <span className="chip max-w-[9rem] gap-1.5 text-brand">
            <Sparkles className="h-3 w-3 shrink-0" />
            <span className="truncate">{result.model}</span>
          </span>
        </Tooltip>
      </div>

      <div className="num mt-2 font-display text-5xl font-bold tracking-tight text-fg">
        {formatLakhsCompact(displayValue)}
      </div>
      <p className="mt-1 text-sm text-fg-muted">{result.predicted.rupees_display}</p>

      <div className="mt-6">
        <ValueRangeBar
          low={result.range.low.lakhs}
          value={result.predicted.lakhs}
          high={result.range.high.lakhs}
          coverage={result.range.coverage}
        />
      </div>

      <p className="mt-4 flex items-center gap-1.5 text-xs text-fg-subtle">
        <Info className="h-3.5 w-3.5" />
        Model-based valuation — an estimate, not a guaranteed sale price.
      </p>

      <div className="my-6 h-px bg-line" />

      <h3 className="text-sm font-semibold text-fg">What drives this estimate</h3>
      <p className="mb-4 mt-1 text-xs leading-relaxed text-fg-subtle">
        Bar length shows how much each factor influences the model overall. The tag shows how this
        property compares with typical listings.
      </p>
      <DriverBars drivers={result.drivers} />

      <Disclosure summary="How does this work?" className="mt-5">
        <p>
          The estimate comes from a gradient-boosted model trained on cleaned Bengaluru listings.
          The bars reflect <strong>permutation importance</strong> — how much the model's accuracy
          drops when a feature is shuffled — so they describe general influence, not a fixed rupee
          amount added by each field. The range is a conformal-style interval from the model's
          historical errors.
        </p>
      </Disclosure>

      {onAnalyze && (
        <div className="mt-6">
          <Button variant="secondary" fullWidth onClick={onAnalyze}>
            <LineChart className="h-4 w-4" />
            Analyze this property's price
          </Button>
        </div>
      )}
    </div>
  )
}
