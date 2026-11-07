import { Route, Routes } from 'react-router-dom'
import AppShell from './app/AppShell'
import DashboardPage from './features/dashboard/DashboardPage'
import ModulePage from './features/ModulePage'
import TextProcessingPage from './features/text-processing/TextProcessingPage'

export default function App() {
  return (
    <Routes>
      <Route element={<AppShell />}>
        <Route index element={<DashboardPage />} />
        <Route path="modules/:moduleId" element={<ModulePage />} />
        <Route path="labs/text-processing" element={<TextProcessingPage />} />
        <Route path="*" element={<h1>Page not found</h1>} />
      </Route>
    </Routes>
  )
}