import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import ProfilesPanel from './ProfilesPanel'
import { getProfiles, type ProfileDefinition } from '../../services/profiles'

vi.mock('../../services/profiles', () => ({ getProfiles: vi.fn() }))

const MSA: ProfileDefinition = {
  id: 'msa',
  name: 'Modern Standard Arabic',
  arabic_name: 'العربية الفصحى الحديثة',
  description: 'First profile.',
  version: '0.1.0',
  status: 'in_development',
  default_normalization_policy: 'none',
  resources: [{ name: 'Root lexicon', status: 'not_started', note: null }],
  limitations: ['No rules implemented.'],
}

describe('ProfilesPanel', () => {
  it('shows a loading message first', () => {
    vi.mocked(getProfiles).mockReturnValue(new Promise(() => {}))
    render(<ProfilesPanel />)
    expect(screen.getByRole('status')).toHaveTextContent('Loading profiles')
  })

  it('renders profiles with honest status labels and limitations', async () => {
    vi.mocked(getProfiles).mockResolvedValue([MSA])
    render(<ProfilesPanel />)
    expect(await screen.findByText('Modern Standard Arabic')).toBeInTheDocument()
    expect(screen.getByText('In development')).toBeInTheDocument()
    expect(screen.getByText('Not started')).toBeInTheDocument()
    expect(screen.getByText('No rules implemented.')).toBeInTheDocument()
  })

  it('shows an error and recovers on Retry', async () => {
    vi.mocked(getProfiles)
      .mockRejectedValueOnce(new Error('Cannot reach the MIZAN backend.'))
      .mockResolvedValue([MSA])
    render(<ProfilesPanel />)
    expect(await screen.findByRole('alert')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Retry' }))
    expect(await screen.findByText('Modern Standard Arabic')).toBeInTheDocument()
  })
})