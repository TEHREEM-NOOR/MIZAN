import { useState, type FormEvent } from 'react'

import { useApi } from '../../hooks/useApi'
import { useTextProcessing } from '../../hooks/useTextProcessing'
import {
  getPolicies,
  type ProfileId,
  type TextProcessResponse,
} from '../../services/textProcessing'
import CharacterInspector from './CharacterInspector'
import NormalizationPanel from './NormalizationPanel'
import OrthographyPanel from './OrthographyPanel'
import TokenizationPanel from './TokenizationPanel'
import './TextProcessingPage.css'

const MAX_LENGTH = 1000
const DEFAULT_POLICY = 'none'

// Written with \u escapes so the exact code points are certain.
const EXAMPLES: { label: string; text: string }[] = [
  {
    label: 'Sentence',
    text: '\u0643\u064e\u062a\u064e\u0628\u064e \u0627\u0644\u0637\u0651\u064e\u0627\u0644\u0650\u0628\u064f \u0627\u0644\u062f\u0651\u064e\u0631\u0652\u0633\u064e.',
  },
  {
    label: 'Attached forms',
    text: '\u0648\u064e\u0627\u0644\u0652\u0643\u0650\u062a\u064e\u0627\u0628\u064f',
  },
  {
    label: 'Bismillah',
    text: '\u0628\u0650\u0633\u0652\u0645\u0650 \u0627\u0644\u0644\u0651\u064e\u0647\u0650',
  },
  {
    label: 'Superscript alef',
    text: '\u0627\u0644\u0631\u064e\u0651\u062d\u0652\u0645\u064e\u0670\u0646\u0650',
  },
  { label: 'Hamza', text: '\u0623\u064e\u0643\u064e\u0644\u064e' },
  {
    label: 'Punctuation',
    text: '\u0643\u0650\u062a\u064e\u0627\u0628\u060c \u0642\u064e\u0644\u064e\u0645\u064c.',
  },
  { label: 'Mixed script', text: 'Arabic \u0643\u0650\u062a\u064e\u0627\u0628' },
  {
    label: 'Quranic sign',
    text: '\u06de \u0648\u064e\u0627\u0644\u0652\u0643\u0650\u062a\u064e\u0627\u0628\u064f',
  },
]

function Results({ data }: { data: TextProcessResponse }) {
  const m = data.metadata
  return (
    <div className="tp-results">
      <section className="tp-section" aria-labelledby="tp-summary-title">
        <h2 id="tp-summary-title">Summary</h2>
        <p className="ar-scholar tp-original" lang="ar" dir="rtl">
          {data.original_text}
        </p>
        <p className="tp-note">
          {m.character_count} characters, {m.token_count} tokens. Profile:{' '}
          {data.profile}. Normalization policy: {data.normalization_policy}.
          Morphological analysis performed:{' '}
          {m.morphological_analysis_performed ? 'yes' : 'no'}.
        </p>
        <p className="tp-note">{m.profile_note}</p>
        {data.warnings.length > 0 && (
          <ul className="tp-warnings" aria-label="Warnings">
            {data.warnings.map((w) => (
              <li key={w}>{w}</li>
            ))}
          </ul>
        )}
      </section>

      <NormalizationPanel normalization={data.normalization} />
      <TokenizationPanel tokens={data.tokens} />
      <OrthographyPanel
        orthography={data.orthography}
        summary={data.orthography_summary}
      />
      <CharacterInspector characters={data.characters} />
    </div>
  )
}

