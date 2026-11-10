import { useState, type ChangeEvent, type FormEvent } from 'react'

import { useApi } from '../../hooks/useApi'
import { useGeneration, useRecognition } from '../../hooks/useRootPattern'
import {
  getMeasures,
  type AnalysisResult,
  type GenerationReport,
  type Issue,
  type LexicalVowel,
  type MeasureSummary,
} from '../../services/rootPattern'

import './RootPatternPage.css'

const STEM_LABEL: Record<string, string> = {
  perfective_active: 'Perfective active',
  perfective_passive: 'Perfective passive',
  imperfective_active: 'Imperfective active',
  imperfective_passive: 'Imperfective passive',
  imperative: 'Imperative',
}

function Tag({ children, tone }: { children: string; tone?: string }) {
  return <span className={`rp-tag${tone ? ` rp-tag--${tone}` : ''}`}>{children}</span>
}

function IssueList({ issues }: { issues: Issue[] }) {
  if (issues.length === 0) return null
  return (
    <ul className="rp-issues">
      {issues.map((issue, n) => (
        <li key={`${issue.code}-${n}`} className={`rp-issue rp-issue--${issue.severity}`}>
          <strong>{issue.code}</strong> {issue.message}
        </li>
      ))}
    </ul>
  )
}

function GenerationResults({ report }: { report: GenerationReport }) {
  return (
    <section className="rp-section" aria-label="Generated stems">
      <h2>
        Measure {report.measure_id} <Tag tone="warning">unverified</Tag>
      </h2>
      <div className="rp-table-wrap">
        <table className="rp-table">
          <thead>
            <tr>
              <th>Stem type</th>
              <th>Surface</th>
              <th>Underlying</th>
              <th>Features</th>
              <th>Explanation</th>
            </tr>
          </thead>
          <tbody>
            {report.entries.map((entry) => {
              const stem = entry.result.stem
              return (
                <tr key={entry.stem_type}>
                  <td>{STEM_LABEL[entry.stem_type]}</td>
                  {stem ? (
                    <>
                      <td className="rp-arabic" dir="rtl" lang="ar">{stem.surface}</td>
                      <td className="rp-arabic" dir="rtl" lang="ar">{stem.underlying}</td>
                    </>
                  ) : (
                    <td colSpan={2} className="rp-muted">Not generated</td>
                  )}
                  <td>
                    {Object.entries(entry.features).map(([k, v]) => (
                      <Tag key={k}>{`${k}: ${v}`}</Tag>
                    ))}
                  </td>
                  <td>
                    {stem?.operations.map((op) => (
                      <div key={op.step}>
                        <Tag tone="warning">{op.rule_id}</Tag> {op.description}
                      </div>
                    ))}
                    <IssueList issues={entry.result.issues} />
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
      <p className="rp-muted">{report.notice}</p>
    </section>
  )
}

function RecognitionResults({ result }: { result: AnalysisResult }) {
  return (
    <section className="rp-section" aria-label="Recognition result">
      <h2>Recognition</h2>
      {result.success ? (
        <>
          {result.ambiguous && (
            <p className="rp-issue rp-issue--ambiguity">
              {result.candidates.length} analyses fit this form; none is preferred.
            </p>
          )}
          <ul className="rp-list">
            {result.candidates.map((c, n) => (
              <li key={`${c.measure_id}-${c.stem_type}-${n}`}>
                <span className="rp-root" dir="rtl" lang="ar">{c.root.radicals.join(' ')}</span>{' '}
                <Tag>{`measure ${c.measure_id}`}</Tag>{' '}
                <Tag>{STEM_LABEL[c.stem_type]}</Tag> {c.explanation}
              </li>
            ))}
          </ul>
        </>
      ) : (
        <IssueList issues={result.issues} />
      )}
      {result.rejected.length > 0 && (
        <>
          <h3>Rejected candidates</h3>
          <ul className="rp-list">
            {result.rejected.map((r, n) => (
              <li key={`${r.measure_id}-${r.stem_type}-${n}`}>
                <Tag tone="warning">{r.code}</Tag> Measure {r.measure_id},{' '}
                {STEM_LABEL[r.stem_type]}: {r.message}
              </li>
            ))}
          </ul>
        </>
      )}
      <p className="rp-muted">{result.notice}</p>
    </section>
  )
}

function MeasureNotes({ measure }: { measure: MeasureSummary }) {
  return (
    <div className="rp-muted">
      <Tag>{measure.msa_status}</Tag> <Tag>{measure.variety}</Tag>{' '}
      <Tag tone="warning">{measure.verification}</Tag>
      {measure.unresolved.map((u) => (
        <p key={u}>Unresolved: {u}</p>
      ))}
    </div>
  )
}

export default function RootPatternPage() {
  const measures = useApi(getMeasures)
  const generation = useGeneration()
  const recognition = useRecognition()

  const [rootText, setRootText] = useState('')
  const [measureId, setMeasureId] = useState('II')
  const [lexical, setLexical] = useState<LexicalVowel | ''>('')
  const [acknowledged, setAcknowledged] = useState(false)
  const [formText, setFormText] = useState('')

  const radicals = Array.from(rootText.replace(/\s+/g, ''))
  const canGenerate =
    acknowledged && radicals.length >= 3 && radicals.length <= 4 && generation.status !== 'loading'
  const canAnalyze = acknowledged && formText.trim().length > 0 && recognition.status !== 'loading'

  const catalogue = measures.state.status === 'success' ? measures.state.data.measures : []
  const selected = catalogue.find((m) => m.measure_id === measureId)

  function onGenerate(event: FormEvent) {
    event.preventDefault()
    if (!canGenerate) return
    void generation.run({
      radicals,
      measure_id: measureId,
      ...(lexical ? { lexical_vowel: lexical } : {}),
      acknowledge_unverified: acknowledged,
    })
  }

  function onAnalyze(event: FormEvent) {
    event.preventDefault()
    if (!canAnalyze) return
    void recognition.run({ text: formText.trim(), acknowledge_unverified: acknowledged })
  }

  return (
    <div className="rp-page">
      <header>
        <span className="rp-eyebrow">MODULE 5 / LABORATORY</span>
        <h1>Root-and-Pattern Engine</h1>
        <p className="rp-muted">
          MSA only. Every template, vowel mapping and surface operation is unverified. Only sound
          roots are supported; weak, hamzated and geminate roots are rejected, not transformed.
        </p>
      </header>

      <section className="rp-section" aria-label="Generation input">
        <form onSubmit={onGenerate}>
          <label htmlFor="rp-root">Root (3 or 4 Arabic letters)</label>
          <input
            id="rp-root"
            type="text"
            dir="rtl"
            lang="ar"
            className="rp-input rp-input--arabic"
            value={rootText}
            autoComplete="off"
            spellCheck={false}
            onChange={(e: ChangeEvent<HTMLInputElement>) => setRootText(e.target.value)}
          />

          <div className="rp-fields">
            <div>
              <label htmlFor="rp-measure">Measure</label>
              <select
                id="rp-measure"
                value={measureId}
                onChange={(e: ChangeEvent<HTMLSelectElement>) => setMeasureId(e.target.value)}
              >
                {catalogue.map((m) => (
                  <option key={m.measure_id} value={m.measure_id} disabled={!m.generation_available}>
                    {m.measure_id}
                    {m.generation_available ? '' : ' (catalogue only)'}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label htmlFor="rp-lexical">Root-selected vowel (Measure I)</label>
              <select
                id="rp-lexical"
                value={lexical}
                onChange={(e: ChangeEvent<HTMLSelectElement>) =>
                  setLexical(e.target.value as LexicalVowel | '')
                }
              >
                <option value="">None</option>
                <option value="a">a</option>
                <option value="i">i</option>
                <option value="u">u</option>
              </select>
            </div>
          </div>

          {measures.state.status === 'loading' && <p className="rp-muted">Loading measures...</p>}
          {measures.state.status === 'error' && (
            <p role="alert">{measures.state.error.message}</p>
          )}
          {selected && <MeasureNotes measure={selected} />}

          <label className="rp-check">
            <input
              type="checkbox"
              checked={acknowledged}
              onChange={(e: ChangeEvent<HTMLInputElement>) => setAcknowledged(e.target.checked)}
            />
            I understand that all output is unverified and not source-checked
          </label>

          <div className="rp-actions">
            <button type="submit" className="rp-button" disabled={!canGenerate}>
              Generate
            </button>
            <button
              type="button"
              className="rp-button rp-button--secondary"
              onClick={() => {
                setRootText('')
                generation.clear()
              }}
            >
              Clear
            </button>
          </div>
        </form>
      </section>

      {generation.status === 'loading' && <p role="status">Generating...</p>}
      {generation.status === 'error' && (
        <div role="alert" className="rp-section rp-section--error">
          <p>{generation.error}</p>
        </div>
      )}
      {generation.status === 'success' && generation.result && (
        <GenerationResults report={generation.result} />
      )}

      <section className="rp-section" aria-label="Recognition input">
        <form onSubmit={onAnalyze}>
          <label htmlFor="rp-form">Recognise a fully vocalized stem</label>
          <input
            id="rp-form"
            type="text"
            dir="rtl"
            lang="ar"
            className="rp-input rp-input--arabic"
            value={formText}
            autoComplete="off"
            spellCheck={false}
            onChange={(e: ChangeEvent<HTMLInputElement>) => setFormText(e.target.value)}
          />
          <p className="rp-muted">
            Only the engine's own vocalized renderings are recognised. No inflection, clitics or
            unvocalized text.
          </p>
          <div className="rp-actions">
            <button type="submit" className="rp-button" disabled={!canAnalyze}>
              Analyze
            </button>
          </div>
        </form>
      </section>

      {recognition.status === 'loading' && <p role="status">Analyzing...</p>}
      {recognition.status === 'error' && (
        <div role="alert" className="rp-section rp-section--error">
          <p>{recognition.error}</p>
        </div>
      )}
      {recognition.status === 'success' && recognition.result && (
        <RecognitionResults result={recognition.result} />
      )}
    </div>
  )
}