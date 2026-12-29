/** Inline validation for the property form. Mirrors the API's own bounds. */

/** Validate property input fields. Returns an object with error messages keyed by field name. */
export function validateProperty(v, opt) {
  const e = {}
  if (!v.location || !v.location.trim()) e.location = 'Choose a location.'
  else if (opt && !opt.locations.includes(v.location)) e.location = 'Pick a location from the list.'
  if (!v.area_type) e.area_type = 'Choose an area type.'

  if (!Number.isFinite(v.total_sqft) || v.total_sqft <= 0) e.total_sqft = 'Enter the built-up area.'
  else if (v.total_sqft < 100) e.total_sqft = 'That looks too small — check the area.'
  else if (v.total_sqft > 50000) e.total_sqft = 'That looks unusually large — check the area.'

  if (!Number.isFinite(v.bhk) || v.bhk < 1) e.bhk = 'At least 1 bedroom.'
  if (!Number.isFinite(v.bath) || v.bath < 0) e.bath = "Bathrooms can't be negative."
  if (!Number.isFinite(v.balcony) || v.balcony < 0) e.balcony = "Balconies can't be negative."
  return e
}

export function validateListing(listing) {
  if (!Number.isFinite(listing) || listing <= 0) return 'Enter the asking price in Lakhs.'
  if (listing > 100000) return 'That asking price looks unusually high.'
  return undefined
}

export function hasErrors(e) {
  return Object.values(e).some(Boolean)
}
