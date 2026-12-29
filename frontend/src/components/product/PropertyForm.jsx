import { Field } from '@/components/ui/Field'
import { NumberField } from '@/components/ui/NumberField'
import { SegmentedControl } from '@/components/ui/SegmentedControl'
import { Select } from '@/components/ui/Select'

function StepSection({ step, title, description, children }) {
  return (
    <section>
      <div className="mb-4 flex items-center gap-3">
        <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-brand-weak text-xs font-bold text-brand">
          {step}
        </span>
        <div>
          <h3 className="text-sm font-semibold text-fg">{title}</h3>
          {description && <p className="text-xs text-fg-subtle">{description}</p>}
        </div>
      </div>
      <div className="grid grid-cols-1 gap-x-5 gap-y-4 sm:grid-cols-2">{children}</div>
    </section>
  )
}

const BHK_OPTS = [1, 2, 3, 4, 5, 6].map((n) => ({ label: String(n), value: n }))
const READY_OPTS = [
  { label: 'Ready to move', value: 1 },
  { label: 'Under construction', value: 0 },
]

/** PropertyForm — the guided, grouped input flow shared by Predictor & Analyzer. */
export function PropertyForm({ value, onChange, options, errors, marketExtra }) {
  return (
    <div className="space-y-8">
      <StepSection step={1} title="Property" description="Where it is and how it's classified">
        <Field id="f-location" label="Location" required error={errors.location}
          helper="Bengaluru locality — start typing to search">
          <Select id="f-location" searchable value={value.location} invalid={!!errors.location}
            onChange={(location) => onChange({ location })} options={options.locations}
            placeholder="Search localities…" />
        </Field>
        <Field id="f-area-type" label="Area type" required error={errors.area_type}
          helper="How the built-up area is measured">
          <Select id="f-area-type" value={value.area_type} invalid={!!errors.area_type}
            onChange={(area_type) => onChange({ area_type })} options={options.area_types} />
        </Field>
      </StepSection>

      <StepSection step={2} title="Characteristics" description="Size and room configuration">
        <Field label="Configuration" required error={errors.bhk} className="sm:col-span-2"
          helper="Number of bedrooms (BHK)">
          <SegmentedControl aria-label="Bedrooms" options={BHK_OPTS} value={value.bhk}
            onChange={(bhk) => onChange({ bhk })} />
        </Field>
        <Field id="f-sqft" label="Built-up area" required error={errors.total_sqft}
          hint="in sqft" helper="Total built-up area">
          <NumberField id="f-sqft" value={value.total_sqft} min={1} step={50} unit="sqft"
            invalid={!!errors.total_sqft} placeholder="e.g. 1200"
            onChange={(total_sqft) => onChange({ total_sqft })} />
        </Field>
        <div className="grid grid-cols-2 gap-4">
          <Field id="f-bath" label="Bathrooms" error={errors.bath}>
            <NumberField id="f-bath" value={value.bath} min={0} max={20} steppers invalid={!!errors.bath}
              onChange={(bath) => onChange({ bath })} />
          </Field>
          <Field id="f-balcony" label="Balconies" error={errors.balcony}>
            <NumberField id="f-balcony" value={value.balcony} min={0} max={20} steppers invalid={!!errors.balcony}
              onChange={(balcony) => onChange({ balcony })} />
          </Field>
        </div>
      </StepSection>

      <StepSection step={3} title="Market context" description="Availability and, optionally, the asking price">
        <Field label="Availability" helper="Ready to move affects value in the model">
          <SegmentedControl aria-label="Availability" options={READY_OPTS} value={value.ready ? 1 : 0}
            onChange={(v) => onChange({ ready: v === 1 })} />
        </Field>
        {marketExtra}
      </StepSection>
    </div>
  )
}
