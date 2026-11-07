import { apiGet } from './apiClient'

export interface HealthResponse {
  status: string
  application: string
  version: string
  database: string
}

export function getHealth(): Promise<HealthResponse> {
  return apiGet<HealthResponse>('/api/v1/health')
}