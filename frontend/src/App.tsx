import { useEffect, useState } from 'react'

type Health = { status: string; application: string; version: string }

const API = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8010'

export default function App() {
  const [health, setHealth] = useState<Health | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetch(`${API}/api/v1/health`)
      .then((r) => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`)
        return r.json()
      })
      .then(setHealth)
      .catch((e: Error) => setError(e.message))
  }, [])

  return (
    <main style={{ fontFamily: 'sans-serif', padding: 32 }}>
      <h1>MIZAN — ميزان</h1>
      <p>Frontend toolchain check (temporary page).</p>
      {health && (
        <p>
          Backend: {health.status} ({health.application} {health.version})
        </p>
      )}
      {error && <p>Backend unreachable: {error}</p>}
      {!health && !error && <p>Contacting backend…</p>}
    </main>
  )
}