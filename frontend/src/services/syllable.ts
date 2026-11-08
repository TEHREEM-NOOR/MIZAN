import { apiGet, apiPost } from './apiClient'

export type SyllableInputKind = 'arabic' | 'ipa' | 'sound_ids'
export type PronunciationForm = 'full' | 'pause'
export type FailedStage = 'input' | 'phonotactics' | 'syllabification'
export type WeightClass = 'light' | 'heavy' | 'superheavy'
export type Severity = 'error' | 'warning' | 'info'

export interface Issue {
  code: string
  severity: Severity
  message: string
  start: number | null
  end: number | null
  sound_ids: string[]
  verification: string
}

export interface ReaderToken {
  sound_id: string
  start: number
  end: number
}

export interface PhonotacticValidation {
  valid: boolean
  form: PronunciationForm
  sound_ids: string[]
  issues: Issue[]
  checked_rules: string[]
  not_implemented_rules: string[]
  all_rules_unverified: boolean
  notice: string
}

export interface SyllabificationStep {
  rule_id: string
  message: string
  start: number | null
  end: number | null
  inference: boolean
  verification: string
}

export interface SyllabificationResult {
  success: boolean
  steps: SyllabificationStep[]
  issues: Issue[]
  warnings: string[]
  applied_rules: string[]
  inference_rules_used: string[]
  alternatives: string[]
  notes: string[]
  notice: string
}

export interface SyllableWeight {
  index: number
  position: string
  pattern: string
  weight: WeightClass
  rule_id: string
  source_term: string
  nucleus_length: 'short' | 'long'
  coda_size: number
  explanation: string
  evidence_status: string
  verification: string
}

export interface WordWeight {
  form: PronunciationForm
  syllables: SyllableWeight[]
  weights: WeightClass[]
  notes: string[]
  notice: string
}

export interface ClusterItem {
  start: number
  end: number
  length: number
  position: 'initial' | 'medial' | 'final'
  role: string
  sound_ids: string[]
  ipa: string
  geminate: boolean
  boundary_index: number | null
  status: 'permitted' | 'prohibited'
  rule_ids: string[]
  inference: boolean
  evidence_status: string
  verification: string
  explanation: string
}

export interface ClusterAnalysis {
  ok: boolean
  form: PronunciationForm
  clusters: ClusterItem[]
  cluster_count: number
  prohibited_count: number
  issues: Issue[]
  notes: string[]
  notice: string
}

export interface StressSyllable {
  index: number
  position: string
  pattern: string
  weight: WeightClass
  stressed: boolean
  reason: string
}

export interface StressStep {
  rule_id: string
  message: string
  inference: boolean
  verification: string
}

export interface StressResult {
  status: 'assigned' | 'no_rule_available' | 'failed'
  form: PronunciationForm
  ipa: string | null
  marked_ipa: string | null
  stressed_index: number | null
  rule_id: string | null
  failed_stage: FailedStage | null
  syllables: StressSyllable[]
  steps: StressStep[]
  issues: Issue[]
  warnings: string[]
  inference_enabled: boolean
  decided_by_inference: boolean
  inference_rules_used: string[]
  not_implemented: string[]
  notes: string[]
  notice: string
}

export interface SyllableView {
  index: number
  position: string
  pattern: string
  weight: WeightClass
  stressed: boolean
  ipa: string
  onset: string[]
  nucleus: string[]
  coda: string[]
  onset_ipa: string
  nucleus_ipa: string
  coda_ipa: string
}

export interface AnalysisResponse {
  success: boolean
  input_kind: SyllableInputKind
  input_text: string | null
  form: PronunciationForm
  use_inference: boolean
  failed_stage: FailedStage | null
  sound_ids: string[]
  tokens: ReaderToken[]
  phonotactics: PhonotacticValidation | null
  syllabification: SyllabificationResult
  weight: WordWeight | null
  clusters: ClusterAnalysis | null
  stress: StressResult
  ipa: string | null
  syllables: SyllableView[]
  notice: string
  all_rules_unverified: boolean
}

export interface RuleSummary {
  group: 'phonotactics' | 'syllabification' | 'weight' | 'stress'
  rule_id: string
  title: string
  description: string
  evidence_type: 'source_supported' | 'inference'
  implemented: boolean
  verification: string
  locator: string | null
  context: string | null
  action: string | null
  source_wording: string | null
  inference_reasoning: string | null
  can_disable: boolean
  limitations: string[]
  notes: string[]
}

export interface PatternDefinition {
  pattern: string
  forms: PronunciationForm[]
  source_term: string
  description: string
}

export interface RulesResponse {
  rules: RuleSummary[]
  patterns: PatternDefinition[]
  default_use_inference: boolean
  notice: string
  all_rules_unverified: boolean
}

export interface AnalyzeRequest {
  input_kind: SyllableInputKind
  text?: string
  sound_ids?: string[]
  form: PronunciationForm
  use_inference: boolean
}

export function analyzeSyllables(request: AnalyzeRequest): Promise<AnalysisResponse> {
  return apiPost<AnalysisResponse>('/api/v1/syllable/analyze', request)
}

export function getSyllableRules(): Promise<RulesResponse> {
  return apiGet<RulesResponse>('/api/v1/syllable/rules')
}
