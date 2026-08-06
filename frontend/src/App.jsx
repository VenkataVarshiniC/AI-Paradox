import Nav from './components/Nav.jsx'
import ThesisSection from './sections/ThesisSection.jsx'
import DriversSection from './sections/DriversSection.jsx'
import ModelLabSection from './sections/ModelLabSection.jsx'
import CausalSection from './sections/CausalSection.jsx'
import SimulatorSection from './sections/SimulatorSection.jsx'
import DeepDiveSection from './sections/DeepDiveSection.jsx'
import ExplorerSection from './sections/ExplorerSection.jsx'
import Footer from './components/Footer.jsx'

export default function App() {
  return (
    <>
      <Nav />
      <ThesisSection />
      <DriversSection />
      <ModelLabSection />
      <CausalSection />
      <SimulatorSection />
      <DeepDiveSection />
      <ExplorerSection />
      <Footer />
    </>
  )
}
