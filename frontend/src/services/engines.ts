import { apiGet } from './apiClient'
import type { Capability } from './models'

export interface EngineEntry {
  id: string
  name: string
  description: string
  status: string
  status_reason: string | null
  capabilities: Capability[]
}

export function getEngines(): Promise<EngineEntry[]> {
  return apiGet<EngineEntry[]>('/api/v1/engines')
}