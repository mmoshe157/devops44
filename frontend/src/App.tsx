import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import Tasks from './pages/Tasks'
import Workflows from './pages/Workflows'
import Health from './pages/Health'
import Snapshots from './pages/Snapshots'
import History from './pages/History'
import Patterns from './pages/Patterns'
import Settings from './pages/Settings'

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Dashboard />} />
          <Route path="tasks" element={<Tasks />} />
          <Route path="workflows" element={<Workflows />} />
          <Route path="health" element={<Health />} />
          <Route path="snapshots" element={<Snapshots />} />
          <Route path="history" element={<History />} />
          <Route path="patterns" element={<Patterns />} />
          <Route path="settings" element={<Settings />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}

export default App
