import type {
  EvidenceStatus,
  LexicalRelationType,
  NominalDeclension,
  PartOfSpeech,
  PluralStrategy,
  StemOperationType,
  StemRole,
  StemStatus,
  VerbalTransitivity,
  WFGOperator,
} from '../../services/lexicon'

export const POS_LABEL: Record<PartOfSpeech, string> = {
  noun: 'Noun',
  verb: 'Verb',
  adjective: 'Adjective',
  proper_noun: 'Proper noun',
  deverbal: 'Deverbal',
  particle: 'Particle',
}

export const CATEGORY_LABEL = {
  type_1: 'Type 1 (root-and-pattern representable)',
  type_2: 'Type 2 (not root-and-pattern representable)',
} as const

export const CATEGORY_SHORT = { type_1: 'Type 1', type_2: 'Type 2' } as const

export const STEM_STATUS_LABEL: Record<StemStatus, string> = {
  stored_stem: 'Stored stem',
  attested_variant: 'Attested allostem',
  computed_variant: 'Computed variant',
}

export const ROLE_LABEL: Record<StemRole, string> = {
  base_nominal: 'Base nominal (singular/dual)',
  broken_plural: 'Broken plural (BPSTEM)',
  singulative_base: 'Singulative base',
  feminine_stem: 'Feminine stem',
  verbal_perf_act: 'Perfective active',
  verbal_imperf_act: 'Imperfective active',
  verbal_imper_act: 'Imperative active',
  verbal_perf_pass: 'Perfective passive',
  verbal_imperf_pass: 'Imperfective passive',
  hollow_long_perf: 'Hollow: long perfective',
  hollow_short_perf: 'Hollow: short perfective',
  hollow_long_imperf: 'Hollow: long imperfective',
  hollow_short_imperf: 'Hollow: short imperfective',
}

export const OPERATION_LABEL: Record<StemOperationType, string> = {
  stored_stem_retrieval: 'Stored stem retrieval',
  broken_plural_selection: 'Broken plural selection',
  hollow_verb_stem_selection: 'Hollow verb stem selection',
  hollow_verb_computed_variant: 'Hollow verb computed variant',
  form_1_apophonic_generation: 'Form I apophonic generation',
  default_base_selection: 'Default base selection',
}

export const EVIDENCE_LABEL: Record<EvidenceStatus, string> = {
  source_supported: 'Source supported',
  generalization: 'Generalization',
  profile_specific: 'Profile specific',
  hypothesis: 'Hypothesis',
  engineering_assumption: 'Engineering assumption',
}

export const DECLENSION_LABEL: Record<NominalDeclension, string> = {
  triptote: 'Triptote',
  diptote: 'Diptote',
  indeclinable: 'Indeclinable',
  defective_i: 'Defective (-i)',
  invariable_aa: 'Invariable (-aa)',
}

export const PLURAL_LABEL: Record<PluralStrategy, string> = {
  sound_masculine: 'Sound masculine',
  sound_feminine: 'Sound feminine',
  broken: 'Broken',
  collective: 'Collective',
  pluralia_tantum: 'Pluralia tantum',
}

export const TRANSITIVITY_LABEL: Record<VerbalTransitivity, string> = {
  intransitive: 'Intransitive',
  transitive: 'Transitive',
  doubly_transitive: 'Doubly transitive',
}

export const RELATION_LABEL: Record<LexicalRelationType, string> = {
  deverbal_of: 'Deverbal of',
  nominalization_of: 'Nominalization of',
  derived_from: 'Derived from',
  etymological_cognate: 'Etymological cognate',
  singulative_of: 'Singulative of',
  collective_of: 'Collective of',
}

export const OPERATOR_LABEL: Record<WFGOperator, string> = {
  entails: 'entails',
  excludes: 'excludes',
  compatible_with: 'compatible with',
}

export function splitList(text: string): string[] {
  return text
    .split(/[\s,\u060C]+/)
    .map((s) => s.trim())
    .filter(Boolean)
}