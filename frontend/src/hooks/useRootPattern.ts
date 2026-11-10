import { useCallback, useRef, useState } from 'react'

import {
  analyzeForm,
  generateStems,
  type AnalysisResult,
  type AnalyzeFormRequest,
  type GenerateRequest,
  type GenerationReport,
} from '../services/rootPattern'

export type RequestStatus = 'idle' | 'loading' | 'success' | 'error'

function useRequest<Req, Res>(call: (request: Req) => Promise<Res>) {
  const [status, setStatus] = useState<RequestStatus>('idle')
  const [result, setResult] = useState<Res | null>(null)
  const [error, setError] = useState<string | null>(null)
  const requestId = useRef(0)

  const run = useCallback(
    async (request: Req) => {
      const id = ++requestId.current
      setStatus('loading')
      setError(null)
      try {
        const response = await call(request)
        if (id !== requestId.current) return
        setResult(response)
        setStatus('success')
      } catch (e) {
        if (id !== requestId.current) return
        setResult(null)
        setError(e instanceof Error ? e.message : 'An unexpected error occurred.')
        setStatus('error')
      }
    },
    [call],
  )

  const clear = useCallback(() => {
    requestId.current++
    setStatus('idle')
    setResult(null)
    setError(null)
  }, [])

  return { status, result, error, run, clear }
}

export function useGeneration() {
  return useRequest<GenerateRequest, GenerationReport>(generateStems)
}

export function useRecognition() {
  return useRequest<AnalyzeFormRequest, AnalysisResult>(analyzeForm)
}