import { useState, type ChangeEvent, type FormEvent } from 'react'

import { usePhonology } from '../../hooks/usePhonology'
import type {
  ComparisonResponse,
  FeatureDefinition,
  Manner,
  Place,
  ProfileId,
  Provenance,
  Sound,
  SoundKind,
  Voicing,
  VowelLength,
  VowelQuality,
} from '../../services/phonology'
import AllophonePanel from './AllophonePanel'
import ContrastPanel from './ContrastPanel'
import ConceptPanel from './ConceptPanel'

import './PhonologyPage.css'
const PLACES: Place[] = [
  'bilabial', 'labiodental', 'dental', 'alveolar', 'postalveolar',
  'palatal', 'velar', 'labiovelar', 'uvular', 'pharyngeal', 'glottal',
]
const MANNERS: Manner[] = [
  'stop', 'fricative', 'affricate', 'nasal', 'trill', 'lateral', 'approximant',
]

// Combining marks (short-vowel diacritics) are shown on a dotted circle.
function displayGrapheme(g: string): string {
  return /\p{Mn}/u.test(g) ? '\u25cc' + g : g
}

function graphemeText(sound: Sound): string {
  return sound.graphemes.length > 0
    ? sound.graphemes.map(displayGrapheme).join('\u060c ')
    : '\u2014'
}

function cardTags(sound: Sound): string[] {
  if (sound.kind === 'vowel') {
    const f = sound.features
    return [f.quality, f.length, f.height, f.backness]
  }
  const f = sound.features
  return [f.place, f.manner, f.voicing]
}

function featureRows(sound: Sound): [string, string][] {
  if (sound.kind === 'vowel') {
    const f = sound.features
    return [
      ['Quality', f.quality],
      ['Length', f.length],
      ['Height', f.height],
      ['Backness', f.backness],
    ]
  }
  const f = sound.features
  return [
    ['Place', f.place],
    ['Manner', f.manner],
    ['Voicing', f.voicing],
    ['Pharyngealized', f.pharyngealized ? 'Yes' : 'No'],
  ]
}

function ProvenancePanel({ provenance }: { provenance: Provenance }) {
  return (
    <div className="phon-provenance">
      <div className="phon-provenance__badges">
        <span className="phon-tag">Evidence: {provenance.evidence_status}</span>
        <span className="phon-tag phon-tag--warning">
          {provenance.verification}
        </span>
      </div>
      {provenance.notes && (
        <p className="phon-provenance__notes">{provenance.notes}</p>
      )}
    </div>
  )
}

function FeatureDefinitions({ features }: { features: FeatureDefinition[] }) {
  return (
    <section className="phon-section">
      <div className="phon-section__heading">
        <div>
          <span className="phon-eyebrow">REFERENCE</span>
          <h2>Feature definitions</h2>
        </div>
      </div>
      {features.length === 0 ? (
        <p className="phon-muted">No feature definitions are available.</p>
      ) : (
        <div className="phon-feature-grid">
          {features.map((feature) => (
            <article className="phon-feature-card" key={feature.feature}>
              <div className="phon-feature-card__top">
                <h3>{feature.feature}</h3>
                <span className="phon-tag">{feature.kind}</span>
              </div>
              <ul>
                {feature.values.map((value) => (
                  <li key={`${value.feature}-${value.value}`}>
                    <strong>{value.value}</strong>
                    <p>{value.description}</p>
                    {value.provenance.notes && (
                      <small>{value.provenance.notes}</small>
                    )}
                  </li>
                ))}
              </ul>
            </article>
          ))}
        </div>
      )}
    </section>
  )
}

