import { useApi } from '../../hooks/useApi'
import {
  getContrasts,
  type ContrastListResponse,
  type ContrastView,
} from '../../services/contrasts'

const fetchContrasts = () => getContrasts()

function ContrastCard({ view }: { view: ContrastView }) {
  const c = view.contrast
  return (
    <article className="phon-realization">
      <div>
        <strong>{c.contrast_id}</strong>
        <span className="phon-tag">{c.status}</span>
        <span className="phon-tag">{c.kind}</span>
      </div>
      <p dir="ltr">{`${c.sound_a_id} vs ${c.sound_b_id}`}</p>
      <p>
        {view.comparable
          ? `Differing features: ${view.differing_features.join(', ') || 'none'}`
          : 'These sounds are not comparable feature by feature.'}
      </p>
      {c.explanation && <p>{c.explanation}</p>}
      {c.examples.map((e, index) => (
        <div key={`${e.word_a}-${index}`} className="phon-contrast-example">
          <p>
            <span lang="ar" dir="rtl">
              {e.word_a}
            </span>{' '}
            <span dir="ltr">{`/${e.ipa_a}/`}</span>
            {` "${e.gloss_a}"  vs  `}
            <span lang="ar" dir="rtl">
              {e.word_b}
            </span>{' '}
            <span dir="ltr">{`/${e.ipa_b}/`}</span>
            {` "${e.gloss_b}"`}
          </p>
          <p className="phon-provenance__notes">
            {`Example: ${e.provenance.verification}. ${e.provenance.notes ?? ''}`}
          </p>
        </div>
      ))}
      <p className="phon-provenance__notes">
        {`Evidence: ${c.provenance.evidence_status}; ${c.provenance.verification}`}
      </p>
    </article>
  )
}

function Body({ data }: { data: ContrastListResponse }) {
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
      {data.contrasts.length === 0 ? (
        <p className="phon-muted">No contrast records.</p>
      ) : (
        <div className="phon-realization-list">
          {data.contrasts.map((v) => (
            <ContrastCard key={v.contrast.contrast_id} view={v} />
          ))}
        </div>
      )}
    </div>
  )
}

export default function ContrastPanel() {
  const { state, reload } = useApi(fetchContrasts)

  return (
    <section className="phon-section">
      <div className="phon-section__heading">
        <div>
          <span className="phon-eyebrow">CONTRASTS</span>
          <h2>Phonological contrasts</h2>
        </div>
      </div>
      {state.status === 'loading' && (
        <p className="phon-loading" role="status">
          Loading contrast records...
        </p>
      )}
      {state.status === 'error' && (
        <div className="phon-error" role="alert">
          <p>{state.error.message}</p>
          <button type="button" onClick={reload}>
            Retry contrasts
          </button>
        </div>
      )}
      {state.status === 'success' && <Body data={state.data} />}
    </section>
  )
}