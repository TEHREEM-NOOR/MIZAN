import { STATUS_LABEL, type ModuleStatus } from '../app/modules'

const COLORS: Record<ModuleStatus, string> = {
  implemented: 'var(--emerald)',
  'in-development': 'var(--saffron)',
  planned: 'var(--ink-muted)',
}

export default function StatusBadge({ status }: { status: ModuleStatus }) {
  return (
    <span
      style={{
        display: 'inline-block',
        padding: '2px 8px',
        fontSize: 12,
        fontWeight: 600,
        borderRadius: 999,
        color: COLORS[status],
        border: `1px solid ${COLORS[status]}`,
        whiteSpace: 'nowrap',
      }}
    >
      {STATUS_LABEL[status]}
    </span>
  )
}