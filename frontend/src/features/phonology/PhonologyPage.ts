import {
  createElement as h,
  useState,
  type ChangeEvent,
  type FormEvent,
  type ReactElement,
} from 'react'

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

function ProvenancePanel({
  provenance,
}: {
  provenance: Provenance
}): ReactElement {
  return h(
    'div',
    { className: 'phon-provenance' },
    h(
      'div',
      { className: 'phon-provenance__badges' },
      h('span', { className: 'phon-tag' }, `Evidence: ${provenance.evidence_status}`),
      h('span', { className: 'phon-tag phon-tag--warning' }, provenance.verification),
    ),
    provenance.notes
      ? h('p', { className: 'phon-provenance__notes' }, provenance.notes)
      : null,
  )
}

function FeatureDefinitions({
  features,
}: {
  features: FeatureDefinition[]
}): ReactElement {
  return h(
    'section',
    { className: 'phon-section' },
    h(
      'div',
      { className: 'phon-section__heading' },
      h(
        'div',
        null,
        h('span', { className: 'phon-eyebrow' }, 'REFERENCE'),
        h('h2', null, 'Feature definitions'),
      ),
    ),
    features.length === 0
      ? h('p', { className: 'phon-muted' }, 'No feature definitions are available.')
      : h(
          'div',
          { className: 'phon-feature-grid' },
          features.map((feature) =>
            h(
              'article',
              { className: 'phon-feature-card', key: feature.feature },
              h(
                'div',
                { className: 'phon-feature-card__top' },
                h('h3', null, feature.feature),
                h('span', { className: 'phon-tag' }, feature.kind),
              ),
              h(
                'ul',
                null,
                feature.values.map((value) =>
                  h(
                    'li',
                    { key: `${value.feature}-${value.value}` },
                    h('strong', null, value.value),
                    h('p', null, value.description),
                    value.provenance.notes
                      ? h('small', null, value.provenance.notes)
                      : null,
                  ),
                ),
              ),
            ),
          ),
        ),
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
}): ReactElement {
  return h(
    'div',
    { className: 'phon-sound-card-wrap' },
    h(
      'button',
      {
        type: 'button',
        className: `phon-sound-card${selected ? ' is-selected' : ''}`,
        onClick: onSelect,
        'aria-pressed': selected,
      },
      h(
        'div',
        { className: 'phon-sound-card__top' },
        h('span', { className: 'phon-sound-card__id' }, sound.sound_id),
        h('span', { className: 'phon-tag' }, sound.profile),
      ),
      h(
        'div',
        { className: 'phon-sound-card__symbols' },
        h(
          'span',
          { className: 'phon-grapheme', lang: 'ar', dir: 'rtl' },
          graphemeText(sound),
        ),
        h('span', { className: 'phon-ipa', dir: 'ltr' }, `/${sound.ipa}/`),
      ),
      h(
        'div',
        { className: 'phon-sound-card__features' },
        cardTags(sound).map((tag, index) => h('span', { key: `${tag}-${index}` }, tag)),
      ),
      sound.kind === 'consonant' && sound.features.pharyngealized
        ? h('span', { className: 'phon-tag phon-tag--emphasis' }, 'Pharyngealized')
        : null,
      h(
        'div',
        { className: 'phon-sound-card__evidence' },
        h('span', null, sound.provenance.evidence_status),
        h('span', null, sound.provenance.verification),
      ),
    ),
    h(
      'button',
      {
        type: 'button',
        className: 'phon-secondary-button phon-compare-toggle',
        onClick: onToggleCompare,
        'aria-pressed': compared,
        'aria-label': `Compare ${sound.ipa}`,
      },
      compared ? 'Selected' : 'Compare',
    ),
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
}): ReactElement {
  if (status === 'loading' && !sound) {
    return h(
      'section',
      { className: 'phon-detail' },
      h('p', { className: 'phon-muted', role: 'status' }, 'Loading sound details...'),
    )
  }

  if (!sound) {
    return h(
      'section',
      { className: 'phon-detail phon-detail--empty' },
      h('span', { className: 'phon-eyebrow' }, 'SOUND INSPECTOR'),
      h('h2', null, 'Select a sound'),
      h(
        'p',
        { className: 'phon-muted' },
        'Choose a sound from the inventory to inspect its phonemic representation, features, realizations, and evidence.',
      ),
    )
  }

  return h(
    'section',
    { className: 'phon-detail' },
    h(
      'div',
      { className: 'phon-section__heading' },
      h(
        'div',
        null,
        h('span', { className: 'phon-eyebrow' }, 'SOUND INSPECTOR'),
        h('h2', null, sound.sound_id),
      ),
      h('span', { className: 'phon-tag' }, sound.profile),
    ),
    h(
      'div',
      { className: 'phon-detail__symbols' },
      h(
        'div',
        null,
        h('span', { className: 'phon-field-label' }, 'Arabic grapheme'),
        h(
          'span',
          { className: 'phon-detail__grapheme', lang: 'ar', dir: 'rtl' },
          graphemeText(sound),
        ),
      ),
      h(
        'div',
        null,
        h('span', { className: 'phon-field-label' }, 'Phoneme (IPA)'),
        h('span', { className: 'phon-detail__ipa', dir: 'ltr' }, `/${sound.ipa}/`),
      ),
    ),
    sound.explanation
      ? h(
          'div',
          { className: 'phon-detail__explanation' },
          h('h3', null, 'Explanation'),
          h('p', null, sound.explanation),
        )
      : null,
    h(
      'div',
      { className: 'phon-detail__features' },
      h('h3', null, 'Articulatory features'),
      h(
        'dl',
        null,
        featureRows(sound).map(([label, value]) =>
          h('div', { key: label }, h('dt', null, label), h('dd', null, value)),
        ),
      ),
    ),
    h(
      'div',
      { className: 'phon-detail__realizations' },
      h('h3', null, 'Phonetic realizations'),
      sound.realizations.length === 0
        ? h('p', { className: 'phon-muted' }, 'No phonetic realizations are recorded.')
        : h(
            'div',
            { className: 'phon-realization-list' },
            sound.realizations.map((realization, index) =>
              h(
                'article',
                {
                  className: 'phon-realization',
                  key: `${realization.profile}-${realization.phonetic}-${index}`,
                },
                h(
                  'div',
                  null,
                  h('strong', { dir: 'ltr' }, `[${realization.phonetic}]`),
                  h('span', { className: 'phon-tag' }, realization.profile),
                ),
                realization.context_note ? h('p', null, realization.context_note) : null,
                h(ProvenancePanel, { provenance: realization.provenance }),
              ),
            ),
          ),
    ),
    h(
      'div',
      { className: 'phon-detail__evidence' },
      h('h3', null, 'Evidence and provenance'),
      h(ProvenancePanel, { provenance: sound.provenance }),
    ),
    status === 'error'
      ? h(
          'div',
          { className: 'phon-error', role: 'alert' },
          h('p', null, error),
          h('button', { type: 'button', onClick: onRetry }, 'Retry detail request'),
        )
      : null,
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
}): ReactElement {
  return h(
    'section',
    { className: 'phon-section phon-compare' },
    h(
      'div',
      { className: 'phon-section__heading' },
      h(
        'div',
        null,
        h('span', { className: 'phon-eyebrow' }, 'COMPARISON'),
        h('h2', null, 'Sound comparison'),
      ),
    ),
    h(
      'p',
      { className: 'phon-muted' },
      'Choose 2 to 4 sounds with the Compare buttons, then compare their features.',
    ),
    ids.length > 0
      ? h(
          'div',
          { className: 'phon-compare__chips' },
          ids.map((id) =>
            h(
              'span',
              { className: 'phon-tag', key: id },
              id,
              ' ',
              h(
                'button',
                {
                  type: 'button',
                  'aria-label': `Remove ${id} from comparison`,
                  onClick: () => onRemove(id),
                },
                '\u00d7',
              ),
            ),
          ),
        )
      : null,
    h(
      'div',
      { className: 'phon-compare__actions' },
      h(
        'button',
        {
          type: 'button',
          className: 'phon-primary-button',
          disabled: ids.length < 2 || status === 'loading',
          onClick: onRun,
        },
        'Compare selected sounds',
      ),
      h(
        'button',
        {
          type: 'button',
          className: 'phon-secondary-button',
          disabled: ids.length === 0,
          onClick: onClear,
        },
        'Clear comparison',
      ),
    ),
    status === 'loading'
      ? h('p', { className: 'phon-loading', role: 'status' }, 'Comparing...')
      : null,
    status === 'error'
      ? h('div', { className: 'phon-error', role: 'alert' }, h('p', null, error))
      : null,
    comparison
      ? h(
          'section',
          { 'aria-label': 'Comparison results', className: 'phon-compare__results' },
          h('p', { className: 'phon-muted' }, comparison.notice),
          comparison.notes.map((note) => h('p', { key: note }, note)),
          comparison.comparable
            ? h(
                'div',
                null,
                h('h3', null, 'Differing features'),
                comparison.differing.length === 0
                  ? h('p', { className: 'phon-muted' }, 'No differing features.')
                  : comparison.differing.map((entry) =>
                      h(
                        'div',
                        { key: entry.feature },
                        h('h4', null, entry.feature),
                        h(
                          'ul',
                          null,
                          entry.values.map((v) =>
                            h('li', { key: v.sound_id }, `${v.sound_id}: ${v.value}`),
                          ),
                        ),
                      ),
                    ),
                h('h3', null, 'Shared features'),
                comparison.shared.length === 0
                  ? h('p', { className: 'phon-muted' }, 'No shared features.')
                  : h(
                      'ul',
                      null,
                      comparison.shared.map((entry) =>
                        h(
                          'li',
                          { key: entry.feature },
                          `${entry.feature}: ${entry.values[0].value}`,
                        ),
                      ),
                    ),
              )
            : null,
        )
      : null,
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
}): ReactElement {
  return h(
    'div',
    { className: 'phon-field' },
    h('label', { htmlFor: id }, label),
    h(
      'select',
      {
        id,
        value,
        onChange: (event: ChangeEvent<HTMLSelectElement>) =>
          onChange(event.target.value),
      },
      options.map(([optionValue, optionLabel]) =>
        h('option', { key: optionValue, value: optionValue }, optionLabel),
      ),
    ),
  )
}

