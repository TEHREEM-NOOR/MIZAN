import { useApi } from '../../hooks/useApi'
import {
  getConcepts,
  type Concept,
  type ConceptListResponse,
} from '../../services/knowledge'

const fetchConcepts = () => getConcepts()

function ConceptCard({ concept }: { concept: Concept }) {
  return (
    <article className="phon-realization">
      <div>
        <h3>{concept.term}</h3>
        {concept.arabic_term && (
          <span className="phon-grapheme" lang="ar" dir="rtl">
            {concept.arabic_term}
          </span>
        )}
      </div>
      <p>{concept.definition}</p>
      {concept.explanation && <p>{concept.explanation}</p>}
      {concept.limitations && <p>{`Limitations: ${concept.limitations}`}</p>}
      {concept.example_sound_ids.length > 0 && (
        <p>{`Example sounds: ${concept.example_sound_ids.join(', ')}`}</p>
      )}
      {concept.related.length > 0 && (
        <p>{`Related: ${concept.related.join(', ')}`}</p>
      )}
      <p className="phon-provenance__notes">
        {`Evidence: ${concept.provenance.evidence_status}; ${concept.provenance.verification}`}
      </p>
    </article>
  )
}

function Body({ data }: { data: ConceptListResponse }) {
  return (
    <div>
      <p className="phon-muted">{data.notice}</p>
      <div className="phon-realization-list">
        {data.concepts.map((c) => (
          <ConceptCard key={c.concept_id} concept={c} />
        ))}
      </div>
    </div>
  )
}

export default function ConceptPanel() {
  const { state, reload } = useApi(fetchConcepts)

  return (
    <section className="phon-section">
      <div className="phon-section__heading">
        <div>
          <span className="phon-eyebrow">KNOWLEDGE BASE</span>
          <h2>Linguistic concepts</h2>
        </div>
      </div>
      {state.status === 'loading' && (
        <p className="phon-loading" role="status">
          Loading concepts...
        </p>
      )}
      {state.status === 'error' && (
        <div className="phon-error" role="alert">
          <p>{state.error.message}</p>
          <button type="button" onClick={reload}>
            Retry concepts
          </button>
        </div>
      )}
      {state.status === 'success' && <Body data={state.data} />}
    </section>
  )
}