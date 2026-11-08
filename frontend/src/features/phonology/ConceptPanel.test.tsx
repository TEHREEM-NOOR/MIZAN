import '@testing-library/jest-dom/vitest'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { cleanup, render, screen } from '@testing-library/react'

import ConceptPanel from './ConceptPanel'
import { getConcepts } from '../../services/knowledge'

vi.mock('../../services/knowledge', () => ({ getConcepts: vi.fn() }))

const data = {
  count: 1,
  notice: 'Provisional definitions.',
  concepts: [
    {
      concept_id: 'kb-place_of_articulation',
      term: 'Place of articulation',
      arabic_term: '\u0627\u0644\u0645\u062e\u0631\u062c',
      definition: 'Where the constriction is made.',
      explanation: null,
      example_sound_ids: ['msa-c-k'],
      related: ['kb-voicing'],
      profile: 'msa' as const,
      limitations: 'Descriptions differ.',
      provenance: {
        evidence_status: 'generalization' as const,
        verification: 'unverified' as const,
        sources: [],
        notes: null,
      },
      schema_version: '1',
    },
  ],
}

afterEach(() => cleanup())

describe('ConceptPanel', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(getConcepts).mockResolvedValue(data)
  })

  it('shows the heading and notice', async () => {
    render(<ConceptPanel />)
    expect(
      screen.getByRole('heading', { name: 'Linguistic concepts' }),
    ).toBeInTheDocument()
    expect(await screen.findByText('Provisional definitions.')).toBeInTheDocument()
  })

  it('shows the term, Arabic term and definition', async () => {
    render(<ConceptPanel />)
    expect(
      await screen.findByRole('heading', { name: 'Place of articulation' }),
    ).toBeInTheDocument()
    expect(screen.getByText('\u0627\u0644\u0645\u062e\u0631\u062c')).toBeInTheDocument()
    expect(screen.getByText('Where the constriction is made.')).toBeInTheDocument()
  })

  it('shows limitations and the unverified label', async () => {
    render(<ConceptPanel />)
    expect(await screen.findByText('Limitations: Descriptions differ.')).toBeInTheDocument()
    expect(screen.getByText('Evidence: generalization; unverified')).toBeInTheDocument()
  })

  it('shows an error with a retry button', async () => {
    vi.mocked(getConcepts).mockRejectedValue(new Error('Backend unavailable'))
    render(<ConceptPanel />)
    expect(await screen.findByRole('alert')).toHaveTextContent('Backend unavailable')
    expect(screen.getByRole('button', { name: 'Retry concepts' })).toBeInTheDocument()
  })
})