import { useApi } from '../hooks/useApi'
import { getHealth } from '../services/health'
import LoadingState from './LoadingState'
import ErrorState from './ErrorState'

export default function BackendStatus() {
  const { state, reload } = useApi(getHealth)

  return (
    <section className="panel" aria-labelledby="backend-heading">
      <h2 id="backend-heading">Backend</h2>
      {state.status === 'loading' && <LoadingState message="Contacting backend…" />}
      {state.status === 'error' && (
        <ErrorState message={state.error.message} onRetry={reload} />
      )}
      {state.status === 'success' && (
        <p>
          <strong
            style={{
              color:
                state.data.status === 'healthy'
                  ? 'var(--emerald)'
                  : 'var(--terracotta)',
            }}
          >
            {state.data.status}
          </strong>
          {' · '}
          <span className="mono">
            {state.data.application} {state.data.version}
          </span>
          {' · Database: '}
          <span className="mono">{state.data.database}</span>
        </p>
      )}
    </section>
  )
}