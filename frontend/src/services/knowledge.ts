import { apiGet } from './apiClient'
import type { ProfileId, Provenance } from './phonology'

export interface Concept {
  concept_id: string
  term: string
  arabic_term: string | null
  definition: string
  explanation: string | null
  example_sound_ids: string[]
  related: string[]
  profile: ProfileId
  limitations: string | null
  provenance: Provenance
  schema_version: string
}

export interface ConceptListResponse {
  count: number
  notice: string
  concepts: Concept[]
}

export async function getConcepts(q?: string): Promise<ConceptListResponse> {
  const query = q ? `?q=${encodeURIComponent(q)}` : ''
  return apiGet<ConceptListResponse>(`/api/v1/knowledge/concepts${query}`)
}