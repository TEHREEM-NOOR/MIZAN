import './registry.css'

const TONES: Record<string, string> = {
  available: 'var(--emerald)',
  in_development: 'var(--saffron)',
  planned: 'var(--ink-muted)',
  not_started: 'var(--ink-muted)',
  disabled: 'var(--ink-muted)',
  unavailable: 'var(--terracotta)',
  error: 'var(--terracotta)',
}

function label(status: string): string {
  const text = status.replace(/_/g, ' ')
  return text.charAt(0).toUpperCase() + text.slice(1)
}

export default function RegistryBadge({ status }: { status: string }) {
  return (
    <span className="pill" style={{ color: TONES[status] ?? 'var(--ink-muted)' }}>
      {label(status)}
    </span>
  )
}