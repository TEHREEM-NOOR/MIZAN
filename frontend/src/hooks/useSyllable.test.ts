import { act, renderHook } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { analyzeSyllables, type AnalysisResponse } from '../services/syllable'
import { useSyllableAnalysis } from './useSyllable'

vi.mock('../services/syllable', () => ({ analyzeSyllables: vi.fn() }))

const REQ = { input_kind: 'ipa' as const, text: 'maktab', form: 'full' as const, use_inference: true }
const resp = (ipa: string) => ({ success: true, ipa }) as unknown as AnalysisResponse

describe('useSyllableAnalysis', () => {
  beforeEach(() => {
    vi.mocked(analyzeSyllables).mockReset()
  })

  it('starts idle', () => {
    const { result } = renderHook(() => useSyllableAnalysis())
    expect(result.current.status).toBe('idle')
    expect(result.current.result).toBeNull()
  })

  it('stores a successful result', async () => {
    vi.mocked(analyzeSyllables).mockResolvedValue(resp('mak.tab'))
    const { result } = renderHook(() => useSyllableAnalysis())
    await act(async () => {
      await result.current.run(REQ)
    })
    expect(result.current.status).toBe('success')
    expect(result.current.result?.ipa).toBe('mak.tab')
    expect(analyzeSyllables).toHaveBeenCalledWith(REQ)
  })

  it('reports an error message', async () => {
    vi.mocked(analyzeSyllables).mockRejectedValue(new Error('Cannot reach the backend'))
    const { result } = renderHook(() => useSyllableAnalysis())
    await act(async () => {
      await result.current.run(REQ)
    })
    expect(result.current.status).toBe('error')
    expect(result.current.error).toBe('Cannot reach the backend')
    expect(result.current.result).toBeNull()
  })

  it('clear resets everything', async () => {
    vi.mocked(analyzeSyllables).mockResolvedValue(resp('x'))
    const { result } = renderHook(() => useSyllableAnalysis())
    await act(async () => {
      await result.current.run(REQ)
    })
    act(() => result.current.clear())
    expect(result.current.status).toBe('idle')
    expect(result.current.result).toBeNull()
  })

  it('ignores a stale response', async () => {
    let resolveFirst: (v: AnalysisResponse) => void = () => {}
    vi.mocked(analyzeSyllables)
      .mockImplementationOnce(() => new Promise((r) => { resolveFirst = r }))
      .mockResolvedValueOnce(resp('second'))
    const { result } = renderHook(() => useSyllableAnalysis())
    let first: Promise<void> = Promise.resolve()
    act(() => {
      first = result.current.run(REQ)
    })
    await act(async () => {
      await result.current.run(REQ)
    })
    await act(async () => {
      resolveFirst(resp('first'))
      await first
    })
    expect(result.current.result?.ipa).toBe('second')
  })
})
