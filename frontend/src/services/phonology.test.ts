
import { describe, it, expect, vi, beforeEach } from 'vitest'

import { apiGet } from './apiClient'
import {
  getSounds,
  getSound,
  getFeatures,
} from './phonology'

vi.mock('./apiClient', () => ({
  apiGet: vi.fn(),
}))

describe('phonology service', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(apiGet).mockResolvedValue({})
  })

  it('requests the default inventory endpoint', async () => {
    await getSounds()

    expect(apiGet).toHaveBeenCalledWith(
      '/api/v1/phonology/sounds',
    )
  })

  it('serializes multiple filters', async () => {
    await getSounds({
      kind: 'consonant',
      profile: 'msa',
      place: 'bilabial',
      manner: 'stop',
      voicing: 'voiced',
    })

    const path = vi.mocked(apiGet).mock.calls[0][0] as string
    const url = new URL(path, 'http://localhost')

    expect(url.pathname).toBe('/api/v1/phonology/sounds')
    expect(url.searchParams.get('kind')).toBe('consonant')
    expect(url.searchParams.get('profile')).toBe('msa')
    expect(url.searchParams.get('place')).toBe('bilabial')
    expect(url.searchParams.get('manner')).toBe('stop')
    expect(url.searchParams.get('voicing')).toBe('voiced')
  })

  it('preserves false boolean filters', async () => {
    await getSounds({
      pharyngealized: false,
      include_realizations: false,
    })

    const path = vi.mocked(apiGet).mock.calls[0][0] as string
    const url = new URL(path, 'http://localhost')

    expect(url.searchParams.get('pharyngealized')).toBe('false')
    expect(url.searchParams.get('include_realizations')).toBe('false')
  })

  it('serializes exact search', async () => {
    await getSounds({
      q: 'msa-c-b',
    })

    const path = vi.mocked(apiGet).mock.calls[0][0] as string
    const url = new URL(path, 'http://localhost')

    expect(url.searchParams.get('q')).toBe('msa-c-b')
  })

  it('requests an individual sound', async () => {
    await getSound('msa-c-b')

    expect(apiGet).toHaveBeenCalledWith(
      '/api/v1/phonology/sounds/msa-c-b',
    )
  })

  it('encodes sound identifiers', async () => {
    await getSound('msa-c-name with space')

    expect(apiGet).toHaveBeenCalledWith(
      '/api/v1/phonology/sounds/msa-c-name%20with%20space',
    )
  })

  it('requests feature definitions', async () => {
    await getFeatures()

    expect(apiGet).toHaveBeenCalledWith(
      '/api/v1/phonology/features',
    )
  })

  it('propagates API errors', async () => {
    vi.mocked(apiGet).mockRejectedValue(
      new Error('Backend unavailable'),
    )

    await expect(getSounds()).rejects.toThrow(
      'Backend unavailable',
    )
  })
})
