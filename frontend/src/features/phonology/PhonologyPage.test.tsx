import '@testing-library/jest-dom/vitest'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react'

import PhonologyPage from './PhonologyPage'
import { usePhonology } from '../../hooks/usePhonology'

vi.mock('../../hooks/usePhonology', () => ({
  usePhonology: vi.fn(),
}))

vi.mock('../../services/allophones', () => ({
  getAllophones: vi.fn().mockResolvedValue({
    count: 0,
    notice: '',
    statuses: [],
    allophones: [],
  }),
}))

vi.mock('../../services/contrasts', () => ({
  getContrasts: vi.fn().mockResolvedValue({
    count: 0,
    notice: '',
    statuses: [],
    contrasts: [],
  }),
}))

vi.mock('../../services/knowledge', () => ({
  getConcepts: vi.fn().mockResolvedValue({
    count: 0,
    notice: '',
    concepts: [],
  }),
}))

const provenance = {
  evidence_status: 'generalization' as const,
  verification: 'unverified' as const,
  sources: [],
  notes: 'Needs source verification.',
}

const sound = {
  sound_id: 'msa-c-b',
  kind: 'consonant' as const,
  profile: 'msa' as const,
  ipa: 'b',
  graphemes: ['\u0628'],
  features: {
    place: 'bilabial' as const,
    manner: 'stop' as const,
    voicing: 'voiced' as const,
    pharyngealized: false,
  },
  realizations: [],
  explanation: 'Voiced bilabial stop.',
  provenance,
  schema_version: '1',
}

const vowelSound = {
  sound_id: 'msa-v-a_long',
  kind: 'vowel' as const,
  profile: 'msa' as const,
  ipa: 'a\u02d0',
  graphemes: ['\u0627'],
  features: {
    quality: 'a' as const,
    length: 'long' as const,
    height: 'low' as const,
    backness: 'central' as const,
  },
  realizations: [],
  explanation: 'Long counterpart of /a/.',
  provenance,
  schema_version: '1',
}

const inventory = {
  count: 1,
  unverified_count: 1,
  notice: 'Provisional inventory. Verify each record.',
  warnings: [] as string[],
  sounds: [sound],
}

const features = {
  features: [
    {
      feature: 'place',
      kind: 'categorical' as const,
      values: [
        {
          feature: 'place',
          value: 'bilabial',
          description: 'Both lips.',
          provenance: {
            evidence_status: 'generalization' as const,
            verification: 'unverified' as const,
            sources: [],
            notes: null,
          },
        },
      ],
    },
  ],
}

const defaultHookState = {
  inventory,
  features,
  selectedSound: null,

  inventoryStatus: 'success' as const,
  featuresStatus: 'success' as const,
  detailStatus: 'idle' as const,

  inventoryError: null,
  featuresError: null,
  detailError: null,

  filters: {
    kind: 'consonant' as const,
    profile: 'msa' as const,
    include_realizations: false,
  },

  updateFilters: vi.fn(),
  resetFilters: vi.fn(),
  selectSound: vi.fn(),
  refreshInventory: vi.fn(),
  refreshFeatures: vi.fn(),

  compareIds: [] as string[],
  comparison: null,
  comparisonStatus: 'idle' as const,
  comparisonError: null,
  toggleCompare: vi.fn(),
  clearCompare: vi.fn(),
  runCompare: vi.fn(),
}

function mockHook(overrides: Record<string, unknown> = {}) {
  vi.mocked(usePhonology).mockReturnValue({
    ...defaultHookState,
    ...overrides,
  } as unknown as ReturnType<typeof usePhonology>)
}

afterEach(() => {
  cleanup()
})

