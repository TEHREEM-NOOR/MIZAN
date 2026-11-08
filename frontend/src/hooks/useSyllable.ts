import { useCallback, useRef, useState } from 'react'

import {
  analyzeSyllables,
  type AnalysisResponse,
  type AnalyzeRequest,
} from '../services/syllable'

export type SyllableRequestStatus = 'idle' | 'loading' | 'success' | 'error'

export function useSyllableAnalysis() {
  const [status, setStatus] = useState<SyllableRequestStatus>('idle')
  const [result, setResult] = useState<AnalysisResponse | null>(null)
  const [error, setError] = useState<string | null>(null)
  const requestId = useRef(0)

  const run = useCallback(async (request: AnalyzeRequest) => {
    const id = ++requestId.current
    setStatus('loading')
    setError(null)
    try {
      const response = await analyzeSyllables(request)
      if (id !== requestId.current) return
      setResult(response)
      setStatus('success')
    } catch (e) {
      if (id !== requestId.current) return
      setResult(null)
      setError(
        e instanceof Error
          ? e.message
          : 'An unexpected error occurred during analysis.',
      )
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
