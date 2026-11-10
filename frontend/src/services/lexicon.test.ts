import { beforeEach, describe, expect, it, vi } from 'vitest'

import { apiGet, apiPost } from './apiClient'
import { getEntries, getEntry, getWfgRules, resolveStem } from './lexicon'

vi.mock('./apiClient', () => ({
  apiGet: vi.fn().mockResolvedValue([]),
  apiPost: vi.fn().mockResolvedValue({}),
}))

beforeEach(() => {
  vi.mocked(apiGet).mockClear()
  vi.mocked(apiPost).mockClear()
})

describe('lexicon service', () => {
  it('lists entries without a query string by default', async () => {
    await getEntries()
    expect(apiGet).toHaveBeenCalledWith('/api/v1/lexicon/entries')
  })

  it('passes only the filters that are set', async () => {
    await getEntries({ pos: 'verb', stem_category: 'type_1' })
    expect(apiGet).toHaveBeenCalledWith(
      '/api/v1/lexicon/entries?pos=verb&stem_category=type_1',
    )
  })

  it('encodes the entry id', async () => {
    await getEntry('a/b c')
    expect(apiGet).toHaveBeenCalledWith('/api/v1/lexicon/entries/a%2Fb%20c')
  })

  it('posts a stem resolution request', async () => {
    await resolveStem({ entry_id: 'lex_x' })
    expect(apiPost).toHaveBeenCalledWith('/api/v1/lexicon/stems/resolve', { entry_id: 'lex_x' })
  })

  it('fetches WFG rules', async () => {
    await getWfgRules()
    expect(apiGet).toHaveBeenCalledWith('/api/v1/lexicon/wfg/rules')
  })
})