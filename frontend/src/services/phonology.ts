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

export type VowelQuality = 'a' | 'i' | 'u'
export type VowelLength = 'short' | 'long'
export type VowelHeight = 'high' | 'low'
export type VowelBackness = 'front' | 'central' | 'back'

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

export interface VowelFeatures {
  quality: VowelQuality
  length: VowelLength
  height: VowelHeight
  backness: VowelBackness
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

export interface Vowel {
  sound_id: string
  kind: 'vowel'
  profile: ProfileId
  ipa: string
  graphemes: string[]
  features: VowelFeatures
  realizations: Realization[]
  explanation: string | null
  provenance: Provenance
  schema_version: string
}

export type Sound = Consonant | Vowel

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
  sounds: Sound[]
}

export interface FeaturesResponse {
  features: FeatureDefinition[]
}

export interface FeatureValueRef {
  sound_id: string
  value: string
  description: string | null
}

export interface FeatureComparison {
  feature: string
  values: FeatureValueRef[]
}

export interface ComparisonResponse {
  sound_ids: string[]
  kinds: SoundKind[]
  comparable: boolean
  shared: FeatureComparison[]
  differing: FeatureComparison[]
  differing_count: number
  unverified_count: number
  notice: string
  notes: string[]
}

export interface SoundFilters {
  kind?: SoundKind
  profile?: ProfileId
  place?: Place
  manner?: Manner
  voicing?: Voicing
  pharyngealized?: boolean
  quality?: VowelQuality
  length?: VowelLength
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
  if (filters.quality !== undefined) params.set('quality', filters.quality)
  if (filters.length !== undefined) params.set('length', filters.length)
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

export async function getSound(soundId: string): Promise<Sound> {
  return apiGet<Sound>(
    `/api/v1/phonology/sounds/${encodeURIComponent(soundId)}`,
  )
}

export async function getFeatures(
  kind: SoundKind = 'consonant',
): Promise<FeaturesResponse> {
  const path =
    kind === 'vowel'
      ? '/api/v1/phonology/features?kind=vowel'
      : '/api/v1/phonology/features'
  return apiGet<FeaturesResponse>(path)
}

export async function compareSounds(
  ids: string[],
): Promise<ComparisonResponse> {
  const params = new URLSearchParams()
  for (const id of ids) params.append('ids', id)
  return apiGet<ComparisonResponse>(
    `/api/v1/phonology/compare?${params.toString()}`,
  )
}