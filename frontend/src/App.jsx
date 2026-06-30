import { Routes, Route } from 'react-router-dom'
import Shell from './components/Shell.jsx'
import Overview from './pages/Overview.jsx'
import Drivers from './pages/Drivers.jsx'
import Simulator from './pages/Simulator.jsx'
import Explorer from './pages/Explorer.jsx'

export default function App() {
  return (
    <Shell>
      <Routes>
        <Route path="/" element={<Overview />} />
        <Route path="/drivers" element={<Drivers />} />
        <Route path="/simulator" element={<Simulator />} />
        <Route path="/explorer" element={<Explorer />} />
      </Routes>
    </Shell>
  )
}
