import ErrorState from '../../components/ErrorState'
import LoadingState from '../../components/LoadingState'
import RegistryBadge from '../../components/RegistryBadge'
import { useApi } from '../../hooks/useApi'
import { getEngines } from '../../services/engines'
import '../../components/registry.css'

export default function EnginesPanel() {
  const { state, reload } = useApi(getEngines)

  return (
    <section className="panel" aria-labelledby="engines-heading">
      <h2 id="engines-heading">Native engines</h2>
      {state.status === 'loading' && <LoadingState message="Loading engines…" />}
      {state.status === 'error' && (
        <ErrorState message={state.error.message} onRetry={reload} />
      )}
      {state.status === 'success' && (
        <ul className="plain-list">
          {state.data.map((e) => (
            <li key={e.id}>
              <span>
                {e.name}
                <br />
                <small>{e.description}</small>
              </span>
              <RegistryBadge status={e.status} />
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}