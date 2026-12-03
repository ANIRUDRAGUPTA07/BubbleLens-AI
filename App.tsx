import { HashRouter, Route, Routes } from 'react-router-dom'
import { Layout } from './components/Layout'
import { ObservatoryProvider } from './context/ObservatoryContext'
import { AskPage } from './pages/AskPage'
import { CompaniesPage } from './pages/CompaniesPage'
import { GraphPage } from './pages/GraphPage'
import { MethodologyPage } from './pages/MethodologyPage'
import { NewsPage } from './pages/NewsPage'
import { NotFoundPage } from './pages/NotFoundPage'
import { OverviewPage } from './pages/OverviewPage'
import { RiskRadarPage } from './pages/RiskRadarPage'
import { SimulatorPage } from './pages/SimulatorPage'

export function App() {
  return (
    <HashRouter>
      <ObservatoryProvider>
        <Layout>
          <Routes>
            <Route path="/" element={<OverviewPage />} />
            <Route path="/radar" element={<RiskRadarPage />} />
            <Route path="/graph" element={<GraphPage />} />
            <Route path="/news" element={<NewsPage />} />
            <Route path="/companies" element={<CompaniesPage />} />
            <Route path="/simulator" element={<SimulatorPage />} />
            <Route path="/ask" element={<AskPage />} />
            <Route path="/methodology" element={<MethodologyPage />} />
            <Route path="*" element={<NotFoundPage />} />
          </Routes>
        </Layout>
      </ObservatoryProvider>
    </HashRouter>
  )
}

export default App