function SoundCard({
  sound,
  selected,
  compared,
  onSelect,
  onToggleCompare,
}: {
  sound: Sound
  selected: boolean
  compared: boolean
  onSelect: () => void
  onToggleCompare: () => void
}) {
  return (
    <div className="phon-sound-card-wrap">
      <button
        type="button"
        className={`phon-sound-card${selected ? ' is-selected' : ''}`}
        onClick={onSelect}
        aria-pressed={selected}
      >
        <div className="phon-sound-card__top">
          <span className="phon-sound-card__id">{sound.sound_id}</span>
          <span className="phon-tag">{sound.profile}</span>
        </div>
        <div className="phon-sound-card__symbols">
          <span className="phon-grapheme" lang="ar" dir="rtl">
            {graphemeText(sound)}
          </span>
          <span className="phon-ipa" dir="ltr">
            /{sound.ipa}/
          </span>
        </div>
        <div className="phon-sound-card__features">
          {cardTags(sound).map((tag, index) => (
            <span key={`${tag}-${index}`}>{tag}</span>
          ))}
        </div>
        {sound.kind === 'consonant' && sound.features.pharyngealized && (
          <span className="phon-tag phon-tag--emphasis">Pharyngealized</span>
        )}
        <div className="phon-sound-card__evidence">
          <span>{sound.provenance.evidence_status}</span>
          <span>{sound.provenance.verification}</span>
        </div>
      </button>
      <button
        type="button"
        className="phon-secondary-button phon-compare-toggle"
        onClick={onToggleCompare}
        aria-pressed={compared}
        aria-label={`Compare ${sound.ipa}`}
      >
        {compared ? 'Selected' : 'Compare'}
      </button>
    </div>
  )
}

function SoundDetail({
  sound,
  status,
  error,
  onRetry,
}: {
  sound: Sound | null
  status: string
  error: string | null
  onRetry: () => void
}) {
  if (status === 'loading' && !sound) {
    return (
      <section className="phon-detail">
        <p className="phon-muted" role="status">
          Loading sound details...
        </p>
      </section>
    )
  }

  if (!sound) {
    return (
      <section className="phon-detail phon-detail--empty">
        <span className="phon-eyebrow">SOUND INSPECTOR</span>
        <h2>Select a sound</h2>
        <p className="phon-muted">
          Choose a sound from the inventory to inspect its phonemic
          representation, features, realizations, and evidence.
        </p>
      </section>
    )
  }

  return (
    <section className="phon-detail">
      <div className="phon-section__heading">
        <div>
          <span className="phon-eyebrow">SOUND INSPECTOR</span>
          <h2>{sound.sound_id}</h2>
        </div>
        <span className="phon-tag">{sound.profile}</span>
      </div>

      <div className="phon-detail__symbols">
        <div>
          <span className="phon-field-label">Arabic grapheme</span>
          <span className="phon-detail__grapheme" lang="ar" dir="rtl">
            {graphemeText(sound)}
          </span>
        </div>
        <div>
          <span className="phon-field-label">Phoneme (IPA)</span>
          <span className="phon-detail__ipa" dir="ltr">
            /{sound.ipa}/
          </span>
        </div>
      </div>

      {sound.explanation && (
        <div className="phon-detail__explanation">
          <h3>Explanation</h3>
          <p>{sound.explanation}</p>
        </div>
      )}

      <div className="phon-detail__features">
        <h3>Articulatory features</h3>
        <dl>
          {featureRows(sound).map(([label, value]) => (
            <div key={label}>
              <dt>{label}</dt>
              <dd>{value}</dd>
            </div>
          ))}
        </dl>
      </div>

      <div className="phon-detail__realizations">
        <h3>Phonetic realizations</h3>
        {sound.realizations.length === 0 ? (
          <p className="phon-muted">No phonetic realizations are recorded.</p>
        ) : (
          <div className="phon-realization-list">
            {sound.realizations.map((realization, index) => (
              <article
                className="phon-realization"
                key={`${realization.profile}-${realization.phonetic}-${index}`}
              >
                <div>
                  <strong dir="ltr">[{realization.phonetic}]</strong>
                  <span className="phon-tag">{realization.profile}</span>
                </div>
                {realization.context_note && <p>{realization.context_note}</p>}
                <ProvenancePanel provenance={realization.provenance} />
              </article>
            ))}
          </div>
        )}
      </div>

      <div className="phon-detail__evidence">
        <h3>Evidence and provenance</h3>
        <ProvenancePanel provenance={sound.provenance} />
      </div>

      {status === 'error' && (
        <div className="phon-error" role="alert">
          <p>{error}</p>
          <button type="button" onClick={onRetry}>
            Retry detail request
          </button>
        </div>
      )}
    </section>
  )
}

