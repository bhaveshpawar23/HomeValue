import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { ThemeProvider } from '@/context/ThemeContext'
import { PropertyProvider } from '@/context/PropertyContext'
import { AppShell } from '@/components/layout/AppShell'
import { Home } from '@/pages/Home'
import { DatasetEDA } from '@/pages/DatasetEDA'
import { ModelPerformance } from '@/pages/ModelPerformance'
import { PricePredictor } from '@/pages/PricePredictor'
import { InvestmentAnalyzer } from '@/pages/InvestmentAnalyzer'
import { SimilarProperties } from '@/pages/SimilarProperties'
import { AboutModel } from '@/pages/AboutModel'

export function App() {
  return (
    <ThemeProvider>
      <PropertyProvider>
        <BrowserRouter>
          <Routes>
            <Route element={<AppShell />}>
              <Route index element={<Home />} />
              <Route path="data" element={<DatasetEDA />} />
              <Route path="model" element={<ModelPerformance />} />
              <Route path="predict" element={<PricePredictor />} />
              <Route path="invest" element={<InvestmentAnalyzer />} />
              <Route path="similar" element={<SimilarProperties />} />
              <Route path="about" element={<AboutModel />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </PropertyProvider>
    </ThemeProvider>
  )
}
