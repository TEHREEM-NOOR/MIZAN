import { useParams } from 'react-router-dom'

import { MODULES } from '../app/modules'
import StatusBadge from '../components/StatusBadge'
import LexiconPage from './lexicon/LexiconPage'
import PhonologyPage from './phonology/PhonologyPage'
import RootPatternPage from './root-pattern/RootPatternPage'
import SyllablePage from './syllable/SyllablePage'

export default function ModulePage() {
  const { moduleId } = useParams()

  const module = MODULES.find((item) => item.id === moduleId)

  if (!module) {
    return (
      <>
        <h1>Module not found</h1>
        <p>There is no module with that address.</p>
      </>
    )
  }

  // M3: Phonetics and Phonology Lab.
  if (moduleId === 'phonology') {
    return <PhonologyPage />
  }

  // M4: Phonotactics, Syllable and Stress Lab.
  if (moduleId === 'syllable') {
    return <SyllablePage />
  }

  // M5: Root-and-Pattern Engine.
  if (moduleId === 'roots') {
    return <RootPatternPage />
  }

  // M6: Lexical Morphology Lab.
  if (moduleId === 'lexicon') {
    return <LexiconPage />
  }

  // Preserve existing placeholders for other modules.
  return (
    <>
      <h1>
        {module.number}. {module.name}
      </h1>

      <p>
        <span className="ar-scholar" lang="ar" style={{ fontSize: 28 }}>
          {module.arabic}
        </span>
      </p>

      <p>
        <StatusBadge status={module.status} />
      </p>

      <p>{module.description}</p>

      <p>This module has not been built yet. No functionality exists here.</p>
    </>
  )
}