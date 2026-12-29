import { BarChart3, Home, Sparkles, TrendingUp } from 'lucide-react'

const STEPS = [
  { Icon: Home, title: 'Property details', body: 'Enter location, size, and configuration.' },
  { Icon: Sparkles, title: 'AI valuation', body: 'A trained model estimates market value with a range.' },
  { Icon: BarChart3, title: 'Market comparison', body: 'Compare against similar Bengaluru listings.' },
  { Icon: TrendingUp, title: 'Investment insight', body: 'See how the asking price compares to the estimate.' },
]

/** WorkflowSteps — how the product works, as a calm connected sequence. */
export function WorkflowSteps() {
  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {STEPS.map((s, i) => (
        <div key={s.title} className="relative">
          {i < STEPS.length - 1 && (
            <div className="absolute left-[calc(100%-0.5rem)] top-9 hidden h-px w-8 bg-line lg:block" aria-hidden />
          )}
          <div className="card-interactive h-full p-5">
            <div className="flex items-center gap-3">
              <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-brand-weak text-brand">
                <s.Icon className="h-5 w-5" />
              </span>
              <span className="num text-xs font-semibold text-fg-subtle">STEP {i + 1}</span>
            </div>
            <h3 className="mt-3 text-sm font-semibold text-fg">{s.title}</h3>
            <p className="mt-1 text-sm leading-relaxed text-fg-muted">{s.body}</p>
          </div>
        </div>
      ))}
    </div>
  )
}
