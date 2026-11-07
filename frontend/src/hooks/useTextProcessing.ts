import { useCallback, useRef, useState } from 'react'

import { ApiError } from '../services/apiClient'
import {
  processText,
  type TextProcessRequest,
  type TextProcessResponse,
} from '../services/textProcessing'

export type ProcessingState =
  | { status: 'idle' }
  | { status: 'loading' }
  | { status: 'success'; data: TextProcessResponse }
  | { status: 'error'; message: string; details: string[] }

export function describeError(error: unknown): {
  message: string
  details: string[]
} {
  if (error instanceof ApiError) {
    return { message: error.message, details: error.details.map((d) => d.msg) }
  }
  return {
    message: error instanceof Error ? error.message : String(error),
    details: [],
  }
}

// Runs only when `run` is called (for example on a button click), unlike
// useApi, which fetches when the component loads.
export function useTextProcessing() {
  const [state, setState] = useState<ProcessingState>({ status: 'idle' })
  const latest = useRef(0)

  const run = useCallback(async (request: TextProcessRequest) => {
    const id = ++latest.current
    setState({ status: 'loading' })
    try {
      const data = await processText(request)
      if (id === latest.current) setState({ status: 'success', data })
    } catch (error) {
      if (id === latest.current) {
        setState({ status: 'error', ...describeError(error) })
      }
    }
  }, [])

  const reset = useCallback(() => {
    latest.current++
    setState({ status: 'idle' })
  }, [])

  return { state, run, reset }
}