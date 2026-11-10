import { apiGet, apiPost } from './apiClient'

// Types mirror backend/app/schemas/lexicon.py, lexicon_engine.py and provenance.py.

export type PartOfSpeech =
  | 'noun'
  | 'verb'
  | 'adjective'
  | 'proper_noun'
  | 'deverbal'
  | 'particle'
export type StemCategory = 'type_1' | 'type_2'
export type EntryType = 'simple' | 'morphological_compound'
export type StemStatus = 'stored_stem' | 'attested_variant' | 'computed_variant'
export type StemRole =
  | 'base_nominal'
  | 'broken_plural'
  | 'singulative_base'
  | 'feminine_stem'
  | 'verbal_perf_act'
  | 'verbal_imperf_act'
  | 'verbal_imper_act'
  | 'verbal_perf_pass'
  | 'verbal_imperf_pass'
  | 'hollow_long_perf'
  | 'hollow_short_perf'
  | 'hollow_long_imperf'
  | 'hollow_short_imperf'
export type NominalDeclension =
  | 'triptote'
  | 'diptote'
  | 'indeclinable'
  | 'defective_i'
  | 'invariable_aa'
export type PluralStrategy =
  | 'sound_masculine'
  | 'sound_feminine'
  | 'broken'
  | 'collective'
  | 'pluralia_tantum'
export type VerbalTransitivity = 'intransitive' | 'transitive' | 'doubly_transitive'
export type Form1Vowel = 'u' | 'i' | 'a'
export type HollowClass = 1 | 2 | 3 | 4
export type LexicalRelationType =
  | 'deverbal_of'
  | 'nominalization_of'
  | 'derived_from'
  | 'etymological_cognate'
  | 'singulative_of'
  | 'collective_of'
export type WFGOperator = 'entails' | 'excludes' | 'compatible_with'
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

export interface StoredStem {
  stem_id: string
  form: string
  unvocalized_form: string
  stem_role: StemRole
  stem_status: StemStatus
  morphophonemic_class: string | null
  preference_rank: number | null
  provenance: Provenance
}

export interface CompoundInfo {
  base_stem_form: string
  frozen_extension_type:
    | 'nisba_suffix'
    | 'feminine_suffix'
    | 'lexicalized_article'
    | 'locative_nominalizer'
  frozen_morpheme: string
  free_stem_available: boolean
  lexical_notes: string | null
}

export interface NominalSpecifiers {
  declension: NominalDeclension
  plural_strategy: PluralStrategy
  has_broken_plural: boolean
  is_animate: boolean
  is_human: boolean
  admits_sound_plural: boolean
  admits_construct_state: boolean
  requires_preposition: string | null
}

export interface VerbalSpecifiers {
  transitivity: VerbalTransitivity
  form_1_vowel: Form1Vowel | null
  hollow_class: HollowClass | null
  admits_passive: boolean
  admits_imperative: boolean
  admits_human_object_only: boolean
  admits_non_human_object_only: boolean
  preposition_subcategorization: string[]
}

export interface GeneralSpecifiers {
  notes: string | null
  is_borrowing: boolean
}

export interface WordSpecifiers {
  nominal: NominalSpecifiers | null
  verbal: VerbalSpecifiers | null
  general: GeneralSpecifiers
}

export interface LexicalRelation {
  target_entry_id: string
  relation_type: LexicalRelationType
  notes: string | null
  provenance: Provenance
}

export interface LexicalEntry {
  entry_id: string
  lemma: string
  unvocalized_lemma: string
  pos: PartOfSpeech
  entry_type: EntryType
  stem_category: StemCategory
  profile: string
  gloss: string | null
  root_letters: string[] | null
  measure_id: string | null
  stems: StoredStem[]
  compound_info: CompoundInfo | null
  specifiers: WordSpecifiers
  relations: LexicalRelation[]
  provenance: Provenance
}

export interface WFGRuleRecord {
  rule_id: string
  operator: WFGOperator
  source_context: string
  target_constraint: string
  description: string
  provenance: Provenance
}

export type GrammaticalAspect = 'perfective' | 'imperfective' | 'imperative'
export type GrammaticalVoice = 'active' | 'passive'
export type GrammaticalPerson = '1' | '2' | '3'
export type GrammaticalNumber = 'singular' | 'dual' | 'plural'
export type GrammaticalGender = 'masculine' | 'feminine'

export interface StemSelectionRequest {
  entry_id: string
  target_role?: StemRole
  aspect?: GrammaticalAspect
  voice?: GrammaticalVoice
  person?: GrammaticalPerson
  number?: GrammaticalNumber
  gender?: GrammaticalGender
  prefer_broken_plural?: boolean
  preference_rank?: number
  proclitics?: string[]
  enclitics?: string[]
  allow_computed_variant?: boolean
  strict_wfg?: boolean
}

export type StemOperationType =
  | 'stored_stem_retrieval'
  | 'broken_plural_selection'
  | 'hollow_verb_stem_selection'
  | 'hollow_verb_computed_variant'
  | 'form_1_apophonic_generation'
  | 'default_base_selection'

export interface StemOperationRecord {
  operation_type: StemOperationType
  is_stored: boolean
  source_stem_form: string
  output_stem_form: string
  applied_rule: string
  allomorph_alternatives: string[]
  citation: string | null
}

export interface WFGEvaluationResult {
  rule_id: string
  operator: WFGOperator
  is_applicable: boolean
  status: 'satisfied' | 'violated' | 'not_applicable'
  rationale: string
  citation: string | null
}

export interface StemPackage {
  entry_id: string
  lemma: string
  selected_stem: string
  stem_role: StemRole
  pos: PartOfSpeech
  declension: NominalDeclension | null
  plural_strategy: PluralStrategy | null
  transitivity: VerbalTransitivity | null
  admits_passive: boolean
  admits_sound_plural: boolean
  admits_enclitics: boolean
  forbidden_enclitic_classes: string[]
  required_proclitic: string | null
}

export interface EngineStemResult {
  success: boolean
  package: StemPackage | null
  selected_stem: StoredStem | null
  operation_record: StemOperationRecord | null
  wfg_results: WFGEvaluationResult[]
  issues: string[]
}

export interface EntryFilters {
  lemma?: string
  unvocalized_lemma?: string
  pos?: PartOfSpeech
  stem_category?: StemCategory
}

const BASE = '/api/v1/lexicon'

export function getEntries(filters: EntryFilters = {}): Promise<LexicalEntry[]> {
  const params = new URLSearchParams()
  for (const [key, value] of Object.entries(filters)) {
    if (value) params.set(key, value)
  }
  const query = params.toString()
  return apiGet<LexicalEntry[]>(`${BASE}/entries${query ? `?${query}` : ''}`)
}

export function getEntry(entryId: string): Promise<LexicalEntry> {
  return apiGet<LexicalEntry>(`${BASE}/entries/${encodeURIComponent(entryId)}`)
}

export function resolveStem(request: StemSelectionRequest): Promise<EngineStemResult> {
  return apiPost<EngineStemResult>(`${BASE}/stems/resolve`, request)
}

export function getWfgRules(): Promise<WFGRuleRecord[]> {
  return apiGet<WFGRuleRecord[]>(`${BASE}/wfg/rules`)
}