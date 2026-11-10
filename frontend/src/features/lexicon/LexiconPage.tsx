import { useState, type ChangeEvent } from 'react'
import ErrorState from '../../components/ErrorState'
import LoadingState from '../../components/LoadingState'
import { useApi } from '../../hooks/useApi'
import {
  getEntries,
  type PartOfSpeech,
  type StemCategory,
} from '../../services/lexicon'
import ArabicText from './ArabicText'
import EntryDetail from './EntryDetail'
import StemResolver from './StemResolver'
import WfgRulesPanel from './WfgRulesPanel'
import { CATEGORY_SHORT, POS_LABEL } from './labels'
import './LexiconPage.css'
export default function LexiconPage() {
  const entries = useApi(getEntries)
  const [query, setQuery] = useState('')
  const [pos, setPos] = useState<PartOfSpeech | ''>('')
  const [category, setCategory] = useState<StemCategory | ''>('')
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const all = entries.state.status === 'success' ? entries.state.data : []
  const needle = query.trim().toLowerCase()
  const visible = all.filter((entry) => {
    if (pos && entry.pos !== pos) return false
    if (category && entry.stem_category !== category) return false
    if (!needle) return true
    return [entry.lemma, entry.unvocalized_lemma, entry.gloss ?? '', entry.entry_id].some(
      (field) => field.toLowerCase().includes(needle),
    )
  })
  const selected = all.find((entry) => entry.entry_id === selectedId) ?? null
  return (
    <div className="lx-page">
      <header>
        <span className="lx-eyebrow">MODULE 6 / LABORATORY</span>
        <h1>
          Lexical Morphology Lab{' '}
          <ArabicText text={'\u0627\u0644\u0645\u0639\u062C\u0645'} className="lx-title-ar" />
        </h1>
        <p className="lx-muted">
          Modern Standard Arabic. Lexical entries, stored stems and stem selection. Root-and-pattern
          derivation belongs to M5; affixation, clitics and inflection belong to M7. Teacher
          verification of the reference data is pending.
        </p>
      </header>
      <div className="lx-layout">
        <section className="lx-surface lx-browser" aria-label="Lexicon browser">
          <h2>Lexicon</h2>
          <div className="lx-filters">
            <label htmlFor="lx-search">Search lexicon</label>
            <input
              id="lx-search"
              type="search"
              className="lx-input"
              value={query}
              autoComplete="off"
              placeholder="Lemma, gloss or entry id"
              onChange={(e: ChangeEvent<HTMLInputElement>) => setQuery(e.target.value)}
            />
            <div className="lx-fields">
              <div>
                <label htmlFor="lx-pos">Part of speech</label>
                <select
                  id="lx-pos"
                  value={pos}
                  onChange={(e: ChangeEvent<HTMLSelectElement>) =>
                    setPos(e.target.value as PartOfSpeech | '')
                  }
                >
                  <option value="">All</option>
                  {(Object.keys(POS_LABEL) as PartOfSpeech[]).map((p) => (
                    <option key={p} value={p}>
                      {POS_LABEL[p]}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label htmlFor="lx-category">Stem category</label>
                <select
                  id="lx-category"
                  value={category}
                  onChange={(e: ChangeEvent<HTMLSelectElement>) =>
                    setCategory(e.target.value as StemCategory | '')
                  }
                >
                  <option value="">All</option>
                  <option value="type_1">Type 1</option>
                  <option value="type_2">Type 2</option>
                </select>
              </div>
            </div>
          </div>
          {entries.state.status === 'loading' && <LoadingState message="Loading lexical entries..." />}
          {entries.state.status === 'error' && (
            <ErrorState message={entries.state.error.message} onRetry={entries.reload} />
          )}
          {entries.state.status === 'success' && (
            <>
              <p className="lx-muted" role="status">
                {visible.length} of {all.length} entries
              </p>
              {visible.length === 0 ? (
                <p className="lx-empty">No lexical entries match the current search and filters.</p>
              ) : (
                <ul className="lx-list">
                  {visible.map((entry) => (
                    <li key={entry.entry_id}>
                      <button
                        type="button"
                        className={`lx-list-item${entry.entry_id === selectedId ? ' is-active' : ''}`}
                        aria-pressed={entry.entry_id === selectedId}
                        onClick={() => setSelectedId(entry.entry_id)}
                      >
                        <ArabicText text={entry.lemma} className="lx-list-lemma" />
                        <span className="lx-list-gloss">{entry.gloss ?? 'no gloss'}</span>
                        <span className="lx-list-tags">
                          <span className="lx-tag">{POS_LABEL[entry.pos]}</span>
                          <span
                            className={`lx-tag ${
                              entry.stem_category === 'type_2' ? 'lx-tag--rose' : 'lx-tag--jade'
                            }`}
                          >
                            {CATEGORY_SHORT[entry.stem_category]}
                          </span>
                        </span>
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </>
          )}
        </section>
        <div className="lx-main">
          {selected ? (
            <>
              <EntryDetail entry={selected} entries={all} onSelect={setSelectedId} />
              <StemResolver key={selected.entry_id} entry={selected} />
            </>
          ) : (
            <section className="lx-surface lx-surface--manuscript">
              <p className="lx-muted">Select a lexical entry to see its stems and resolve a stem.</p>
            </section>
          )}
          <WfgRulesPanel />
        </div>
      </div>
    </div>
  )
}