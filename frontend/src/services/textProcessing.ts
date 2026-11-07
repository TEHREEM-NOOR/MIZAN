import { apiGet, apiPost } from './apiClient'

export type ProfileId = 'msa' | 'quranic'

export interface TextProcessRequest {
  text: string
  profile: ProfileId
  normalization_policy: string
}

export interface CharacterInfo {
  position: number
  character: string
  code_point: string
  unicode_name: string | null
  unicode_category: string
  combining_class: number
  character_type: string
  is_arabic_letter: boolean
  is_combining_mark: boolean
  is_arabic_script: boolean
  diacritic_name: string | null
}

export interface OrthographyInfo {
  position: number
  character: string
  category: string
  family: string
  is_letter: boolean
  is_ordinary_diacritic: boolean
  is_quranic_specific: boolean
  is_arabic_punctuation: boolean
}

export interface TokenInfo {
  index: number
  text: string
  start: number
  end: number
  token_type: string
}

export interface NormalizationInfo {
  policy: string
  profile: string
  original_text: string
  normalized_text: string
  changed: boolean
  length_before: number
  length_after: number
  warnings: string[]
}

export interface ProcessingMetadata {
  processor_version: string
  profile: string
  profile_note: string
  offsets_unit: string
  character_count: number
  token_count: number
  normalization_applied: boolean
  morphological_analysis_performed: boolean
}

export interface TextProcessResponse {
  original_text: string
  profile: ProfileId
  normalization_policy: string
  normalized_text: string
  characters: CharacterInfo[]
  orthography: OrthographyInfo[]
  orthography_summary: Record<string, number>
  tokens: TokenInfo[]
  normalization: NormalizationInfo
  warnings: string[]
  metadata: ProcessingMetadata
}

export interface PolicyDefinition {
  policy: string
  kind: string
  description: string
  changes: string
  preserves: string
  reason: string
  limitations: string
  suitable_for_msa: boolean
  suitable_for_quranic: boolean
}

export interface PoliciesResponse {
  default_policy: string
  policies: PolicyDefinition[]
}

export function processText(
  request: TextProcessRequest,
): Promise<TextProcessResponse> {
  return apiPost<TextProcessResponse>('/api/v1/text/process', request)
}

export function getPolicies(): Promise<PoliciesResponse> {
  return apiGet<PoliciesResponse>('/api/v1/text/policies')
}