function ComparisonPanel({
  ids,
  comparison,
  status,
  error,
  onRun,
  onClear,
  onRemove,
}: {
  ids: string[]
  comparison: ComparisonResponse | null
  status: string
  error: string | null
  onRun: () => void
  onClear: () => void
  onRemove: (id: string) => void
}) {
  return (
    <section className="phon-section phon-compare">
      <div className="phon-section__heading">
        <div>
          <span className="phon-eyebrow">COMPARISON</span>
          <h2>Sound comparison</h2>
        </div>
      </div>
      <p className="phon-muted">
        Choose 2 to 4 sounds with the Compare buttons, then compare their
        features.
      </p>

      {ids.length > 0 && (
        <div className="phon-compare__chips">
          {ids.map((id) => (
            <span className="phon-tag" key={id}>
              {id}{' '}
              <button
                type="button"
                aria-label={`Remove ${id} from comparison`}
                onClick={() => onRemove(id)}
              >
                {'\u00d7'}
              </button>
            </span>
          ))}
        </div>
      )}

      <div className="phon-compare__actions">
        <button
          type="button"
          className="phon-primary-button"
          disabled={ids.length < 2 || status === 'loading'}
          onClick={onRun}
        >
          Compare selected sounds
        </button>
        <button
          type="button"
          className="phon-secondary-button"
          disabled={ids.length === 0}
          onClick={onClear}
        >
          Clear comparison
        </button>
      </div>

      {status === 'loading' && (
        <p className="phon-loading" role="status">
          Comparing...
        </p>
      )}
      {status === 'error' && (
        <div className="phon-error" role="alert">
          <p>{error}</p>
        </div>
      )}

      {comparison && (
        <section aria-label="Comparison results" className="phon-compare__results">
          <p className="phon-muted">{comparison.notice}</p>
          {comparison.notes.map((note) => (
            <p key={note}>{note}</p>
          ))}
          {comparison.comparable && (
            <div>
              <h3>Differing features</h3>
              {comparison.differing.length === 0 ? (
                <p className="phon-muted">No differing features.</p>
              ) : (
                comparison.differing.map((entry) => (
                  <div key={entry.feature}>
                    <h4>{entry.feature}</h4>
                    <ul>
                      {entry.values.map((v) => (
                        <li key={v.sound_id}>{`${v.sound_id}: ${v.value}`}</li>
                      ))}
                    </ul>
                  </div>
                ))
              )}
              <h3>Shared features</h3>
              {comparison.shared.length === 0 ? (
                <p className="phon-muted">No shared features.</p>
              ) : (
                <ul>
                  {comparison.shared.map((entry) => (
                    <li key={entry.feature}>
                      {`${entry.feature}: ${entry.values[0].value}`}
                    </li>
                  ))}
                </ul>
              )}
            </div>
          )}
        </section>
      )}
    </section>
  )
}

function Field({
  id,
  label,
  value,
  onChange,
  options,
}: {
  id: string
  label: string
  value: string
  onChange: (value: string) => void
  options: [string, string][]
}) {
  return (
    <div className="phon-field">
      <label htmlFor={id}>{label}</label>
      <select
        id={id}
        value={value}
        onChange={(event: ChangeEvent<HTMLSelectElement>) =>
          onChange(event.target.value)
        }
      >
        {options.map(([optionValue, optionLabel]) => (
          <option key={optionValue} value={optionValue}>
            {optionLabel}
          </option>
        ))}
      </select>
    </div>
  )
}

