import { apiGet } from './apiClient'

export interface ProfileResource {
  name: string
  status: string
  note: string | null
}

export interface ProfileDefinition {
  id: string
  name: string
  arabic_name: string
  description: string
  version: string
  status: string
  default_normalization_policy: string
  resources: ProfileResource[]
  limitations: string[]
}

export function getProfiles(): Promise<ProfileDefinition[]> {
  return apiGet<ProfileDefinition[]>('/api/v1/profiles')
}