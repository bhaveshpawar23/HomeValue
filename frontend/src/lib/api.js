/**
 * api.js — typed client for the SmartHouse AI FastAPI backend.
 * Requests are same-origin ('/api'): the Vite dev server proxies to :8000, and
 * in production FastAPI serves both the API and the built frontend.
 */

const BASE = (import.meta.env.VITE_API_BASE_URL || '') + '/api'

/** A user-friendly error. `.detail` holds the raw backend message for the
 *  "Technical details" disclosure; `.message` is safe to show directly. */
export class ApiError extends Error {
  constructor(message, status, detail) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.detail = detail
  }
}

async function request(path, init) {
  let res
  try {
    res = await fetch(BASE + path, {
      headers: { 'Content-Type': 'application/json' },
      ...init,
    })
  } catch {
    throw new ApiError(
      "We couldn't reach the valuation service. Please check that the backend is running and try again.",
      0,
    )
  }
  if (!res.ok) {
    let detail
    try {
      const data = await res.json()
      detail = typeof data?.detail === 'string' ? data.detail : JSON.stringify(data?.detail ?? data)
    } catch {
      detail = res.statusText
    }
    const friendly =
      res.status === 503
        ? 'The valuation model is not available yet. Please try again shortly.'
        : res.status === 422
          ? "We couldn't process these property details. Please review the fields and try again."
          : 'Something went wrong while contacting the valuation service.'
    throw new ApiError(friendly, res.status, detail)
  }
  return res.json()
}

function toBody(input, extra) {
  return JSON.stringify({
    area_type: input.area_type,
    location: input.location,
    total_sqft: input.total_sqft,
    bath: input.bath,
    balcony: input.balcony,
    bhk: input.bhk,
    ready: input.ready,
    ...extra,
  })
}

export const api = {
  summary: () => request('/summary'),
  options: () => request('/options'),
  eda: () => request('/eda'),
  models: () => request('/models'),
  predict: (input) =>
    request('/predict', { method: 'POST', body: toBody(input) }),
  investment: (input, listingPrice) =>
    request('/investment-analysis', {
      method: 'POST',
      body: toBody(input, { listing_price: listingPrice }),
    }),
  similar: (input, k = 8) =>
    request('/similar-properties', {
      method: 'POST',
      body: toBody(input, { k }),
    }),
}

export const edaImageUrl = (name) => `${BASE}/eda/image/${encodeURIComponent(name)}`
