import '@testing-library/jest-dom/vitest'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { cleanup, render, screen } from '@testing-library/react'

import ContrastPanel from './ContrastPanel'
import { getContrasts } from '../../services/contrasts'

vi.mock('../../services/contrasts', () => ({ getContrasts: vi.fn() }))

const provenance = {
  evidence_status: 'hypothesis' as const,
  verification: 'unverified' as const,
  sources: [],
  notes: 'Candidate example.',
}

const data = {
  count: 2,
  notice: 'Provisional contrasts.',
  statuses: [
    { status: 'unverified_example' as const, label: 'Unverified example', description: 'Not checked.' },
  ],
  contrasts: [
    {
      contrast: {
        contrast_id: 'msa-contrast-k_vs_q',
        profile: 'msa' as const,
        sound_a_id: 'msa-c-k',
        sound_b_id: 'msa-c-q',
        kind: 'feature_difference_only' as const,
        status: 'unverified_example' as const,
        examples: [
          {
            word_a: '\u0643\u0644\u0628',
            ipa_a: 'kalb',
            gloss_a: 'dog',
            word_b: '\u0642\u0644\u0628',
            ipa_b: 'qalb',
            gloss_b: 'heart',
            provenance,
          },
        ],
        explanation: 'Differ only in place.',
        provenance,
        schema_version: '1',
      },
      comparable: true,
      differing_features: ['place'],
      shared_features: ['manner', 'voicing'],
    },
    {
      contrast: {
        contrast_id: 'msa-contrast-gap',
        profile: 'msa' as const,
        sound_a_id: 'msa-v-a_short',
        sound_b_id: 'msa-v-a_long',
        kind: 'feature_difference_only' as const,
        status: 'no_example' as const,
        examples: [],
        explanation: null,
        provenance,
        schema_version: '1',
      },
      comparable: true,
      differing_features: ['length'],
      shared_features: [],
    },
  ],
}

afterEach(() => cleanup())

describe('ContrastPanel', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(getContrasts).mockResolvedValue(data)
  })

  it('shows the heading, notice and status definitions', async () => {
    render(<ContrastPanel />)
    expect(
      screen.getByRole('heading', { name: 'Phonological contrasts' }),
    ).toBeInTheDocument()
    expect(await screen.findByText('Provisional contrasts.')).toBeInTheDocument()
    expect(screen.getByText('Unverified example')).toBeInTheDocument()
  })

  it('shows computed differing features', async () => {
    render(<ContrastPanel />)
    expect(await screen.findByText('Differing features: place')).toBeInTheDocument()
  })

  it('shows example words with their transcriptions and the unverified label', async () => {
    render(<ContrastPanel />)
    expect(await screen.findByText('/kalb/')).toBeInTheDocument()
    expect(screen.getByText('/qalb/')).toBeInTheDocument()
    expect(screen.getByText('\u0643\u0644\u0628')).toBeInTheDocument()
    expect(screen.getByText(/Example: unverified/)).toBeInTheDocument()
  })

  it('shows a record without examples', async () => {
    render(<ContrastPanel />)
    expect(await screen.findByText('msa-contrast-gap')).toBeInTheDocument()
    expect(screen.getByText('Differing features: length')).toBeInTheDocument()
  })

  it('shows an error with a retry button', async () => {
    vi.mocked(getContrasts).mockRejectedValue(new Error('Backend unavailable'))
    render(<ContrastPanel />)
    expect(await screen.findByRole('alert')).toHaveTextContent('Backend unavailable')
    expect(screen.getByRole('button', { name: 'Retry contrasts' })).toBeInTheDocument()
  })
})