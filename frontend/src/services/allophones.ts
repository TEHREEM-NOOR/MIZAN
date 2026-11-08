import { apiGet } from './apiClient'
import type { ProfileId, Provenance } from './phonology'

export type AllophoneStatus =
  | 'documented_rule'
  | 'profile_specific'
  | 'hypothesis'
  | 'unimplemented'

export type RelationKind = 'allophone' | 'dialectal_variant' | 'unspecified'

export interface AllophoneRecord {
  allophone_id: string
  phoneme_id: string
  phonetic: string | null
  kind: RelationKind
  status: AllophoneStatus
  profile: ProfileId
  condition: string | null
  explanation: string | null
  provenance: Provenance
  schema_version: string
}

export interface StatusDefinition {
  status: AllophoneStatus
  label: string
  description: string
}

export interface AllophoneListResponse {
  count: number
  notice: string
  statuses: StatusDefinition[]
  allophones: AllophoneRecord[]
}

export interface AllophoneFilters {
  phoneme_id?: string
  status?: AllophoneStatus
  profile?: ProfileId
}

export async function getAllophones(
  filters: AllophoneFilters = {},
): Promise<AllophoneListResponse> {
  const params = new URLSearchParams()
  if (filters.phoneme_id !== undefined) params.set('phoneme_id', filters.phoneme_id)
  if (filters.status !== undefined) params.set('status', filters.status)
  if (filters.profile !== undefined) params.set('profile', filters.profile)
  const query = params.toString()
  return apiGet<AllophoneListResponse>(
    `/api/v1/phonology/allophones${query ? `?${query}` : ''}`,
  )
}