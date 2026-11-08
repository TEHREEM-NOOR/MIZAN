import { useState, type ChangeEvent, type FormEvent } from 'react'

import { useApi } from '../../hooks/useApi'
import { useSyllableAnalysis } from '../../hooks/useSyllable'
import {
  getSyllableRules,
  type AnalysisResponse,
  type AnalyzeRequest,
  type Issue,
  type PronunciationForm,
  type RuleSummary,
  type SyllableInputKind,
} from '../../services/syllable'

import './SyllablePage.css'

const EXAMPLES: { label: string; kind: SyllableInputKind; text: string }[] = [
  { label: 'IPA: maktab', kind: 'ipa', text: 'maktab' },
  {
    label: 'Arabic: maktab',
    kind: 'arabic',
    text: '\u0645\u064e\u0643\u0652\u062a\u064e\u0628\u0652',
  },
  {
    label: 'Sound IDs: maktab',
    kind: 'sound_ids',
    text: 'msa-c-m msa-v-a_short msa-c-k msa-c-t msa-v-a_short msa-c-b',
  },
]

const STAGE_LABEL: Record<string, string> = {
  input: 'input reading',
  phonotactics: 'phonotactic validation',
  syllabification: 'syllabification',
}

function IssueList({ issues }: { issues: Issue[] }) {
  if (issues.length === 0) return null
  return (
    <ul className="syl-issues">
      {issues.map((issue, n) => (
        <li
          key={`${issue.code}-${n}`}
          className={`syl-issue syl-issue--${issue.severity}`}
        >
          <strong>{issue.code}</strong> {issue.message}
        </li>
      ))}
    </ul>
  )
}

function Tag({ children, tone }: { children: string; tone?: string }) {
  return <span className={`syl-tag${tone ? ` syl-tag--${tone}` : ''}`}>{children}</span>
}

