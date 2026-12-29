import { createContext, useCallback, useContext, useMemo, useState } from 'react'

/**
 * PropertyContext — preserves the property the user entered (and their last
 * prediction) across pages, so "Analyze this property" can carry context from
 * the Price Predictor into the Investment Analyzer without re-entry.
 */
const Ctx = createContext(null)

export function PropertyProvider({ children }) {
  const [property, setPropertyState] = useState(null)
  const [listingPrice, setListingPrice] = useState(null)
  const [lastPrediction, setLastPrediction] = useState(null)

  const setProperty = useCallback((p) => setPropertyState(p), [])

  const seed = useCallback((p, listing) => {
    setPropertyState((cur) => cur ?? p)
    setListingPrice((cur) => (cur === null ? listing : cur))
  }, [])

  const value = useMemo(
    () => ({
      property, listingPrice, lastPrediction,
      setProperty, setListingPrice, setLastPrediction, seed,
    }),
    [property, listingPrice, lastPrediction, setProperty, seed],
  )

  return <Ctx.Provider value={value}>{children}</Ctx.Provider>
}

export function useProperty() {
  const ctx = useContext(Ctx)
  if (!ctx) throw new Error('useProperty must be used within PropertyProvider')
  return ctx
}
