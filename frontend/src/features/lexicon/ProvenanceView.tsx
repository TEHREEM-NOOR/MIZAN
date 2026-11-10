import type { Provenance } from '../../services/lexicon'
import { EVIDENCE_LABEL } from './labels'
interface Props {
  provenance: Provenance
  compact?: boolean
}
export default function ProvenanceView({ provenance, compact = false }: Props) {
  const checked = provenance.verification === 'source_checked'
  return (
    <div className="lx-prov">
      <span className="lx-tag lx-tag--lapis">{EVIDENCE_LABEL[provenance.evidence_status]}</span>{' '}
      <span className={`lx-tag ${checked ? 'lx-tag--emerald' : 'lx-tag--terracotta'}`}>
        {checked ? 'Source checked' : 'Unverified'}
      </span>
      {!compact && provenance.sources.length > 0 && (
        <ul className="lx-sources">
          {provenance.sources.map((s, n) => (
            <li key={`${s.title}-${n}`}>
              {s.author ? `${s.author}${s.year ? ` (${s.year})` : ''}. ` : ''}
              <cite>{s.title}</cite>
              {s.locator ? `, ${s.locator}` : ''}
              {s.identifier ? ` [${s.identifier}]` : ''}
            </li>
          ))}
        </ul>
      )}
      {!compact && provenance.notes && <p className="lx-muted">{provenance.notes}</p>}
    </div>
  )
}