const BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8010'
).replace(/\/$/, '')

export class ApiError extends Error {
  status: number
  code: string

  constructor(message: string, status: number, code: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
  }
}

export async function apiGet<T>(path: string): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${BASE_URL}${path}`, {
      headers: { Accept: 'application/json' },
    })
  } catch {
    throw new ApiError(
      'Cannot reach the MIZAN backend. Check that it is running.',
      0,
      'network_error',
    )
  }

  if (!response.ok) {
    let message = `Request failed (HTTP ${response.status}).`
    let code = 'http_error'
    try {
      const body = await response.json()
      if (body?.error) {
        message = body.error.message
        code = body.error.code
      }
    } catch {
      // The body was not JSON; keep the generic message.
    }
    throw new ApiError(message, response.status, code)
  }

  return (await response.json()) as T
}