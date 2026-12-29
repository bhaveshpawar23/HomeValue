import { BookOpen, Building2, Database, Gauge, Home, LineChart, Sparkles } from 'lucide-react'

/** Single source of truth for routes + navigation. */
export const NAV_ROUTES = [
  { path: '/', label: 'Overview', short: 'Overview', Icon: Home },
  { path: '/data', label: 'Dataset & EDA', short: 'Data', Icon: Database },
  { path: '/model', label: 'Model Performance', short: 'Model', Icon: Gauge },
  { path: '/predict', label: 'Price Predictor', short: 'Predict', Icon: Sparkles },
  { path: '/invest', label: 'Investment Analyzer', short: 'Invest', Icon: LineChart },
  { path: '/similar', label: 'Similar Properties', short: 'Similar', Icon: Building2 },
  { path: '/about', label: 'About the Model', short: 'About', Icon: BookOpen },
]
