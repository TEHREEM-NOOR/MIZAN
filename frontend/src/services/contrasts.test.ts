import { describe, it, expect, vi, beforeEach } from 'vitest'

import { apiGet } from './apiClient'
import { getContrasts } from './contrasts'

vi.mock('./apiClient', () => ({ apiGet: vi.fn() }))

describe('contrasts service', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(apiGet).mockResolvedValue({})
  })

  it('requests all contrasts by default', async () => {
    await getContrasts()
    expect(apiGet).toHaveBeenCalledWith('/api/v1/phonology/contrasts')
  })

  it('serializes filters', async () => {
    await getContrasts({ sound_id: 'msa-c-k', status: 'unverified_example' })
    const path = vi.mocked(apiGet).mock.calls[0][0] as string
    const url = new URL(path, 'http://localhost')
    expect(url.searchParams.get('sound_id')).toBe('msa-c-k')
    expect(url.searchParams.get('status')).toBe('unverified_example')
  })
})