export default function PhonologyPage() {
  const {
    inventory,
    features,
    selectedSound,
    inventoryStatus,
    featuresStatus,
    detailStatus,
    inventoryError,
    featuresError,
    detailError,
    filters,
    updateFilters,
    resetFilters,
    selectSound,
    refreshInventory,
    refreshFeatures,
    compareIds,
    comparison,
    comparisonStatus,
    comparisonError,
    toggleCompare,
    clearCompare,
    runCompare,
  } = usePhonology()

  const [searchInput, setSearchInput] = useState('')

  const hasWhitespace = /\s/.test(searchInput.trim())

  const handleSearch = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    const query = searchInput.trim()
    if (query && /\s/.test(query)) return
    updateFilters({ q: query || undefined })
  }

  const sounds = inventory?.sounds ?? []
  const warnings = inventory?.warnings ?? []
  const isVowel = filters.kind === 'vowel'

  return (
    <div className="phon-page">
      <header className="phon-hero">
        <div>
          <span className="phon-eyebrow">MIZAN {'\u00b7'} MODULE 02 {'\u00b7'} M3</span>
          <h1>Phonetics and Phonology Lab</h1>
          <p>
            Explore Arabic consonants and vowels through their orthographic
            representations, phonemic transcriptions, articulatory features,
            and phonetic realizations.
          </p>
        </div>
        <div className="phon-hero__arabic" lang="ar" dir="rtl">
          {'\u0639\u0644\u0645 \u0627\u0644\u0623\u0635\u0648\u0627\u062a'}
        </div>
      </header>

      {inventory?.notice && (
        <aside className="phon-notice" role="note">
          <strong>Research notice</strong>
          <p>{inventory.notice}</p>
        </aside>
      )}

      <section className="phon-summary">
        <article>
          <span className="phon-summary__label">Returned sounds</span>
          <strong>{String(inventory?.count ?? '\u2014')}</strong>
        </article>
        <article>
          <span className="phon-summary__label">Unverified records</span>
          <strong>{String(inventory?.unverified_count ?? '\u2014')}</strong>
        </article>
        <article>
          <span className="phon-summary__label">Active profile</span>
          <strong>{filters.profile ?? 'All'}</strong>
        </article>
        <article>
          <span className="phon-summary__label">Sound type</span>
          <strong>{filters.kind ?? 'All'}</strong>
        </article>
      </section>

      <section className="phon-section">
        <div className="phon-section__heading">
          <div>
            <span className="phon-eyebrow">INVENTORY CONTROLS</span>
            <h2>Explore sounds</h2>
          </div>
          <button
            type="button"
            className="phon-secondary-button"
            onClick={() => {
              setSearchInput('')
              resetFilters()
            }}
          >
            Reset filters
          </button>
        </div>

        <form className="phon-search" onSubmit={handleSearch}>
          <label htmlFor="phon-search-input">Exact-match search</label>
          <div className="phon-search__row">
            <input
              id="phon-search-input"
              value={searchInput}
              onChange={(event: ChangeEvent<HTMLInputElement>) =>
                setSearchInput(event.target.value)
              }
              placeholder={'e.g. msa-c-b, b, \u0628'}
              maxLength={32}
            />
            <button type="submit" className="phon-primary-button">
              Search
            </button>
          </div>
          <small>
            Matches sound ID, IPA, grapheme, or optionally realization. This is
            exact matching, not substring search. Do not enter whitespace.
          </small>
          {hasWhitespace && (
            <span className="phon-validation" role="alert">
              Search cannot contain whitespace.
            </span>
          )}
        </form>

        <div className="phon-filter-grid">
          <Field
            id="phon-kind"
            label="Sound type"
            value={filters.kind ?? 'consonant'}
            onChange={(v) => updateFilters({ kind: v as SoundKind })}
            options={[['consonant', 'Consonants'], ['vowel', 'Vowels']]}
          />
          <Field
            id="phon-profile"
            label="Profile"
            value={filters.profile ?? ''}
            onChange={(v) =>
              updateFilters({ profile: v ? (v as ProfileId) : undefined })
            }
            options={[['', 'All profiles'], ['msa', 'MSA'], ['quranic', 'Quranic']]}
          />
          {isVowel ? (
            <>
              <Field
                id="phon-quality"
                label="Quality"
                value={filters.quality ?? ''}
                onChange={(v) =>
                  updateFilters({ quality: v ? (v as VowelQuality) : undefined })
                }
                options={[['', 'All'], ['a', 'a'], ['i', 'i'], ['u', 'u']]}
              />
              <Field
                id="phon-length"
                label="Length"
                value={filters.length ?? ''}
                onChange={(v) =>
                  updateFilters({ length: v ? (v as VowelLength) : undefined })
                }
                options={[['', 'All'], ['short', 'Short'], ['long', 'Long']]}
              />
            </>
          ) : (
            <>
              <Field
                id="phon-place"
                label="Place"
                value={filters.place ?? ''}
                onChange={(v) =>
                  updateFilters({ place: v ? (v as Place) : undefined })
                }
                options={[
                  ['', 'All places'],
                  ...PLACES.map((p): [string, string] => [p, p]),
                ]}
              />
              <Field
                id="phon-manner"
                label="Manner"
                value={filters.manner ?? ''}
                onChange={(v) =>
                  updateFilters({ manner: v ? (v as Manner) : undefined })
                }
                options={[
                  ['', 'All manners'],
                  ...MANNERS.map((m): [string, string] => [m, m]),
                ]}
              />
              <Field
                id="phon-voicing"
                label="Voicing"
                value={filters.voicing ?? ''}
                onChange={(v) =>
                  updateFilters({ voicing: v ? (v as Voicing) : undefined })
                }
                options={[['', 'All'], ['voiced', 'Voiced'], ['voiceless', 'Voiceless']]}
              />
              <Field
                id="phon-pharyngealized"
                label="Pharyngealization"
                value={
                  filters.pharyngealized === undefined
                    ? ''
                    : String(filters.pharyngealized)
                }
                onChange={(v) =>
                  updateFilters({
                    pharyngealized: v === '' ? undefined : v === 'true',
                  })
                }
                options={[['', 'All'], ['true', 'Yes'], ['false', 'No']]}
              />
            </>
          )}
        </div>

        <label className="phon-checkbox">
          <input
            type="checkbox"
            checked={filters.include_realizations ?? false}
            onChange={(event: ChangeEvent<HTMLInputElement>) =>
              updateFilters({ include_realizations: event.target.checked })
            }
          />
          Include phonetic realizations in exact search
        </label>
      </section>

      {warnings.length > 0 && (
        <aside className="phon-warning" role="status">
          <strong>Backend warnings</strong>
          <ul>
            {warnings.map((warning, index) => (
              <li key={`${warning}-${index}`}>{warning}</li>
            ))}
          </ul>
        </aside>
      )}

      <section className="phon-inventory-layout">
        <div className="phon-inventory">
          <div className="phon-section__heading">
            <div>
              <span className="phon-eyebrow">SOUND INVENTORY</span>
              <h2>{isVowel ? 'Vowels' : 'Consonants'}</h2>
            </div>
            <button
              type="button"
              className="phon-secondary-button"
              onClick={() => void refreshInventory()}
            >
              Refresh
            </button>
          </div>

          {inventoryStatus === 'loading' && (
            <p className="phon-loading" role="status">
              Loading sound inventory...
            </p>
          )}

          {inventoryStatus === 'error' && (
            <div className="phon-error" role="alert">
              <p>{inventoryError}</p>
              <button type="button" onClick={() => void refreshInventory()}>
                Retry inventory
              </button>
            </div>
          )}

          {inventoryStatus === 'success' && sounds.length === 0 && (
            <div className="phon-empty">
              <h3>No matching sounds</h3>
              <p>
                No records match the selected filters. Try resetting the
                filters or selecting another profile.
              </p>
            </div>
          )}

          {sounds.length > 0 && (
            <div className="phon-sound-grid">
              {sounds.map((sound) => (
                <SoundCard
                  key={sound.sound_id}
                  sound={sound}
                  selected={selectedSound?.sound_id === sound.sound_id}
                  compared={compareIds.includes(sound.sound_id)}
                  onSelect={() => void selectSound(sound.sound_id)}
                  onToggleCompare={() => toggleCompare(sound.sound_id)}
                />
              ))}
            </div>
          )}
        </div>

        <SoundDetail
          sound={selectedSound}
          status={detailStatus}
          error={detailError}
          onRetry={() => {
            if (selectedSound) void selectSound(selectedSound.sound_id)
          }}
        />
      </section>

      <ComparisonPanel
        ids={compareIds}
        comparison={comparison}
        status={comparisonStatus}
        error={comparisonError}
        onRun={() => void runCompare()}
        onClear={clearCompare}
        onRemove={toggleCompare}
      />

      <AllophonePanel />

      <ContrastPanel />
      <ConceptPanel />

      {featuresStatus === 'error' && (
        <div className="phon-error" role="alert">
          <p>{featuresError}</p>
          <button type="button" onClick={() => void refreshFeatures()}>
            Retry feature definitions
          </button>
        </div>
      )}

      {featuresStatus === 'loading' && (
        <p className="phon-loading" role="status">
          Loading feature definitions...
        </p>
      )}

      {features && <FeatureDefinitions features={features.features} />}
    </div>
  )
}