import ErrorState from '../../components/ErrorState'
import LoadingState from '../../components/LoadingState'
import RegistryBadge from '../../components/RegistryBadge'
import { useApi } from '../../hooks/useApi'
import { getModels } from '../../services/models'
import '../../components/registry.css'

export default function ModelsPanel() {
  const { state, reload } = useApi(getModels)

  return (
    <section className="panel" aria-labelledby="models-heading">
      <h2 id="models-heading">Computational models</h2>
      {state.status === 'loading' && <LoadingState message="Loading models…" />}
      {state.status === 'error' && (
        <ErrorState message={state.error.message} onRetry={reload} />
      )}
      {state.status === 'success' && (
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Model</th>
                <th>Kind</th>
                <th>Origin</th>
                <th>Status</th>
                <th>Note</th>
              </tr>
            </thead>
            <tbody>
              {state.data.map((m) => (
                <tr key={m.id}>
                  <td>{m.name}</td>
                  <td className="mono">{m.kind}</td>
                  <td>{m.external ? 'External' : 'Native'}</td>
                  <td>
                    <RegistryBadge status={m.status} />
                  </td>
                  <td>{m.status_reason ?? ''}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  )
}