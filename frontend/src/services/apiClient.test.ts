import { afterEach, describe, expect, it, vi } from 'vitest'
import { ApiError, apiGet } from './apiClient'

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('apiGet', () => {
  it('returns parsed JSON on success', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(new Response(JSON.stringify({ a: 1 }), { status: 200 })),
    )
    expect(await apiGet('/x')).toEqual({ a: 1 })
  })

  it('maps the backend error shape to ApiError', async () => {
    const body = { error: { code: 'http_error', message: 'Unknown engine' } }
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(new Response(JSON.stringify(body), { status: 404 })),
    )
    await expect(apiGet('/x')).rejects.toMatchObject({
      status: 404,
      code: 'http_error',
      message: 'Unknown engine',
    })
  })

  it('handles a non-JSON error body', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(new Response('oops', { status: 502 })),
    )
    await expect(apiGet('/x')).rejects.toMatchObject({ status: 502, code: 'http_error' })
  })

  it('reports an unreachable backend as network_error', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('Failed to fetch')))
    const error = await apiGet('/x').catch((e: unknown) => e)
    expect(error).toBeInstanceOf(ApiError)
    expect(error).toMatchObject({ status: 0, code: 'network_error' })
  })
})