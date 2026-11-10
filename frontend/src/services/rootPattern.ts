import { apiGet, apiPost } from './apiClient'

export type StemType =
  | 'perfective_active'
  | 'perfective_passive'
  | 'imperfective_active'
  | 'imperfective_passive'
  | 'imperative'
export type LexicalVowel = 'a' | 'i' | 'u'
export type Severity = 'error' | 'warning'

export interface Issue {
  code: string
  message: string
  severity: Severity
}

export interface Root {
  radicals: string[]
  root_class: string
  profile: string
}

export interface RuleApplication {
  step: number
  rule_id: string
  description: string
  before: string
  after: string
}

export interface DerivedStem {
  root: Root
  measure_id: string
  stem_type: StemType
  underlying: string
  surface: string
  operations: RuleApplication[]
}

export interface StemResult {
  success: boolean
  stem: DerivedStem | null
  issues: Issue[]
  notice: string
  all_rules_unverified: boolean
}

export interface GenerationEntry {
  stem_type: StemType
  features: Record<string, string>
  result: StemResult
}

export interface GenerationReport {
  root: Root
  measure_id: string
  entries: GenerationEntry[]
  notice: string
  all_rules_unverified: boolean
}

export interface AnalysisCandidate {
  root: Root
  measure_id: string
  stem_type: StemType
  lexical_vowel: string | null
  surface: string
  features: Record<string, string>
  explanation: string
}

export interface RejectedCandidate {
  measure_id: string
  stem_type: StemType
  code: string
  message: string
}

export interface AnalysisResult {
  success: boolean
  input: string
  candidates: AnalysisCandidate[]
  rejected: RejectedCandidate[]
  ambiguous: boolean
  issues: Issue[]
  notice: string
  all_rules_unverified: boolean
}

export interface RootClassification {
  success: boolean
  radicals: string[]
  arity: number
  root_class: string
  properties: string[]
  weak_positions: number[]
  hamza_positions: number[]
  is_mixed: boolean
  rules_applied: string[]
  issues: Issue[]
  notice: string
  all_rules_unverified: boolean
}

export interface SurfaceOperationSummary {
  operation: string
  stem_types: string[]
  evidence_status: string
  description: string
}

export interface MeasureSummary {
  measure_id: string
  arity: number
  variety: string
  msa_status: string
  engine_enabled: boolean
  generation_available: boolean
  stem_types: string[]
  notations: Record<string, string>
  surface_operations: SurfaceOperationSummary[]
  unresolved: string[]
  notes: string[]
  evidence_status: string
  verification: string
}

export interface MeasuresResponse {
  measures: MeasureSummary[]
  notice: string
  all_rules_unverified: boolean
}

export interface GenerateRequest {
  radicals: string[]
  measure_id: string
  lexical_vowel?: LexicalVowel
  acknowledge_unverified: boolean
}

export interface AnalyzeFormRequest {
  text: string
  acknowledge_unverified: boolean
}

const BASE = '/api/v1/root-pattern'

export function getMeasures(): Promise<MeasuresResponse> {
  return apiGet<MeasuresResponse>(`${BASE}/measures`)
}

export function classifyRoot(radicals: string[]): Promise<RootClassification> {
  return apiPost<RootClassification>(`${BASE}/classify`, { radicals })
}

export function generateStems(request: GenerateRequest): Promise<GenerationReport> {
  return apiPost<GenerationReport>(`${BASE}/generate`, request)
}

export function analyzeForm(request: AnalyzeFormRequest): Promise<AnalysisResult> {
  return apiPost<AnalysisResult>(`${BASE}/analyze`, request)
}