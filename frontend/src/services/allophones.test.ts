import { describe, it, expect, vi, beforeEach } from 'vitest'

import { apiGet } from './apiClient'
import { getAllophones } from './allophones'

vi.mock('./apiClient', () => ({ apiGet: vi.fn() }))

describe('allophones service', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(apiGet).mockResolvedValue({})
  })

  it('requests all records by default', async () => {
    await getAllophones()
    expect(apiGet).toHaveBeenCalledWith('/api/v1/phonology/allophones')
  })

  it('serializes filters', async () => {
    await getAllophones({ phoneme_id: 'msa-c-q', status: 'profile_specific' })
    const path = vi.mocked(apiGet).mock.calls[0][0] as string
    const url = new URL(path, 'http://localhost')
    expect(url.searchParams.get('phoneme_id')).toBe('msa-c-q')
    expect(url.searchParams.get('status')).toBe('profile_specific')
  })
})