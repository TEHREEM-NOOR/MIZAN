import { beforeEach, describe, expect, it, vi } from 'vitest'

import { apiGet, apiPost } from './apiClient'
import { analyzeSyllables, getSyllableRules } from './syllable'

vi.mock('./apiClient', () => ({ apiGet: vi.fn(), apiPost: vi.fn() }))

describe('syllable service', () => {
  beforeEach(() => {
    vi.mocked(apiGet).mockReset()
    vi.mocked(apiPost).mockReset()
  })

  it('posts the request unchanged to the analyze endpoint', async () => {
    vi.mocked(apiPost).mockResolvedValue({ success: true })
    const request = {
      input_kind: 'arabic' as const,
      text: '\u0645\u064e\u0643\u0652\u062a\u064e\u0628\u0652',
      form: 'pause' as const,
      use_inference: false,
    }
    await analyzeSyllables(request)
    expect(apiPost).toHaveBeenCalledWith('/api/v1/syllable/analyze', request)
  })

  it('gets the rules endpoint', async () => {
    vi.mocked(apiGet).mockResolvedValue({ rules: [] })
    await getSyllableRules()
    expect(apiGet).toHaveBeenCalledWith('/api/v1/syllable/rules')
  })

  it('propagates errors', async () => {
    vi.mocked(apiPost).mockRejectedValue(new Error('boom'))
    await expect(
      analyzeSyllables({ input_kind: 'ipa', text: 'x', form: 'full', use_inference: true }),
    ).rejects.toThrow('boom')
  })
})