export default function TextProcessingPage() {
  const policiesApi = useApi(getPolicies)
  const { state, run, reset } = useTextProcessing()
  const [text, setText] = useState('')
  const [profile, setProfile] = useState<ProfileId>('msa')
  const [policy, setPolicy] = useState(DEFAULT_POLICY)

  const policyList =
    policiesApi.state.status === 'success' ? policiesApi.state.data.policies : []

  const allowedFor = (p: ProfileId) =>
    policyList.filter((d) =>
      p === 'quranic' ? d.suitable_for_quranic : d.suitable_for_msa,
    )
  const allowed = allowedFor(profile)
  const selectedInfo = allowed.find((d) => d.policy === policy)

  function changeProfile(next: ProfileId) {
    setProfile(next)
    // A policy the new profile rejects falls back to the default "none".
    if (policy !== DEFAULT_POLICY && !allowedFor(next).some((d) => d.policy === policy)) {
      setPolicy(DEFAULT_POLICY)
    }
  }

  function submit(event: FormEvent) {
    event.preventDefault()
    // The text is sent exactly as typed: no trimming, no normalization.
    void run({ text, profile, normalization_policy: policy })
  }

  const loading = state.status === 'loading'

  return (
    <div className="tp-page">
      <h1>Arabic Text Processing Lab</h1>
      <p className="tp-note">
        Inspect the Unicode and orthographic structure of Arabic text, see its
        written tokens and compare explicit normalization policies. The input
        is never changed unless you choose a policy. This lab does not perform
        morphological analysis.
      </p>

      <form className="tp-form" onSubmit={submit}>
        <label htmlFor="tp-text">Arabic text</label>
        <textarea
          id="tp-text"
          className="ar-scholar tp-textarea"
          lang="ar"
          dir="rtl"
          rows={4}
          spellCheck={false}
          value={text}
          onChange={(e) => setText(e.target.value)}
        />
        <div className="tp-counter" aria-live="off">
          {text.length} / {MAX_LENGTH}
        </div>

        <div className="tp-examples" role="group" aria-label="Examples">
          <span>Examples:</span>
          {EXAMPLES.map((ex) => (
            <button
              key={ex.label}
              type="button"
              className="tp-button tp-button-small"
              onClick={() => setText(ex.text)}
            >
              {ex.label}
            </button>
          ))}
        </div>

        <div className="tp-controls">
          <div>
            <label htmlFor="tp-profile">Profile</label>
            <select
              id="tp-profile"
              value={profile}
              onChange={(e) => changeProfile(e.target.value as ProfileId)}
            >
              <option value="msa">Modern Standard Arabic</option>
              <option value="quranic">Quranic Arabic</option>
            </select>
          </div>
          <div>
            <label htmlFor="tp-policy">Normalization</label>
            <select
              id="tp-policy"
              value={policy}
              onChange={(e) => setPolicy(e.target.value)}
            >
              {allowed.length === 0 ? (
                <option value={DEFAULT_POLICY}>none (default)</option>
              ) : (
                allowed.map((d) => (
                  <option key={d.policy} value={d.policy}>
                    {d.policy === DEFAULT_POLICY ? 'none (default)' : d.policy}
                  </option>
                ))
              )}
            </select>
          </div>
        </div>

        {policiesApi.state.status === 'error' && (
          <p className="tp-note" role="status">
            Could not load the policy list ({policiesApi.state.error.message}).
            Only "none" is available.
          </p>
        )}
        {selectedInfo && (
          <p className="tp-note">
            {selectedInfo.description} Limitations: {selectedInfo.limitations}
          </p>
        )}
        {profile === 'quranic' && (
          <p className="tp-note">
            The Quranic profile allows only Unicode-safe policies, because
            removing or merging marks can destroy information in Quranic text.
          </p>
        )}

        <div className="tp-actions">
          <button type="submit" className="tp-button" disabled={loading}>
            {loading ? 'Processing...' : 'Process'}
          </button>
          <button
            type="button"
            className="tp-button tp-button-secondary"
            onClick={() => {
              setText('')
              reset()
            }}
          >
            Clear
          </button>
        </div>
      </form>

      {loading && <p role="status">Processing...</p>}

      {state.status === 'error' && (
        <div className="tp-error" role="alert">
          <strong>{state.message}</strong>
          {state.details.length > 0 && (
            <ul>
              {state.details.map((d) => (
                <li key={d}>{d}</li>
              ))}
            </ul>
          )}
        </div>
      )}

      {state.status === 'success' && <Results data={state.data} />}
    </div>
  )
}