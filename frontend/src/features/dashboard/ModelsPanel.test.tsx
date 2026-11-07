import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import ModelsPanel from './ModelsPanel'
import { getModels, type ModelEntry } from '../../services/models'

vi.mock('../../services/models', () => ({ getModels: vi.fn() }))

const CAMEL: ModelEntry = {
  id: 'camel-tools',
  name: 'CAMeL Tools',
  kind: 'camel_tools',
  description: 'External partner.',
  status: 'planned',
  status_reason: 'Not implemented yet.',
  version: null,
  external: true,
  profiles: ['msa'],
  capabilities: [],
}

describe('ModelsPanel', () => {
  it('lists models as external and planned', async () => {
    vi.mocked(getModels).mockResolvedValue([CAMEL])
    render(<ModelsPanel />)
    expect(await screen.findByText('CAMeL Tools')).toBeInTheDocument()
    expect(screen.getByText('External')).toBeInTheDocument()
    expect(screen.getByText('Planned')).toBeInTheDocument()
    expect(screen.getByText('Not implemented yet.')).toBeInTheDocument()
  })

  it('shows an error when the request fails', async () => {
    vi.mocked(getModels).mockRejectedValue(new Error('Cannot reach the MIZAN backend.'))
    render(<ModelsPanel />)
    expect(await screen.findByRole('alert')).toBeInTheDocument()
  })
})