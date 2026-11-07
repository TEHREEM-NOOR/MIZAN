import { apiGet } from './apiClient'

export type SoundKind = 'consonant' | 'vowel'
export type ProfileId = 'msa' | 'quranic'

export type Place =
  | 'bilabial'
  | 'labiodental'
  | 'dental'
  | 'alveolar'
  | 'postalveolar'
  | 'palatal'
  | 'velar'
  | 'labiovelar'
  | 'uvular'
  | 'pharyngeal'
  | 'glottal'

export type Manner =
  | 'stop'
  | 'fricative'
  | 'affricate'
  | 'nasal'
  | 'trill'
  | 'lateral'
  | 'approximant'

export type Voicing = 'voiceless' | 'voiced'

export type EvidenceStatus =
  | 'source_supported'
  | 'generalization'
  | 'profile_specific'
  | 'hypothesis'
  | 'engineering_assumption'

export type VerificationStatus = 'unverified' | 'source_checked'

export interface SourceRef {
  title: string
  author: string | null
  year: number | null
  locator: string | null
  identifier: string | null
}

export interface Provenance {
  evidence_status: EvidenceStatus
  verification: VerificationStatus
  sources: SourceRef[]
  notes: string | null
}

export interface ConsonantFeatures {
  place: Place
  manner: Manner
  voicing: Voicing
  pharyngealized: boolean
}

export interface Realization {
  phonetic: string
  profile: ProfileId
  context_note: string | null
  provenance: Provenance
}

export interface Consonant {
  sound_id: string
  kind: 'consonant'
  profile: ProfileId
  ipa: string
  graphemes: string[]
  features: ConsonantFeatures
  realizations: Realization[]
  explanation: string | null
  provenance: Provenance
  schema_version: string
}

export interface FeatureValueDefinition {
  feature: string
  value: string
  description: string
  provenance: Provenance
}

export interface FeatureDefinition {
  feature: string
  kind: 'categorical' | 'boolean'
  values: FeatureValueDefinition[]
}

export interface SoundListResponse {
  count: number
  unverified_count: number
  notice: string
  warnings: string[]
  sounds: Consonant[]
}

export interface FeaturesResponse {
  features: FeatureDefinition[]
}

export interface SoundFilters {
  kind?: SoundKind
  profile?: ProfileId
  place?: Place
  manner?: Manner
  voicing?: Voicing
  pharyngealized?: boolean
  q?: string
  include_realizations?: boolean
}

function buildSoundQuery(filters: SoundFilters = {}): string {
  const params = new URLSearchParams()

  if (filters.kind !== undefined) params.set('kind', filters.kind)
  if (filters.profile !== undefined) params.set('profile', filters.profile)
  if (filters.place !== undefined) params.set('place', filters.place)
  if (filters.manner !== undefined) params.set('manner', filters.manner)
  if (filters.voicing !== undefined) params.set('voicing', filters.voicing)
  if (filters.pharyngealized !== undefined) {
    params.set('pharyngealized', String(filters.pharyngealized))
  }
  if (filters.q !== undefined && filters.q.length > 0) {
    params.set('q', filters.q)
  }
  if (filters.include_realizations !== undefined) {
    params.set('include_realizations', String(filters.include_realizations))
  }

  const query = params.toString()
  return query ? `?${query}` : ''
}

export async function getSounds(
  filters: SoundFilters = {},
): Promise<SoundListResponse> {
  return apiGet<SoundListResponse>(
    `/api/v1/phonology/sounds${buildSoundQuery(filters)}`,
  )
}

export async function getSound(soundId: string): Promise<Consonant> {
  return apiGet<Consonant>(
    `/api/v1/phonology/sounds/${encodeURIComponent(soundId)}`,
  )
}

export async function getFeatures(): Promise<FeaturesResponse> {
  return apiGet<FeaturesResponse>('/api/v1/phonology/features')
}