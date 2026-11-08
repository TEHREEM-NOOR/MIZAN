import { describe, it, expect, vi, beforeEach } from 'vitest'

import { apiGet } from './apiClient'
import { getConcepts } from './knowledge'

vi.mock('./apiClient', () => ({ apiGet: vi.fn() }))

describe('knowledge service', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(apiGet).mockResolvedValue({})
  })

  it('requests all concepts by default', async () => {
    await getConcepts()
    expect(apiGet).toHaveBeenCalledWith('/api/v1/knowledge/concepts')
  })

  it('encodes the search term', async () => {
    await getConcepts('Place of articulation')
    expect(apiGet).toHaveBeenCalledWith(
      '/api/v1/knowledge/concepts?q=Place%20of%20articulation',
    )
  })
})