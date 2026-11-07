import {
  createElement as h,
  useState,
  type ChangeEvent,
  type FormEvent,
  type ReactElement,
} from 'react'

import { usePhonology } from '../../hooks/usePhonology'
import type {
  Consonant,
  FeatureDefinition,
  Manner,
  Place,
  ProfileId,
  SoundKind,
  Voicing,
} from '../../services/phonology'

import './PhonologyPage.css'

const PLACES: Place[] = [
  'bilabial', 'labiodental', 'dental', 'alveolar', 'postalveolar',
  'palatal', 'velar', 'labiovelar', 'uvular', 'pharyngeal', 'glottal',
]
const MANNERS: Manner[] = [
  'stop', 'fricative', 'affricate', 'nasal', 'trill', 'lateral', 'approximant',
]

function ProvenancePanel({
  provenance,
}: {
  provenance: Consonant['provenance']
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
  onSelect,
}: {
  sound: Consonant
  selected: boolean
  onSelect: () => void
}): ReactElement {
  return h(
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
        sound.graphemes.length > 0 ? sound.graphemes.join('\u060c ') : '\u2014',
      ),
      h('span', { className: 'phon-ipa', dir: 'ltr' }, `/${sound.ipa}/`),
    ),
    h(
      'div',
      { className: 'phon-sound-card__features' },
      h('span', null, sound.features.place),
      h('span', null, sound.features.manner),
      h('span', null, sound.features.voicing),
    ),
    sound.features.pharyngealized
      ? h('span', { className: 'phon-tag phon-tag--emphasis' }, 'Pharyngealized')
      : null,
    h(
      'div',
      { className: 'phon-sound-card__evidence' },
      h('span', null, sound.provenance.evidence_status),
      h('span', null, sound.provenance.verification),
    ),
  )
}

function SoundDetail({
  sound,
  status,
  error,
  onRetry,
}: {
  sound: Consonant | null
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
      h('h2', null, 'Select a consonant'),
      h(
        'p',
        { className: 'phon-muted' },
        'Choose a sound from the inventory to inspect its phonemic representation, features, realizations, and evidence.',
      ),
    )
  }

  const feature = (label: string, value: string) =>
    h('div', { key: label }, h('dt', null, label), h('dd', null, value))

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
          sound.graphemes.join('\u060c ') || '\u2014',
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
        feature('Place', sound.features.place),
        feature('Manner', sound.features.manner),
        feature('Voicing', sound.features.voicing),
        feature('Pharyngealized', sound.features.pharyngealized ? 'Yes' : 'No'),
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

function Field({
  label,
  value,
  onChange,
  options,
}: {
  label: string
  value: string
  onChange: (value: string) => void
  options: [string, string][]
}): ReactElement {
  return h(
    'label',
    null,
    label,
    h(
      'select',
      {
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
          'Explore Arabic consonants through their orthographic representations, phonemic transcriptions, articulatory features, and phonetic realizations.',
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
          label: 'Sound type',
          value: filters.kind ?? 'consonant',
          onChange: (v: string) => updateFilters({ kind: v as SoundKind }),
          options: [['consonant', 'Consonants'], ['vowel', 'Vowels']],
        }),
        h(Field, {
          label: 'Profile',
          value: filters.profile ?? '',
          onChange: (v: string) =>
            updateFilters({ profile: v ? (v as ProfileId) : undefined }),
          options: [['', 'All profiles'], ['msa', 'MSA'], ['quranic', 'Quranic']],
        }),
        h(Field, {
          label: 'Place',
          value: filters.place ?? '',
          onChange: (v: string) =>
            updateFilters({ place: v ? (v as Place) : undefined }),
          options: [['', 'All places'], ...PLACES.map((p): [string, string] => [p, p])],
        }),
        h(Field, {
          label: 'Manner',
          value: filters.manner ?? '',
          onChange: (v: string) =>
            updateFilters({ manner: v ? (v as Manner) : undefined }),
          options: [['', 'All manners'], ...MANNERS.map((m): [string, string] => [m, m])],
        }),
        h(Field, {
          label: 'Voicing',
          value: filters.voicing ?? '',
          onChange: (v: string) =>
            updateFilters({ voicing: v ? (v as Voicing) : undefined }),
          options: [['', 'All'], ['voiced', 'Voiced'], ['voiceless', 'Voiceless']],
        }),
        h(Field, {
          label: 'Pharyngealization',
          value:
            filters.pharyngealized === undefined ? '' : String(filters.pharyngealized),
          onChange: (v: string) =>
            updateFilters({ pharyngealized: v === '' ? undefined : v === 'true' }),
          options: [['', 'All'], ['true', 'Yes'], ['false', 'No']],
        }),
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

    filters.kind === 'vowel'
      ? h(
          'aside',
          { className: 'phon-warning' },
          h('strong', null, 'Vowel inventory not implemented'),
          h(
            'p',
            null,
            'The backend currently provides consonant records only. No vowel records are fabricated or substituted here.',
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
            h('h2', null, 'Consonants'),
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
                  onSelect: () => void selectSound(sound.sound_id),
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