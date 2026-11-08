import { describe, it, expect, vi, beforeEach } from 'vitest'

import { apiGet } from './apiClient'
import { compareSounds, getFeatures, getSound, getSounds } from './phonology'

vi.mock('./apiClient', () => ({
  apiGet: vi.fn(),
}))

function lastUrl(): URL {
  const path = vi.mocked(apiGet).mock.calls[0][0] as string
  return new URL(path, 'http://localhost')
}

describe('phonology service', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(apiGet).mockResolvedValue({})
  })

  it('requests the default inventory endpoint', async () => {
    await getSounds()
    expect(apiGet).toHaveBeenCalledWith('/api/v1/phonology/sounds')
  })

  it('serializes multiple filters', async () => {
    await getSounds({
      kind: 'consonant',
      profile: 'msa',
      place: 'bilabial',
      manner: 'stop',
      voicing: 'voiced',
    })
    const url = lastUrl()
    expect(url.pathname).toBe('/api/v1/phonology/sounds')
    expect(url.searchParams.get('kind')).toBe('consonant')
    expect(url.searchParams.get('profile')).toBe('msa')
    expect(url.searchParams.get('place')).toBe('bilabial')
    expect(url.searchParams.get('manner')).toBe('stop')
    expect(url.searchParams.get('voicing')).toBe('voiced')
  })

  it('serializes vowel filters', async () => {
    await getSounds({ kind: 'vowel', quality: 'a', length: 'long' })
    const url = lastUrl()
    expect(url.searchParams.get('kind')).toBe('vowel')
    expect(url.searchParams.get('quality')).toBe('a')
    expect(url.searchParams.get('length')).toBe('long')
  })

  it('preserves false boolean filters', async () => {
    await getSounds({ pharyngealized: false, include_realizations: false })
    const url = lastUrl()
    expect(url.searchParams.get('pharyngealized')).toBe('false')
    expect(url.searchParams.get('include_realizations')).toBe('false')
  })

  it('serializes exact search', async () => {
    await getSounds({ q: 'msa-c-b' })
    expect(lastUrl().searchParams.get('q')).toBe('msa-c-b')
  })

  it('requests an individual sound', async () => {
    await getSound('msa-c-b')
    expect(apiGet).toHaveBeenCalledWith('/api/v1/phonology/sounds/msa-c-b')
  })

  it('encodes sound identifiers', async () => {
    await getSound('msa-c-name with space')
    expect(apiGet).toHaveBeenCalledWith(
      '/api/v1/phonology/sounds/msa-c-name%20with%20space',
    )
  })

  it('requests consonant feature definitions by default', async () => {
    await getFeatures()
    expect(apiGet).toHaveBeenCalledWith('/api/v1/phonology/features')
  })

  it('requests vowel feature definitions', async () => {
    await getFeatures('vowel')
    expect(apiGet).toHaveBeenCalledWith('/api/v1/phonology/features?kind=vowel')
  })

  it('requests a comparison with repeated ids', async () => {
    await compareSounds(['msa-c-k', 'msa-c-q'])
    const url = lastUrl()
    expect(url.pathname).toBe('/api/v1/phonology/compare')
    expect(url.searchParams.getAll('ids')).toEqual(['msa-c-k', 'msa-c-q'])
  })

  it('propagates API errors', async () => {
    vi.mocked(apiGet).mockRejectedValue(new Error('Backend unavailable'))
    await expect(getSounds()).rejects.toThrow('Backend unavailable')
  })
})