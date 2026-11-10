import { useCallback, useRef, useState } from 'react'

import {
  resolveStem,
  type EngineStemResult,
  type StemSelectionRequest,
} from '../services/lexicon'

export type RequestStatus = 'idle' | 'loading' | 'success' | 'error'

// Stem resolution is a user-triggered POST, so it is modelled as a request
// (idle -> loading -> success/error) rather than a load-on-mount fetch.
// Out-of-date responses are discarded.
export function useStemResolution() {
  const [status, setStatus] = useState<RequestStatus>('idle')
  const [result, setResult] = useState<EngineStemResult | null>(null)
  const [error, setError] = useState<string | null>(null)
  const requestId = useRef(0)

  const run = useCallback(async (request: StemSelectionRequest) => {
    const id = ++requestId.current
    setStatus('loading')
    setError(null)
    try {
      const response = await resolveStem(request)
      if (id !== requestId.current) return
      setResult(response)
      setStatus('success')
    } catch (e) {
      if (id !== requestId.current) return
      setResult(null)
      setError(e instanceof Error ? e.message : 'An unexpected error occurred.')
      setStatus('error')
    }
  }, [])

  const clear = useCallback(() => {
    requestId.current++
    setStatus('idle')
    setResult(null)
    setError(null)
  }, [])

  return { status, result, error, run, clear }
}