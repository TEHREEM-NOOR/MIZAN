import '@testing-library/jest-dom/vitest'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { cleanup, render, screen } from '@testing-library/react'

import AllophonePanel from './AllophonePanel'
import { getAllophones } from '../../services/allophones'

vi.mock('../../services/allophones', () => ({ getAllophones: vi.fn() }))

const provenance = {
  evidence_status: 'profile_specific' as const,
  verification: 'unverified' as const,
  sources: [],
  notes: 'Needs a source.',
}

const data = {
  count: 2,
  notice: 'Provisional records.',
  statuses: [
    { status: 'profile_specific' as const, label: 'Profile-specific observation', description: 'Seen in some varieties.' },
    { status: 'unimplemented' as const, label: 'Unimplemented', description: 'Not modeled.' },
  ],
  allophones: [
    {
      allophone_id: 'msa-allo-q_glottal_stop',
      phoneme_id: 'msa-c-q',
      phonetic: '\u0294',
      kind: 'dialectal_variant' as const,
      status: 'profile_specific' as const,
      profile: 'msa' as const,
      condition: null,
      explanation: 'Glottal stop realization.',
      provenance,
      schema_version: '1',
    },
    {
      allophone_id: 'msa-allo-gap',
      phoneme_id: 'msa-c-t_emph',
      phonetic: null,
      kind: 'unspecified' as const,
      status: 'unimplemented' as const,
      profile: 'msa' as const,
      condition: 'Near emphatics',
      explanation: null,
      provenance,
      schema_version: '1',
    },
  ],
}

afterEach(() => cleanup())

describe('AllophonePanel', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(getAllophones).mockResolvedValue(data)
  })

  it('shows the heading and status definitions', async () => {
    render(<AllophonePanel />)
    expect(
      screen.getByRole('heading', { name: 'Phonemes and allophones' }),
    ).toBeInTheDocument()
    expect(await screen.findByText('Profile-specific observation')).toBeInTheDocument()
    expect(screen.getByText('Provisional records.')).toBeInTheDocument()
  })

  it('shows the phonetic variant separately from the phoneme', async () => {
    render(<AllophonePanel />)
    expect(
      await screen.findByText('Phoneme msa-c-q \u2192 [\u0294]'),
    ).toBeInTheDocument()
  })

  it('marks an unimplemented record as not modeled', async () => {
    render(<AllophonePanel />)
    expect(
      await screen.findByText('Phoneme msa-c-t_emph (nothing modeled)'),
    ).toBeInTheDocument()
  })

  it('shows an error with a retry button', async () => {
    vi.mocked(getAllophones).mockRejectedValue(new Error('Backend unavailable'))
    render(<AllophonePanel />)
    expect(await screen.findByRole('alert')).toHaveTextContent('Backend unavailable')
    expect(screen.getByRole('button', { name: 'Retry allophones' })).toBeInTheDocument()
  })
})