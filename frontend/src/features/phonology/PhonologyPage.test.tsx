import '@testing-library/jest-dom/vitest'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { cleanup, fireEvent, render, screen } from '@testing-library/react'

import PhonologyPage from './PhonologyPage'
import { usePhonology } from '../../hooks/usePhonology'

vi.mock('../../hooks/usePhonology', () => ({
  usePhonology: vi.fn(),
}))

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
  provenance: {
    evidence_status: 'generalization' as const,
    verification: 'unverified' as const,
    sources: [],
    notes: 'Needs source verification.',
  },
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
}

afterEach(() => {
  cleanup()
})

describe('PhonologyPage', () => {
  beforeEach(() => {
    vi.clearAllMocks()

    vi.mocked(usePhonology).mockReturnValue(
      defaultHookState as unknown as ReturnType<typeof usePhonology>,
    )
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
    vi.mocked(usePhonology).mockReturnValue({
      ...defaultHookState,
      selectedSound: sound,
      detailStatus: 'success',
    } as unknown as ReturnType<typeof usePhonology>)

    render(<PhonologyPage />)

    expect(
      screen.getByRole('heading', { name: 'msa-c-b' }),
    ).toBeInTheDocument()
    expect(screen.getByText('Needs source verification.')).toBeInTheDocument()
  })

  it('displays the vowel inventory warning', () => {
    vi.mocked(usePhonology).mockReturnValue({
      ...defaultHookState,
      filters: { kind: 'vowel', profile: 'msa' },
      inventory: {
        ...inventory,
        count: 0,
        sounds: [],
        warnings: ['The vowel inventory is not implemented yet.'],
      },
    } as unknown as ReturnType<typeof usePhonology>)

    render(<PhonologyPage />)

    expect(
      screen.getByText('Vowel inventory not implemented'),
    ).toBeInTheDocument()
  })

  it('displays an inventory error and retry control', () => {
    vi.mocked(usePhonology).mockReturnValue({
      ...defaultHookState,
      inventoryStatus: 'error',
      inventoryError: 'Backend unavailable',
    } as unknown as ReturnType<typeof usePhonology>)

    render(<PhonologyPage />)

    expect(screen.getByText('Backend unavailable')).toBeInTheDocument()
    expect(
      screen.getByRole('button', { name: 'Retry inventory' }),
    ).toBeInTheDocument()
  })

  it('displays an empty inventory state', () => {
    vi.mocked(usePhonology).mockReturnValue({
      ...defaultHookState,
      inventory: { ...inventory, count: 0, sounds: [] },
    } as unknown as ReturnType<typeof usePhonology>)

    render(<PhonologyPage />)

    expect(screen.getByText('No matching sounds')).toBeInTheDocument()
  })
})