function Results({ result }: { result: AnalysisResponse }) {
  const { stress, syllabification, weight, clusters, phonotactics } = result

  if (!result.success) {
    return (
      <section className="syl-section syl-section--error" aria-label="Analysis failed">
        <h2>Analysis stopped</h2>
        <p>
          The pipeline stopped at the{' '}
          <strong>{STAGE_LABEL[result.failed_stage ?? 'input']}</strong> stage.
          No stress was assigned.
        </p>
        <IssueList issues={syllabification.issues} />
        <p className="syl-muted">{result.notice}</p>
      </section>
    )
  }

  return (
    <>
      <section className="syl-section" aria-label="Summary">
        <h2>Result</h2>
        <p className="syl-ipa syl-ipa--big" dir="ltr">
          {stress.marked_ipa ?? result.ipa}
        </p>
        <p>
          {stress.status === 'assigned' ? (
            <>
              Stress on syllable {(stress.stressed_index ?? 0) + 1} (rule{' '}
              {stress.rule_id}).{' '}
              {stress.decided_by_inference && (
                <Tag tone="warning">depends on inference ST-06</Tag>
              )}
            </>
          ) : (
            <>
              No implemented rule assigns stress here. This is a limit of rule
              coverage, not a claim that the word has no stress.
            </>
          )}
        </p>
        <p>
          <Tag>{`form: ${result.form}`}</Tag>{' '}
          <Tag tone="warning">unverified</Tag>
        </p>
        {stress.warnings.map((w) => (
          <p key={w} className="syl-issue syl-issue--warning">
            {w}
          </p>
        ))}
        <IssueList issues={phonotactics?.issues ?? []} />
      </section>

      <section className="syl-section" aria-label="Syllables">
        <h2>Syllables</h2>
        <div className="syl-table-wrap">
          <table className="syl-table">
            <thead>
              <tr>
                <th>#</th>
                <th>IPA</th>
                <th>Onset</th>
                <th>Nucleus</th>
                <th>Coda</th>
                <th>Pattern</th>
                <th>Weight</th>
                <th>Stress</th>
              </tr>
            </thead>
            <tbody>
              {result.syllables.map((s) => (
                <tr key={s.index} className={s.stressed ? 'syl-row--stressed' : ''}>
                  <td>{s.index + 1}</td>
                  <td className="syl-ipa" dir="ltr">{s.ipa}</td>
                  <td className="syl-ipa" dir="ltr">{s.onset_ipa}</td>
                  <td className="syl-ipa" dir="ltr">{s.nucleus_ipa}</td>
                  <td className="syl-ipa" dir="ltr">{s.coda_ipa || '\u2014'}</td>
                  <td>{s.pattern}</td>
                  <td>{s.weight}</td>
                  <td>{s.stressed ? '\u02c8 stressed' : '\u2014'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="syl-section" aria-label="Why this stress">
        <h2>Why</h2>
        <ol className="syl-list">
          {stress.syllables.map((s) => (
            <li key={s.index}>
              <strong>
                Syllable {s.index + 1} ({s.pattern}, {s.weight}):
              </strong>{' '}
              {s.reason}
            </li>
          ))}
        </ol>
        <h3>Decision trace</h3>
        <ul className="syl-list">
          {stress.steps.map((s, n) => (
            <li key={`${s.rule_id}-${n}`}>
              <Tag tone={s.inference ? 'warning' : undefined}>{s.rule_id}</Tag>{' '}
              {s.message}
            </li>
          ))}
        </ul>
        {weight && (
          <>
            <h3>Weights considered</h3>
            <ul className="syl-list">
              {weight.syllables.map((w) => (
                <li key={w.index}>{w.explanation}</li>
              ))}
            </ul>
          </>
        )}
        <h3>Not implemented</h3>
        <ul className="syl-list">
          {stress.not_implemented.map((x) => (
            <li key={x}>{x}</li>
          ))}
        </ul>
      </section>

      <section className="syl-section" aria-label="Syllabification trace">
        <h2>Syllabification</h2>
        <ul className="syl-list">
          {syllabification.steps.map((s, n) => (
            <li key={`${s.rule_id}-${n}`}>
              <Tag tone={s.inference ? 'warning' : undefined}>{s.rule_id}</Tag>{' '}
              {s.message}
            </li>
          ))}
        </ul>
        {syllabification.notes.map((n) => (
          <p key={n} className="syl-muted">{n}</p>
        ))}
      </section>

      <section className="syl-section" aria-label="Consonant clusters">
        <h2>Consonant clusters</h2>
        {clusters && clusters.clusters.length > 0 ? (
          <ul className="syl-list">
            {clusters.clusters.map((c) => (
              <li key={`${c.start}-${c.end}`}>
                <span className="syl-ipa" dir="ltr">{c.ipa}</span>{' '}
                <Tag>{`${c.position} ${c.status}`}</Tag>{' '}
                <Tag>{c.rule_ids.join(', ')}</Tag>
                {c.inference && <Tag tone="warning">inference</Tag>} {c.explanation}
              </li>
            ))}
          </ul>
        ) : (
          <p className="syl-muted">No consonant clusters in this input.</p>
        )}
        {clusters?.notes.map((n) => (
          <p key={n} className="syl-muted">{n}</p>
        ))}
      </section>

      <p className="syl-muted">{result.notice}</p>
    </>
  )
}

function RulesPanel() {
  const { state, reload } = useApi(getSyllableRules)

  if (state.status === 'loading') return <p className="syl-muted">Loading rules...</p>
  if (state.status === 'error') {
    return (
      <div role="alert">
        <p>{state.error.message}</p>
        <button type="button" className="syl-button syl-button--secondary" onClick={reload}>
          Retry
        </button>
      </div>
    )
  }

  const groups = ['phonotactics', 'syllabification', 'weight', 'stress'] as const
  return (
    <div>
      <p className="syl-muted">{state.data.notice}</p>
      {groups.map((g) => (
        <div key={g}>
          <h3>{g}</h3>
          <ul className="syl-list">
            {state.data.rules
              .filter((r: RuleSummary) => r.group === g)
              .map((r: RuleSummary) => (
                <li key={r.rule_id}>
                  <Tag>{r.rule_id}</Tag>{' '}
                  <Tag tone={r.evidence_type === 'inference' ? 'warning' : undefined}>
                    {r.evidence_type}
                  </Tag>{' '}
                  <Tag tone="warning">{r.verification}</Tag>
                  {!r.implemented && <Tag>not implemented</Tag>} <strong>{r.title}</strong>
                  <div>{r.description}</div>
                  {r.locator && <div className="syl-muted">Source: {r.locator}</div>}
                  {r.source_wording && (
                    <div className="syl-muted">Wording (OCR, unverified): {r.source_wording}</div>
                  )}
                  {r.inference_reasoning && (
                    <div className="syl-muted">Reasoning: {r.inference_reasoning}</div>
                  )}
                  {r.limitations.map((l) => (
                    <div key={l} className="syl-muted">Limitation: {l}</div>
                  ))}
                </li>
              ))}
          </ul>
        </div>
      ))}
    </div>
  )
}

export default function SyllablePage() {
  const [inputKind, setInputKind] = useState<SyllableInputKind>('ipa')
  const [text, setText] = useState('')
  const [form, setForm] = useState<PronunciationForm>('full')
  const [useInference, setUseInference] = useState(true)
  const { status, result, error, run, clear } = useSyllableAnalysis()

  const hasInput = (inputKind === 'sound_ids' ? text.trim() : text).length > 0
  const canSubmit = hasInput && status !== 'loading'
  const isArabic = inputKind === 'arabic'

  function buildRequest(): AnalyzeRequest {
    const base = { form, use_inference: useInference }
    if (inputKind === 'sound_ids') {
      return { ...base, input_kind: 'sound_ids', sound_ids: text.trim().split(/\s+/) }
    }
    return { ...base, input_kind: inputKind, text }
  }

  function onSubmit(event: FormEvent) {
    event.preventDefault()
    if (!canSubmit) return
    void run(buildRequest())
  }

  function onClear() {
    setText('')
    clear()
  }

  return (
    <div className="syl-page">
      <header>
        <span className="syl-eyebrow">MODULE 3 / RESEARCH</span>
        <h1>Phonotactics, Syllable and Stress Lab</h1>
        <p className="syl-muted">
          MSA only. Source: Ryding (2005), Chapter 2. Every rule is unverified until
          checked against the book; inferences are labelled.
        </p>
      </header>

      <section className="syl-section" aria-label="Analysis input">
        <form onSubmit={onSubmit}>
          <div className="syl-fields">
            <div>
              <label htmlFor="syl-kind">Input type</label>
              <select
                id="syl-kind"
                value={inputKind}
                onChange={(e: ChangeEvent<HTMLSelectElement>) =>
                  setInputKind(e.target.value as SyllableInputKind)
                }
              >
                <option value="arabic">Fully vocalized Arabic</option>
                <option value="ipa">IPA (M3 symbols)</option>
                <option value="sound_ids">M3 sound IDs</option>
              </select>
            </div>
            <div>
              <label htmlFor="syl-form">Pronunciation form</label>
              <select
                id="syl-form"
                value={form}
                onChange={(e: ChangeEvent<HTMLSelectElement>) =>
                  setForm(e.target.value as PronunciationForm)
                }
              >
                <option value="full">Full form</option>
                <option value="pause">Pause form</option>
              </select>
            </div>
          </div>

          <label htmlFor="syl-input">Input</label>
          <input
            id="syl-input"
            type="text"
            value={text}
            dir={isArabic ? 'rtl' : 'ltr'}
            lang={isArabic ? 'ar' : undefined}
            className={isArabic ? 'syl-input syl-input--arabic' : 'syl-input'}
            autoComplete="off"
            spellCheck={false}
            onChange={(e: ChangeEvent<HTMLInputElement>) => setText(e.target.value)}
          />

          <label className="syl-check">
            <input
              type="checkbox"
              checked={useInference}
              onChange={(e: ChangeEvent<HTMLInputElement>) =>
                setUseInference(e.target.checked)
              }
            />
            Apply inference ST-06 (not stated by Ryding)
          </label>

          <div className="syl-actions">
            <button type="submit" className="syl-button" disabled={!canSubmit}>
              Analyze
            </button>
            <button type="button" className="syl-button syl-button--secondary" onClick={onClear}>
              Clear
            </button>
          </div>
        </form>

        <p className="syl-muted">
          Constructed illustrations (not examples from Ryding):{' '}
          {EXAMPLES.map((ex) => (
            <button
              key={ex.label}
              type="button"
              className="syl-chip"
              onClick={() => {
                setInputKind(ex.kind)
                setText(ex.text)
              }}
            >
              {ex.label}
            </button>
          ))}
        </p>
      </section>

      {status === 'loading' && <p role="status">Analyzing...</p>}
      {status === 'error' && (
        <div role="alert" className="syl-section syl-section--error">
          <p>{error}</p>
        </div>
      )}
      {status === 'idle' && (
        <p className="syl-muted">Enter a word and press Analyze.</p>
      )}
      {status === 'success' && result && <Results result={result} />}

      <section className="syl-section" aria-label="Rules and sources">
        <details>
          <summary>Rules and sources</summary>
          <RulesPanel />
        </details>
      </section>
    </div>
  )
}

