import { useState, type ChangeEvent, type FormEvent } from 'react'
import { useStemResolution } from '../../hooks/useLexicon'
import type {
  EngineStemResult,
  GrammaticalAspect,
  GrammaticalGender,
  GrammaticalNumber,
  GrammaticalPerson,
  GrammaticalVoice,
  LexicalEntry,
  StemRole,
  StemSelectionRequest,
} from '../../services/lexicon'
import ArabicText from './ArabicText'
import ProvenanceView from './ProvenanceView'
import {
  OPERATION_LABEL,
  OPERATOR_LABEL,
  ROLE_LABEL,
  STEM_STATUS_LABEL,
  splitList,
} from './labels'
function ResultView({ entry, result }: { entry: LexicalEntry; result: EngineStemResult }) {
  const stem = result.selected_stem
  const op = result.operation_record
  const rankOf = new Map(entry.stems.map((s) => [s.form, s.preference_rank]))
  return (
    <section className="lx-result" aria-label="Stem resolution result">
      <h3>
        Result{' '}
        <span className={`lx-tag ${result.success ? 'lx-tag--emerald' : 'lx-tag--terracotta'}`}>
          {result.success ? 'Resolved' : 'WFG violations found'}
        </span>
      </h3>
      {stem && (
        <div className="lx-selected">
          <ArabicText text={stem.form} className="lx-lemma" />
          <p>
            {ROLE_LABEL[stem.stem_role]}{' '}
            <span className="lx-tag lx-tag--teal">{STEM_STATUS_LABEL[stem.stem_status]}</span>
            {stem.preference_rank !== null && (
              <>
                {' '}
                <span className="lx-tag lx-tag--rose">Rank {stem.preference_rank}</span>
              </>
            )}
          </p>
          <ProvenanceView provenance={stem.provenance} compact />
        </div>
      )}
      {op && (
        <div className="lx-trace">
          <h4>Operation trace</h4>
          <ol className="lx-steps">
            <li>
              <strong>{OPERATION_LABEL[op.operation_type]}</strong>{' '}
              <span className={`lx-tag ${op.is_stored ? 'lx-tag--teal' : 'lx-tag--terracotta'}`}>
                {op.is_stored ? 'Stored' : 'Computed'}
              </span>
            </li>
            <li>
              <ArabicText text={op.source_stem_form} /> {'\u2192'}{' '}
              <ArabicText text={op.output_stem_form} />
            </li>
            <li>
              Rule: <span className="lx-mono">{op.applied_rule}</span>
            </li>
          </ol>
          {op.allomorph_alternatives.length > 0 && (
            <div>
              <h4>Alternatives</h4>
              <ul className="lx-alternatives">
                {op.allomorph_alternatives.map((form) => {
                  const rank = rankOf.get(form)
                  return (
                    <li key={form}>
                      <ArabicText text={form} />
                      {rank !== undefined && rank !== null && (
                        <>
                          {' '}
                          <span className="lx-tag lx-tag--rose">rank {rank}</span>
                        </>
                      )}
                    </li>
                  )
                })}
              </ul>
            </div>
          )}
          {op.citation && <p className="lx-muted">{op.citation}</p>}
        </div>
      )}
      {result.issues.length > 0 && (
        <ul className="lx-issues">
          {result.issues.map((issue, n) => (
            <li key={n} className="lx-issue">
              {issue}
            </li>
          ))}
        </ul>
      )}
      <h4>Word-Formatives Grammar evaluation</h4>
      {result.wfg_results.length === 0 ? (
        <p className="lx-muted">No WFG rules were evaluated.</p>
      ) : (
        <ul className="lx-wfg-results">
          {result.wfg_results.map((r) => (
            <li key={r.rule_id}>
              <span className="lx-mono">{r.rule_id}</span>{' '}
              <span className="lx-tag">{OPERATOR_LABEL[r.operator]}</span>{' '}
              <span
                className={`lx-tag ${
                  r.status === 'satisfied'
                    ? 'lx-tag--emerald'
                    : r.status === 'violated'
                      ? 'lx-tag--terracotta'
                      : ''
                }`}
              >
                {r.status.replace('_', ' ')}
              </span>
              <div className="lx-muted">{r.rationale}</div>
            </li>
          ))}
        </ul>
      )}
      {result.package && (
        <details className="lx-package">
          <summary>StemPackage (hand-off contract for M7; no inflection is performed here)</summary>
          <pre className="lx-mono">{JSON.stringify(result.package, null, 2)}</pre>
        </details>
      )}
    </section>
  )
}
export default function StemResolver({ entry }: { entry: LexicalEntry }) {
  const { status, result, error, run, clear } = useStemResolution()
  const isVerbal = entry.specifiers.verbal !== null
  const isNominal = entry.specifiers.nominal !== null
  const [targetRole, setTargetRole] = useState<StemRole | ''>('')
  const [aspect, setAspect] = useState<GrammaticalAspect | ''>('')
  const [voice, setVoice] = useState<GrammaticalVoice>('active')
  const [person, setPerson] = useState<GrammaticalPerson | ''>('')
  const [number, setNumber] = useState<GrammaticalNumber | ''>('')
  const [gender, setGender] = useState<GrammaticalGender | ''>('')
  const [preferBroken, setPreferBroken] = useState(true)
  const [rank, setRank] = useState('')
  const [proclitics, setProclitics] = useState('')
  const [enclitics, setEnclitics] = useState('')
  const [allowComputed, setAllowComputed] = useState(true)
  const [strictWfg, setStrictWfg] = useState(false)
  const rankText = rank.trim()
  const rankNumber = rankText === '' ? undefined : Number(rankText)
  const rankInvalid =
    rankNumber !== undefined &&
    (!Number.isInteger(rankNumber) || rankNumber < 1 || rankNumber > 10)
  const busy = status === 'loading'
  const canRun = !rankInvalid && !busy
  function onSubmit(event: FormEvent) {
    event.preventDefault()
    if (!canRun) return
    const request: StemSelectionRequest = {
      entry_id: entry.entry_id,
      allow_computed_variant: allowComputed,
      strict_wfg: strictWfg,
      proclitics: splitList(proclitics),
      enclitics: splitList(enclitics),
      ...(targetRole ? { target_role: targetRole } : {}),
      ...(isVerbal
        ? {
            voice,
            ...(aspect ? { aspect } : {}),
            ...(person ? { person } : {}),
            ...(number ? { number } : {}),
            ...(gender ? { gender } : {}),
          }
        : {}),
      ...(isNominal
        ? {
            prefer_broken_plural: preferBroken,
            ...(rankNumber !== undefined ? { preference_rank: rankNumber } : {}),
          }
        : {}),
    }
    void run(request)
  }
  return (
    <section className="lx-surface lx-surface--lab" aria-label="Stem resolution">
      <h2>Stem resolution</h2>
      <p className="lx-muted">
        Selects a stored stem (or a computed variant) for this entry and evaluates the
        Word-Formatives Grammar. Affixation and full inflection belong to M7.
      </p>
      <form onSubmit={onSubmit}>
        <div className="lx-fields">
          <div>
            <label htmlFor="lx-role">Target stem role</label>
            <select
              id="lx-role"
              value={targetRole}
              onChange={(e: ChangeEvent<HTMLSelectElement>) =>
                setTargetRole(e.target.value as StemRole | '')
              }
            >
              <option value="">Automatic</option>
              {(Object.keys(ROLE_LABEL) as StemRole[]).map((role) => (
                <option key={role} value={role}>
                  {ROLE_LABEL[role]}
                </option>
              ))}
            </select>
          </div>
          {isVerbal && (
            <>
              <div>
                <label htmlFor="lx-aspect">Aspect</label>
                <select
                  id="lx-aspect"
                  value={aspect}
                  onChange={(e: ChangeEvent<HTMLSelectElement>) =>
                    setAspect(e.target.value as GrammaticalAspect | '')
                  }
                >
                  <option value="">Not specified</option>
                  <option value="perfective">Perfective</option>
                  <option value="imperfective">Imperfective</option>
                  <option value="imperative">Imperative</option>
                </select>
              </div>
              <div>
                <label htmlFor="lx-voice">Voice</label>
                <select
                  id="lx-voice"
                  value={voice}
                  onChange={(e: ChangeEvent<HTMLSelectElement>) =>
                    setVoice(e.target.value as GrammaticalVoice)
                  }
                >
                  <option value="active">Active</option>
                  <option value="passive">Passive</option>
                </select>
              </div>
              <div>
                <label htmlFor="lx-person">Person</label>
                <select
                  id="lx-person"
                  value={person}
                  onChange={(e: ChangeEvent<HTMLSelectElement>) =>
                    setPerson(e.target.value as GrammaticalPerson | '')
                  }
                >
                  <option value="">Not specified</option>
                  <option value="1">1st</option>
                  <option value="2">2nd</option>
                  <option value="3">3rd</option>
                </select>
              </div>
              <div>
                <label htmlFor="lx-number">Number</label>
                <select
                  id="lx-number"
                  value={number}
                  onChange={(e: ChangeEvent<HTMLSelectElement>) =>
                    setNumber(e.target.value as GrammaticalNumber | '')
                  }
                >
                  <option value="">Not specified</option>
                  <option value="singular">Singular</option>
                  <option value="dual">Dual</option>
                  <option value="plural">Plural</option>
                </select>
              </div>
              <div>
                <label htmlFor="lx-gender">Gender</label>
                <select
                  id="lx-gender"
                  value={gender}
                  onChange={(e: ChangeEvent<HTMLSelectElement>) =>
                    setGender(e.target.value as GrammaticalGender | '')
                  }
                >
                  <option value="">Not specified</option>
                  <option value="masculine">Masculine</option>
                  <option value="feminine">Feminine</option>
                </select>
              </div>
            </>
          )}
          {isNominal && (
            <div>
              <label htmlFor="lx-rank">Preference rank (1 to 10)</label>
              <input
                id="lx-rank"
                type="text"
                inputMode="numeric"
                className="lx-input"
                value={rank}
                aria-invalid={rankInvalid}
                autoComplete="off"
                onChange={(e: ChangeEvent<HTMLInputElement>) => setRank(e.target.value)}
              />
              {rankInvalid && (
                <p role="alert" className="lx-field-error">
                  Preference rank must be a whole number from 1 to 10.
                </p>
              )}
            </div>
          )}
        </div>
        <div className="lx-fields">
          <div>
            <label htmlFor="lx-proclitics">Proclitics (space or comma separated)</label>
            <input
              id="lx-proclitics"
              type="text"
              dir="rtl"
              lang="ar"
              className="lx-input lx-input--arabic"
              value={proclitics}
              autoComplete="off"
              spellCheck={false}
              onChange={(e: ChangeEvent<HTMLInputElement>) => setProclitics(e.target.value)}
            />
          </div>
          <div>
            <label htmlFor="lx-enclitics">Enclitics (space or comma separated)</label>
            <input
              id="lx-enclitics"
              type="text"
              dir="rtl"
              lang="ar"
              className="lx-input lx-input--arabic"
              value={enclitics}
              autoComplete="off"
              spellCheck={false}
              onChange={(e: ChangeEvent<HTMLInputElement>) => setEnclitics(e.target.value)}
            />
          </div>
        </div>
        {isNominal && (
          <label className="lx-check">
            <input
              type="checkbox"
              checked={preferBroken}
              onChange={(e: ChangeEvent<HTMLInputElement>) => setPreferBroken(e.target.checked)}
            />
            Prefer broken plural
          </label>
        )}
        <label className="lx-check">
          <input
            type="checkbox"
            checked={allowComputed}
            onChange={(e: ChangeEvent<HTMLInputElement>) => setAllowComputed(e.target.checked)}
          />
          Allow computed variants
        </label>
        <label className="lx-check">
          <input
            type="checkbox"
            checked={strictWfg}
            onChange={(e: ChangeEvent<HTMLInputElement>) => setStrictWfg(e.target.checked)}
          />
          Strict WFG (a violation is an error)
        </label>
        <div className="lx-actions">
          <button type="submit" className="lx-button" disabled={!canRun}>
            Resolve stem
          </button>
          <button type="button" className="lx-button lx-button--secondary" onClick={clear}>
            Clear result
          </button>
        </div>
      </form>
      {status === 'loading' && <p role="status">Resolving...</p>}
      {status === 'error' && (
        <div role="alert" className="lx-error-box">
          <p>{error}</p>
        </div>
      )}
      {status === 'success' && result && <ResultView entry={entry} result={result} />}
    </section>
  )
}