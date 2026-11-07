import { useState } from 'react'
import { NavLink, Outlet, Link, useLocation } from 'react-router-dom'
import Logo from '../components/Logo'
import { MODULES, STATUS_LABEL } from './modules'
import './AppShell.css'

const TEXT_LAB_PATH = '/labs/text-processing'

export default function AppShell() {
  const [open, setOpen] = useState(false)
  const { pathname } = useLocation()
  const current = MODULES.find((m) => pathname === `/modules/${m.id}`)
  const title = current
    ? current.name
    : pathname === TEXT_LAB_PATH
      ? 'Arabic Text Processing Lab'
      : 'Dashboard'

  return (
    <div className="shell">
      <aside className={`sidebar ${open ? 'open' : ''}`}>
        <Link to="/" className="brand" onClick={() => setOpen(false)}>
          <Logo />
          <div>
            <div className="brand-name">MIZAN</div>
            <div className="brand-ar" lang="ar">ميزان</div>
          </div>
        </Link>

        <nav aria-label="Main navigation">
          <NavLink to="/" end className="nav-link" onClick={() => setOpen(false)}>
            <span className="nav-text">Dashboard</span>
          </NavLink>

          <div className="nav-label">Laboratories</div>
          <NavLink
            to={TEXT_LAB_PATH}
            className="nav-link"
            onClick={() => setOpen(false)}
          >
            <span className="nav-dot" style={{ background: 'var(--teal)' }} />
            <span className="nav-text">Arabic Text Processing Lab</span>
            <span className="nav-status">M2 foundation</span>
          </NavLink>

          <div className="nav-label">Modules</div>
          {MODULES.map((m) => (
            <NavLink
              key={m.id}
              to={`/modules/${m.id}`}
              className="nav-link"
              onClick={() => setOpen(false)}
            >
              <span className="nav-dot" style={{ background: `var(${m.accent})` }} />
              <span className="nav-text">
                {m.number}. {m.name}
              </span>
              <span className="nav-status">{STATUS_LABEL[m.status]}</span>
            </NavLink>
          ))}
        </nav>
      </aside>

      <div className={`backdrop ${open ? 'open' : ''}`} onClick={() => setOpen(false)} />

      <div className="main-column">
        <header className="header">
          <button
            className="menu-button"
            onClick={() => setOpen(true)}
            aria-label="Open navigation"
          >
            Menu
          </button>
          <div className="header-title">{title}</div>
          <div className="header-tagline">
            Understanding Arabic Through Linguistic Structure and Computation
          </div>
        </header>
        <main className="content">
          <Outlet />
        </main>
      </div>
    </div>
  )
}