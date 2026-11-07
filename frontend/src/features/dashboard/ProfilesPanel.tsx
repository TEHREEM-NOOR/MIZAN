import ErrorState from '../../components/ErrorState'
import LoadingState from '../../components/LoadingState'
import RegistryBadge from '../../components/RegistryBadge'
import { useApi } from '../../hooks/useApi'
import { getProfiles } from '../../services/profiles'
import '../../components/registry.css'

export default function ProfilesPanel() {
  const { state, reload } = useApi(getProfiles)

  return (
    <section className="panel" aria-labelledby="profiles-heading">
      <h2 id="profiles-heading">Linguistic profiles</h2>
      {state.status === 'loading' && <LoadingState message="Loading profiles…" />}
      {state.status === 'error' && (
        <ErrorState message={state.error.message} onRetry={reload} />
      )}
      {state.status === 'success' && (
        <div className="profile-grid">
          {state.data.map((p) => (
            <article key={p.id} className="profile">
              <div className="profile-head">
                <div>
                  <h3>{p.name}</h3>
                  <div className="profile-ar ar-scholar" lang="ar">
                    {p.arabic_name}
                  </div>
                </div>
                <RegistryBadge status={p.status} />
              </div>
              <p>{p.description}</p>
              <ul className="plain-list">
                {p.resources.map((r) => (
                  <li key={r.name}>
                    <span>{r.name}</span>
                    <RegistryBadge status={r.status} />
                  </li>
                ))}
              </ul>
              <ul className="bullet-list">
                {p.limitations.map((l) => (
                  <li key={l}>{l}</li>
                ))}
              </ul>
            </article>
          ))}
        </div>
      )}
    </section>
  )
}