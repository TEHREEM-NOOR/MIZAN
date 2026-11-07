import { apiGet } from './apiClient'

export interface Capability {
  name: string
  status: string
  note: string | null
}

export interface ModelEntry {
  id: string
  name: string
  kind: string
  description: string
  status: string
  status_reason: string | null
  version: string | null
  external: boolean
  profiles: string[]
  capabilities: Capability[]
}

export function getModels(): Promise<ModelEntry[]> {
  return apiGet<ModelEntry[]>('/api/v1/models')
}