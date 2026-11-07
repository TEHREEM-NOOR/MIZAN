const BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8010'
).replace(/\/$/, '')

export interface ApiErrorDetail {
  loc: (string | number)[]
  msg: string
}

export class ApiError extends Error {
  status: number
  code: string
  details: ApiErrorDetail[]

  constructor(
    message: string,
    status: number,
    code: string,
    details: ApiErrorDetail[] = [],
  ) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
    this.details = details
  }
}

async function parseError(response: Response): Promise<ApiError> {
  let message = `Request failed (HTTP ${response.status}).`
  let code = 'http_error'
  let details: ApiErrorDetail[] = []
  try {
    const body = await response.json()
    if (body?.error) {
      message = body.error.message
      code = body.error.code
      if (Array.isArray(body.error.details)) details = body.error.details
    }
  } catch {
    // The body was not JSON; keep the generic message.
  }
  return new ApiError(message, response.status, code, details)
}

const NETWORK_MESSAGE =
  'Cannot reach the MIZAN backend. Check that it is running.'

export async function apiGet<T>(path: string): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${BASE_URL}${path}`, {
      headers: { Accept: 'application/json' },
    })
  } catch {
    throw new ApiError(NETWORK_MESSAGE, 0, 'network_error')
  }

  if (!response.ok) throw await parseError(response)

  return (await response.json()) as T
}

export async function apiPost<T>(path: string, body: unknown): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${BASE_URL}${path}`, {
      method: 'POST',
      headers: {
        Accept: 'application/json',
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(body),
    })
  } catch {
    throw new ApiError(NETWORK_MESSAGE, 0, 'network_error')
  }

  if (!response.ok) throw await parseError(response)

  return (await response.json()) as T
}