describe('PhonologyPage', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    mockHook()
  })

  it('renders the page title', () => {
    render(<PhonologyPage />)

    expect(
      screen.getByRole('heading', { name: 'Phonetics and Phonology Lab' }),
    ).toBeInTheDocument()
  })

  it('displays the backend research notice', () => {
    render(<PhonologyPage />)

    expect(screen.getByText(inventory.notice)).toBeInTheDocument()
  })

  it('displays the consonant grapheme', () => {
    render(<PhonologyPage />)

    expect(screen.getByText('\u0628')).toBeInTheDocument()
  })

  it('displays the phonemic IPA representation', () => {
    render(<PhonologyPage />)

    expect(screen.getByText('/b/')).toBeInTheDocument()
  })

  it('displays the inventory summary', () => {
    render(<PhonologyPage />)

    expect(screen.getByText('Returned sounds')).toBeInTheDocument()
    expect(screen.getByText('Unverified records')).toBeInTheDocument()
    expect(screen.getAllByText('1')).toHaveLength(2)
  })

  it('displays the sound identifier', () => {
    render(<PhonologyPage />)

    expect(screen.getByText('msa-c-b')).toBeInTheDocument()
  })

  it('displays the exact-match search control', () => {
    render(<PhonologyPage />)

    expect(screen.getByLabelText('Exact-match search')).toBeInTheDocument()
  })

  it('submits an exact search', () => {
    render(<PhonologyPage />)

    fireEvent.change(screen.getByLabelText('Exact-match search'), {
      target: { value: 'msa-c-b' },
    })
    fireEvent.click(screen.getByRole('button', { name: 'Search' }))

    expect(defaultHookState.updateFilters).toHaveBeenCalledWith({
      q: 'msa-c-b',
    })
  })

  it('does not submit a search containing whitespace', () => {
    render(<PhonologyPage />)

    fireEvent.change(screen.getByLabelText('Exact-match search'), {
      target: { value: 'msa c b' },
    })
    fireEvent.click(screen.getByRole('button', { name: 'Search' }))

    expect(defaultHookState.updateFilters).not.toHaveBeenCalled()
  })

  it('selects a consonant when its card is clicked', () => {
    render(<PhonologyPage />)

    fireEvent.click(screen.getByRole('button', { name: /msa-c-b/ }))

    expect(defaultHookState.selectSound).toHaveBeenCalledWith('msa-c-b')
  })

  it('displays feature definitions', () => {
    render(<PhonologyPage />)

    expect(
      screen.getByRole('heading', { name: 'Feature definitions' }),
    ).toBeInTheDocument()
    expect(screen.getByText('Both lips.')).toBeInTheDocument()
  })

  it('displays the selected sound inspector', () => {
    mockHook({ selectedSound: sound, detailStatus: 'success' })

    render(<PhonologyPage />)

    expect(
      screen.getByRole('heading', { name: 'msa-c-b' }),
    ).toBeInTheDocument()
    expect(screen.getByText('Needs source verification.')).toBeInTheDocument()
  })

  it('shows vowel cards and vowel filters instead of consonant filters', () => {
    mockHook({
      filters: { kind: 'vowel', profile: 'msa', include_realizations: false },
      inventory: { ...inventory, sounds: [vowelSound] },
    })

    render(<PhonologyPage />)

    expect(screen.getByText('/a\u02d0/')).toBeInTheDocument()
    expect(screen.getByLabelText('Quality')).toBeInTheDocument()
    expect(screen.getByLabelText('Length')).toBeInTheDocument()
    expect(screen.queryByLabelText('Place')).not.toBeInTheDocument()
    expect(
      screen.queryByText('Vowel inventory not implemented'),
    ).not.toBeInTheDocument()
  })

  it('shows vowel features in the inspector', () => {
    mockHook({
      filters: { kind: 'vowel', profile: 'msa', include_realizations: false },
      selectedSound: vowelSound,
      detailStatus: 'success',
    })

    render(<PhonologyPage />)

    expect(
      screen.getByRole('heading', { name: 'msa-v-a_long' }),
    ).toBeInTheDocument()
    expect(screen.getByText('long')).toBeInTheDocument()
    expect(screen.getByText('Backness')).toBeInTheDocument()
  })

  it('displays an inventory error and retry control', () => {
    mockHook({
      inventoryStatus: 'error',
      inventoryError: 'Backend unavailable',
    })

    render(<PhonologyPage />)

    expect(screen.getByText('Backend unavailable')).toBeInTheDocument()
    expect(
      screen.getByRole('button', { name: 'Retry inventory' }),
    ).toBeInTheDocument()
  })

  it('displays an empty inventory state', () => {
    mockHook({ inventory: { ...inventory, count: 0, sounds: [] } })

    render(<PhonologyPage />)

    expect(screen.getByText('No matching sounds')).toBeInTheDocument()
  })

  it('adds a sound to the comparison', () => {
    render(<PhonologyPage />)

    fireEvent.click(screen.getByRole('button', { name: 'Compare b' }))

    expect(defaultHookState.toggleCompare).toHaveBeenCalledWith('msa-c-b')
  })

  it('disables comparing until two sounds are selected', () => {
    mockHook({ compareIds: ['msa-c-b'] })

    render(<PhonologyPage />)

    expect(
      screen.getByRole('button', { name: 'Compare selected sounds' }),
    ).toBeDisabled()
  })

  it('runs the comparison and shows differing and shared features', () => {
    mockHook({
      compareIds: ['msa-c-b', 'msa-c-m'],
      comparisonStatus: 'success',
      comparison: {
        sound_ids: ['msa-c-b', 'msa-c-m'],
        kinds: ['consonant', 'consonant'],
        comparable: true,
        shared: [
          {
            feature: 'voicing',
            values: [
              { sound_id: 'msa-c-b', value: 'voiced', description: null },
              { sound_id: 'msa-c-m', value: 'voiced', description: null },
            ],
          },
        ],
        differing: [
          {
            feature: 'manner',
            values: [
              { sound_id: 'msa-c-b', value: 'stop', description: null },
              { sound_id: 'msa-c-m', value: 'nasal', description: null },
            ],
          },
        ],
        differing_count: 1,
        unverified_count: 2,
        notice: 'Computed from provisional, unverified records.',
        notes: [],
      },
    })

    render(<PhonologyPage />)

    const button = screen.getByRole('button', { name: 'Compare selected sounds' })
    expect(button).toBeEnabled()
    fireEvent.click(button)
    expect(defaultHookState.runCompare).toHaveBeenCalled()

    const results = within(
      screen.getByRole('region', { name: 'Comparison results' }),
    )
    expect(results.getByText('manner')).toBeInTheDocument()
    expect(results.getByText('msa-c-m: nasal')).toBeInTheDocument()
    expect(results.getByText('voicing: voiced')).toBeInTheDocument()
    expect(
      results.getByText('Computed from provisional, unverified records.'),
    ).toBeInTheDocument()
  })

  it('shows a note when the sounds are not comparable', () => {
    mockHook({
      compareIds: ['msa-c-b', 'msa-v-a_long'],
      comparisonStatus: 'success',
      comparison: {
        sound_ids: ['msa-c-b', 'msa-v-a_long'],
        kinds: ['consonant', 'vowel'],
        comparable: false,
        shared: [],
        differing: [],
        differing_count: 0,
        unverified_count: 2,
        notice: 'Computed from provisional records.',
        notes: ['Consonants and vowels use different feature schemas.'],
      },
    })

    render(<PhonologyPage />)

    expect(
      screen.getByText('Consonants and vowels use different feature schemas.'),
    ).toBeInTheDocument()
    expect(screen.queryByText('Differing features')).not.toBeInTheDocument()
  })
})