import { apiGet } from './apiClient'
import type { ProfileId, Provenance } from './phonology'

export type ContrastStatus =
  | 'verified_minimal_pair'
  | 'unverified_example'
  | 'no_example'

export type ContrastKind = 'feature_difference_only' | 'claimed_phonemic_contrast'

export interface ContrastExample {
  word_a: string
  ipa_a: string
  gloss_a: string
  word_b: string
  ipa_b: string
  gloss_b: string
  provenance: Provenance
}

export interface ContrastRecord {
  contrast_id: string
  profile: ProfileId
  sound_a_id: string
  sound_b_id: string
  kind: ContrastKind
  status: ContrastStatus
  examples: ContrastExample[]
  explanation: string | null
  provenance: Provenance
  schema_version: string
}

export interface ContrastView {
  contrast: ContrastRecord
  comparable: boolean
  differing_features: string[]
  shared_features: string[]
}

export interface ContrastStatusDefinition {
  status: ContrastStatus
  label: string
  description: string
}

export interface ContrastListResponse {
  count: number
  notice: string
  statuses: ContrastStatusDefinition[]
  contrasts: ContrastView[]
}

export interface ContrastFilters {
  sound_id?: string
  status?: ContrastStatus
  profile?: ProfileId
}

export async function getContrasts(
  filters: ContrastFilters = {},
): Promise<ContrastListResponse> {
  const params = new URLSearchParams()
  if (filters.sound_id !== undefined) params.set('sound_id', filters.sound_id)
  if (filters.status !== undefined) params.set('status', filters.status)
  if (filters.profile !== undefined) params.set('profile', filters.profile)
  const query = params.toString()
  return apiGet<ContrastListResponse>(
    `/api/v1/phonology/contrasts${query ? `?${query}` : ''}`,
  )
}