import { Bath, BedDouble, MapPin, Maximize } from 'lucide-react'
import { formatInt } from '@/lib/format'

/** PropertyCard — one comparable listing. */
export function PropertyCard({ item }) {
  return (
    <div className="card-interactive p-5 h-full flex flex-col">
      <div className="flex items-start justify-between gap-2">
        <div className="num font-display text-xl font-bold text-fg">{item.price_display}</div>
        <span className="chip shrink-0">{item.price_per_sqft_display}/sqft</span>
      </div>
      <div className="mt-2 flex items-center gap-1.5 text-sm text-fg-muted">
        <MapPin className="h-3.5 w-3.5 shrink-0 text-fg-subtle" />
        <span className="truncate">{item.location}</span>
      </div>
      <div className="mt-1 text-xs text-fg-subtle">{item.area_type}</div>

      <div className="mt-auto pt-4 flex flex-wrap gap-x-4 gap-y-1.5 border-t border-line text-sm text-fg-muted">
        <Spec icon={<BedDouble className="h-4 w-4" />} value={item.bhk != null ? `${item.bhk} BHK` : '—'} />
        <Spec icon={<Maximize className="h-4 w-4" />} value={item.total_sqft != null ? `${formatInt(item.total_sqft)} sqft` : '—'} />
        <Spec icon={<Bath className="h-4 w-4" />} value={item.bath != null ? `${item.bath} bath` : '—'} />
      </div>
    </div>
  )
}

function Spec({ icon, value }) {
  return (
    <span className="inline-flex items-center gap-1.5">
      <span className="text-fg-subtle">{icon}</span>
      <span className="num">{value}</span>
    </span>
  )
}