export default function PhonologyPage(): ReactElement {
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

  const kindFilters = isVowel
    ? [
        h(Field, {
          key: 'quality',
          id: 'phon-quality',
          label: 'Quality',
          value: filters.quality ?? '',
          onChange: (v: string) =>
            updateFilters({ quality: v ? (v as VowelQuality) : undefined }),
          options: [['', 'All'], ['a', 'a'], ['i', 'i'], ['u', 'u']],
        }),
        h(Field, {
          key: 'length',
          id: 'phon-length',
          label: 'Length',
          value: filters.length ?? '',
          onChange: (v: string) =>
            updateFilters({ length: v ? (v as VowelLength) : undefined }),
          options: [['', 'All'], ['short', 'Short'], ['long', 'Long']],
        }),
      ]
    : [
        h(Field, {
          key: 'place',
          id: 'phon-place',
          label: 'Place',
          value: filters.place ?? '',
          onChange: (v: string) =>
            updateFilters({ place: v ? (v as Place) : undefined }),
          options: [['', 'All places'], ...PLACES.map((p): [string, string] => [p, p])],
        }),
        h(Field, {
          key: 'manner',
          id: 'phon-manner',
          label: 'Manner',
          value: filters.manner ?? '',
          onChange: (v: string) =>
            updateFilters({ manner: v ? (v as Manner) : undefined }),
          options: [['', 'All manners'], ...MANNERS.map((m): [string, string] => [m, m])],
        }),
        h(Field, {
          key: 'voicing',
          id: 'phon-voicing',
          label: 'Voicing',
          value: filters.voicing ?? '',
          onChange: (v: string) =>
            updateFilters({ voicing: v ? (v as Voicing) : undefined }),
          options: [['', 'All'], ['voiced', 'Voiced'], ['voiceless', 'Voiceless']],
        }),
        h(Field, {
          key: 'pharyngealized',
          id: 'phon-pharyngealized',
          label: 'Pharyngealization',
          value:
            filters.pharyngealized === undefined ? '' : String(filters.pharyngealized),
          onChange: (v: string) =>
            updateFilters({ pharyngealized: v === '' ? undefined : v === 'true' }),
          options: [['', 'All'], ['true', 'Yes'], ['false', 'No']],
        }),
      ]

  return h(
    'div',
    { className: 'phon-page' },

    h(
      'header',
      { className: 'phon-hero' },
      h(
        'div',
        null,
        h('span', { className: 'phon-eyebrow' }, 'MIZAN \u00b7 MODULE 02 \u00b7 M3'),
        h('h1', null, 'Phonetics and Phonology Lab'),
        h(
          'p',
          null,
          'Explore Arabic consonants and vowels through their orthographic representations, phonemic transcriptions, articulatory features, and phonetic realizations.',
        ),
      ),
      h(
        'div',
        { className: 'phon-hero__arabic', lang: 'ar', dir: 'rtl' },
        '\u0639\u0644\u0645 \u0627\u0644\u0623\u0635\u0648\u0627\u062a',
      ),
    ),

    inventory?.notice
      ? h(
          'aside',
          { className: 'phon-notice', role: 'note' },
          h('strong', null, 'Research notice'),
          h('p', null, inventory.notice),
        )
      : null,

    h(
      'section',
      { className: 'phon-summary' },
      h(
        'article',
        null,
        h('span', { className: 'phon-summary__label' }, 'Returned sounds'),
        h('strong', null, String(inventory?.count ?? '\u2014')),
      ),
      h(
        'article',
        null,
        h('span', { className: 'phon-summary__label' }, 'Unverified records'),
        h('strong', null, String(inventory?.unverified_count ?? '\u2014')),
      ),
      h(
        'article',
        null,
        h('span', { className: 'phon-summary__label' }, 'Active profile'),
        h('strong', null, filters.profile ?? 'All'),
      ),
      h(
        'article',
        null,
        h('span', { className: 'phon-summary__label' }, 'Sound type'),
        h('strong', null, filters.kind ?? 'All'),
      ),
    ),

    h(
      'section',
      { className: 'phon-section' },
      h(
        'div',
        { className: 'phon-section__heading' },
        h(
          'div',
          null,
          h('span', { className: 'phon-eyebrow' }, 'INVENTORY CONTROLS'),
          h('h2', null, 'Explore sounds'),
        ),
        h(
          'button',
          {
            type: 'button',
            className: 'phon-secondary-button',
            onClick: () => {
              setSearchInput('')
              resetFilters()
            },
          },
          'Reset filters',
        ),
      ),

      h(
        'form',
        { className: 'phon-search', onSubmit: handleSearch },
        h('label', { htmlFor: 'phon-search-input' }, 'Exact-match search'),
        h(
          'div',
          { className: 'phon-search__row' },
          h('input', {
            id: 'phon-search-input',
            value: searchInput,
            onChange: (event: ChangeEvent<HTMLInputElement>) =>
              setSearchInput(event.target.value),
            placeholder: 'e.g. msa-c-b, b, \u0628',
            maxLength: 32,
          }),
          h('button', { type: 'submit', className: 'phon-primary-button' }, 'Search'),
        ),
        h(
          'small',
          null,
          'Matches sound ID, IPA, grapheme, or optionally realization. This is exact matching, not substring search. Do not enter whitespace.',
        ),
        hasWhitespace
          ? h(
              'span',
              { className: 'phon-validation', role: 'alert' },
              'Search cannot contain whitespace.',
            )
          : null,
      ),

      h(
        'div',
        { className: 'phon-filter-grid' },
        h(Field, {
          id: 'phon-kind',
          label: 'Sound type',
          value: filters.kind ?? 'consonant',
          onChange: (v: string) => updateFilters({ kind: v as SoundKind }),
          options: [['consonant', 'Consonants'], ['vowel', 'Vowels']],
        }),
        h(Field, {
          id: 'phon-profile',
          label: 'Profile',
          value: filters.profile ?? '',
          onChange: (v: string) =>
            updateFilters({ profile: v ? (v as ProfileId) : undefined }),
          options: [['', 'All profiles'], ['msa', 'MSA'], ['quranic', 'Quranic']],
        }),
        ...kindFilters,
      ),

      h(
        'label',
        { className: 'phon-checkbox' },
        h('input', {
          type: 'checkbox',
          checked: filters.include_realizations ?? false,
          onChange: (event: ChangeEvent<HTMLInputElement>) =>
            updateFilters({ include_realizations: event.target.checked }),
        }),
        'Include phonetic realizations in exact search',
      ),
    ),

    warnings.length > 0
      ? h(
          'aside',
          { className: 'phon-warning', role: 'status' },
          h('strong', null, 'Backend warnings'),
          h(
            'ul',
            null,
            warnings.map((warning, index) =>
              h('li', { key: `${warning}-${index}` }, warning),
            ),
          ),
        )
      : null,

    h(
      'section',
      { className: 'phon-inventory-layout' },
      h(
        'div',
        { className: 'phon-inventory' },
        h(
          'div',
          { className: 'phon-section__heading' },
          h(
            'div',
            null,
            h('span', { className: 'phon-eyebrow' }, 'SOUND INVENTORY'),
            h('h2', null, isVowel ? 'Vowels' : 'Consonants'),
          ),
          h(
            'button',
            {
              type: 'button',
              className: 'phon-secondary-button',
              onClick: () => void refreshInventory(),
            },
            'Refresh',
          ),
        ),

        inventoryStatus === 'loading'
          ? h(
              'p',
              { className: 'phon-loading', role: 'status' },
              'Loading sound inventory...',
            )
          : null,

        inventoryStatus === 'error'
          ? h(
              'div',
              { className: 'phon-error', role: 'alert' },
              h('p', null, inventoryError),
              h(
                'button',
                { type: 'button', onClick: () => void refreshInventory() },
                'Retry inventory',
              ),
            )
          : null,

        inventoryStatus === 'success' && sounds.length === 0
          ? h(
              'div',
              { className: 'phon-empty' },
              h('h3', null, 'No matching sounds'),
              h(
                'p',
                null,
                'No records match the selected filters. Try resetting the filters or selecting another profile.',
              ),
            )
          : null,

        sounds.length > 0
          ? h(
              'div',
              { className: 'phon-sound-grid' },
              sounds.map((sound) =>
                h(SoundCard, {
                  key: sound.sound_id,
                  sound,
                  selected: selectedSound?.sound_id === sound.sound_id,
                  compared: compareIds.includes(sound.sound_id),
                  onSelect: () => void selectSound(sound.sound_id),
                  onToggleCompare: () => toggleCompare(sound.sound_id),
                }),
              ),
            )
          : null,
      ),

      h(SoundDetail, {
        sound: selectedSound,
        status: detailStatus,
        error: detailError,
        onRetry: () => {
          if (selectedSound) void selectSound(selectedSound.sound_id)
        },
      }),
    ),

    h(ComparisonPanel, {
      ids: compareIds,
      comparison,
      status: comparisonStatus,
      error: comparisonError,
      onRun: () => void runCompare(),
      onClear: clearCompare,
      onRemove: toggleCompare,
    }),

    featuresStatus === 'error'
      ? h(
          'div',
          { className: 'phon-error', role: 'alert' },
          h('p', null, featuresError),
          h(
            'button',
            { type: 'button', onClick: () => void refreshFeatures() },
            'Retry feature definitions',
          ),
        )
      : null,

    featuresStatus === 'loading'
      ? h(
          'p',
          { className: 'phon-loading', role: 'status' },
          'Loading feature definitions...',
        )
      : null,

    features ? h(FeatureDefinitions, { features: features.features }) : null,
  )
}