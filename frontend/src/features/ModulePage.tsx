
import { useParams } from 'react-router-dom'

import { MODULES } from '../app/modules'
import StatusBadge from '../components/StatusBadge'
import PhonologyPage from './phonology/PhonologyPage'
import SyllablePage from './syllable/SyllablePage'

export default function ModulePage() {
  const { moduleId } = useParams()

  const module = MODULES.find(
    (item) => item.id === moduleId,
  )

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

  // Preserve existing placeholders for other modules.
  return (
    <>
      <h1>
        {module.number}. {module.name}
      </h1>

      <p>
        <span
          className="ar-scholar"
          lang="ar"
          style={{ fontSize: 28 }}
        >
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

