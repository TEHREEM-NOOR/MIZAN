export type ModuleStatus = 'implemented' | 'in-development' | 'planned'

export interface MizanModule {
  id: string
  number: number
  name: string
  arabic: string
  description: string
  accent: string // CSS variable name from tokens.css
  status: ModuleStatus
}

// The eleven planned modules. Statuses must reflect reality:
// nothing is implemented yet.
export const MODULES: MizanModule[] = [
  { id: 'knowledge', number: 1, name: 'Linguistic Knowledge Base', arabic: 'المعرفة', description: 'Terminology, definitions, examples and rules.', accent: '--saffron', status: 'planned' },
  { id: 'phonology', number: 2, name: 'Phonetics and Phonology Lab', arabic: 'الأصوات', description: 'Consonants, vowels and phonological contrasts.', accent: '--lavender', status: 'planned' },
  { id: 'syllable', number: 3, name: 'Phonotactics, Syllable and Stress Lab', arabic: 'المقطع', description: 'Sound sequences, syllable structure and stress.', accent: '--lapis', status: 'planned' },
  { id: 'sarf', number: 4, name: 'Morphological Foundations Lab', arabic: 'الصرف', description: 'Morphemes, lexemes and morphological models.', accent: '--terracotta', status: 'planned' },
  { id: 'roots', number: 5, name: 'Root-and-Pattern Engine', arabic: 'الجذور والأوزان', description: 'Roots, patterns, derivation and word generation.', accent: '--saffron', status: 'planned' },
  { id: 'lexicon', number: 6, name: 'Lexical Morphology Lab', arabic: 'المعجم', description: 'Stems, compounds, borrowings and lexicalization.', accent: '--emerald', status: 'in-development' },
  { id: 'inflection', number: 7, name: 'Inflectional Morphology Engine', arabic: 'التصريف', description: 'Nominal and verbal inflection and paradigms.', accent: '--teal', status: 'planned' },
  { id: 'models', number: 8, name: 'Computational Model Lab', arabic: 'النماذج', description: 'Compare native engines and external models.', accent: '--lapis', status: 'planned' },
  { id: 'analyzer', number: 9, name: 'Arabic Word Analyzer and Generator', arabic: 'المحلل', description: 'Analyze and generate Arabic words.', accent: '--jade', status: 'planned' },
  { id: 'syntax', number: 10, name: 'Syntax and Parse Tree Lab', arabic: 'النحو', description: 'Sentence structure and parse trees.', accent: '--rose', status: 'planned' },
  { id: 'quran', number: 11, name: 'Quranic Arabic Explorer', arabic: 'القرآن', description: 'Quranic tokens and source-aware annotations.', accent: '--emerald', status: 'planned' },
]

export const STATUS_LABEL: Record<ModuleStatus, string> = {
  implemented: 'Implemented',
  'in-development': 'In development',
  planned: 'Planned',
}