import { useApi } from '../../hooks/useApi'
import {
  getAllophones,
  type AllophoneListResponse,
  type AllophoneRecord,
} from '../../services/allophones'

const fetchAllophones = () => getAllophones()

function RecordCard({ record }: { record: AllophoneRecord }) {
  return (
    <article className="phon-realization">
      <div>
        <strong>{record.allophone_id}</strong>
        <span className="phon-tag">{record.status}</span>
        <span className="phon-tag">{record.kind}</span>
      </div>
      <p dir="ltr">
        {record.phonetic
          ? `Phoneme ${record.phoneme_id} \u2192 [${record.phonetic}]`
          : `Phoneme ${record.phoneme_id} (nothing modeled)`}
      </p>
      {record.condition && <p>Condition: {record.condition}</p>}
      {record.explanation && <p>{record.explanation}</p>}
      <p className="phon-provenance__notes">
        Evidence: {record.provenance.evidence_status};{' '}
        {record.provenance.verification}
      </p>
      {record.provenance.notes && (
        <p className="phon-provenance__notes">{record.provenance.notes}</p>
      )}
    </article>
  )
}

function Body({ data }: { data: AllophoneListResponse }) {
  return (
    <div>
      <p className="phon-muted">{data.notice}</p>
      <dl>
        {data.statuses.map((s) => (
          <div key={s.status}>
            <dt>{s.label}</dt>
            <dd>{s.description}</dd>
          </div>
        ))}
      </dl>
      {data.allophones.length === 0 ? (
        <p className="phon-muted">No allophone records.</p>
      ) : (
        <div className="phon-realization-list">
          {data.allophones.map((r) => (
            <RecordCard key={r.allophone_id} record={r} />
          ))}
        </div>
      )}
    </div>
  )
}

export default function AllophonePanel() {
  const { state, reload } = useApi(fetchAllophones)

  return (
    <section className="phon-section">
      <div className="phon-section__heading">
        <div>
          <span className="phon-eyebrow">PHONEMES AND REALIZATIONS</span>
          <h2>Phonemes and allophones</h2>
        </div>
      </div>
      {state.status === 'loading' && (
        <p className="phon-loading" role="status">
          Loading allophone records...
        </p>
      )}
      {state.status === 'error' && (
        <div className="phon-error" role="alert">
          <p>{state.error.message}</p>
          <button type="button" onClick={reload}>
            Retry allophones
          </button>
        </div>
      )}
      {state.status === 'success' && <Body data={state.data} />}
    </section>
  )
}