import type { CSSProperties } from 'react'
import { Link } from 'react-router-dom'
import { MODULES } from '../../app/modules'
import BackendStatus from '../../components/BackendStatus'
import StatusBadge from '../../components/StatusBadge'
import EnginesPanel from './EnginesPanel'
import ModelsPanel from './ModelsPanel'
import ProfilesPanel from './ProfilesPanel'
import './DashboardPage.css'

export default function DashboardPage() {
  const count = (s: string) => MODULES.filter((m) => m.status === s).length

  return (
    <>
      <h1>MIZAN Workbench</h1>
      <p className="dash-intro">
        A research and learning workbench for Arabic linguistics and
        computational morphology. This is an early foundation: the modules
        below are planned, and none has a working engine yet.
      </p>

      <BackendStatus />

      <section className="panel" aria-labelledby="summary-heading">
        <h2 id="summary-heading">Module status</h2>
        <div className="summary">
          <div className="summary-item">
            <strong>{count('implemented')}</strong>
            <span>Implemented</span>
          </div>
          <div className="summary-item">
            <strong>{count('in-development')}</strong>
            <span>In development</span>
          </div>
          <div className="summary-item">
            <strong>{count('planned')}</strong>
            <span>Planned</span>
          </div>
        </div>
      </section>

      <div className="module-grid">
        {MODULES.map((m) => (
          <Link
            key={m.id}
            to={`/modules/${m.id}`}
            className="module-card"
            style={{ '--card-accent': `var(${m.accent})` } as CSSProperties}
          >
            <div className="card-top">
              <span className="card-number">{m.number}</span>
              <StatusBadge status={m.status} />
            </div>
            <h3 className="card-title">{m.name}</h3>
            <div className="card-arabic ar-scholar" lang="ar">
              {m.arabic}
            </div>
            <p className="card-desc">{m.description}</p>
          </Link>
        ))}
      </div>

      <h2 className="section-title">Registries (live from the backend)</h2>
      <ProfilesPanel />
      <ModelsPanel />
      <EnginesPanel />
    </>
  )
}