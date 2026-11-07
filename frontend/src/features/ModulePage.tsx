import { useParams } from 'react-router-dom'
import { MODULES } from '../app/modules'
import StatusBadge from '../components/StatusBadge'

export default function ModulePage() {
  const { moduleId } = useParams()
  const module = MODULES.find((m) => m.id === moduleId)

  if (!module) {
    return (
      <>
        <h1>Module not found</h1>
        <p>There is no module with that address.</p>
      </>
    )
  }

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