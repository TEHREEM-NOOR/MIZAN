import { act, renderHook, waitFor } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { ApiError } from '../services/apiClient'
import { processText, type TextProcessResponse } from '../services/textProcessing'
import { describeError, useTextProcessing } from './useTextProcessing'

vi.mock('../services/textProcessing', () => ({
  processText: vi.fn(),
}))

const REQUEST = { text: '\u0643', profile: 'msa' as const, normalization_policy: 'none' }

function fake(text: string): TextProcessResponse {
  return { original_text: text } as unknown as TextProcessResponse
}

afterEach(() => {
  vi.clearAllMocks()
})

describe('useTextProcessing', () => {
  it('starts idle and does not call the API by itself', () => {
    const { result } = renderHook(() => useTextProcessing())
    expect(result.current.state).toEqual({ status: 'idle' })
    expect(processText).not.toHaveBeenCalled()
  })

  it('goes loading then success when run is called', async () => {
    vi.mocked(processText).mockResolvedValue(fake('a'))
    const { result } = renderHook(() => useTextProcessing())

    act(() => {
      void result.current.run(REQUEST)
    })
    expect(result.current.state.status).toBe('loading')

    await waitFor(() => expect(result.current.state.status).toBe('success'))
    expect(processText).toHaveBeenCalledWith(REQUEST)
  })

  it('reports ApiError message and details', async () => {
    vi.mocked(processText).mockRejectedValue(
      new ApiError('Request validation failed.', 422, 'validation_error', [
        { loc: ['body', 'text'], msg: 'Text must not be empty.' },
      ]),
    )
    const { result } = renderHook(() => useTextProcessing())
    await act(async () => {
      await result.current.run(REQUEST)
    })
    expect(result.current.state).toEqual({
      status: 'error',
      message: 'Request validation failed.',
      details: ['Text must not be empty.'],
    })
  })

  it('reset returns to idle', async () => {
    vi.mocked(processText).mockResolvedValue(fake('a'))
    const { result } = renderHook(() => useTextProcessing())
    await act(async () => {
      await result.current.run(REQUEST)
    })
    act(() => result.current.reset())
    expect(result.current.state).toEqual({ status: 'idle' })
  })

  it('ignores a stale response from an earlier request', async () => {
    let resolveFirst: (value: TextProcessResponse) => void = () => {}
    vi.mocked(processText)
      .mockImplementationOnce(
        () => new Promise<TextProcessResponse>((resolve) => (resolveFirst = resolve)),
      )
      .mockResolvedValueOnce(fake('second'))

    const { result } = renderHook(() => useTextProcessing())
    let first: Promise<void> = Promise.resolve()
    act(() => {
      first = result.current.run(REQUEST)
    })
    await act(async () => {
      await result.current.run(REQUEST)
    })
    await act(async () => {
      resolveFirst(fake('first'))
      await first
    })

    const state = result.current.state
    expect(state.status).toBe('success')
    if (state.status === 'success') {
      expect(state.data.original_text).toBe('second')
    }
  })
})

describe('describeError', () => {
  it('handles plain errors and non-errors', () => {
    expect(describeError(new Error('boom'))).toEqual({ message: 'boom', details: [] })
    expect(describeError('text')).toEqual({ message: 'text', details: [] })
  })
})