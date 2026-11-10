import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { MODULES } from '../../app/modules'
import {
  getEntries,
  getWfgRules,
  resolveStem,
  type EngineStemResult,
  type LexicalEntry,
  type Provenance,
  type StoredStem,
  type WFGRuleRecord,
} from '../../services/lexicon'
import ModulePage from '../ModulePage'
import LexiconPage from './LexiconPage'

vi.mock('../../services/lexicon', () => ({
  getEntries: vi.fn(),
  getEntry: vi.fn(),
  resolveStem: vi.fn(),
  getWfgRules: vi.fn(),
}))

const PROV: Provenance = {
  evidence_status: 'source_supported',
  verification: 'unverified',
  sources: [
    { title: 'Arabic Computational Morphology', author: 'Soudi et al.', year: 2007,
      locator: 'Ch. 6', identifier: null },
  ],
  notes: null,
}

function stem(id: string, form: string, role: StoredStem['stem_role'], rank: number | null): StoredStem {
  return {
    stem_id: id, form, unvocalized_form: form, stem_role: role, stem_status: 'stored_stem',
    morphophonemic_class: null, preference_rank: rank, provenance: PROV,
  }
}

const NOMINAL = {
  declension: 'triptote', plural_strategy: 'broken', has_broken_plural: true, is_animate: false,
  is_human: false, admits_sound_plural: false, admits_construct_state: true,
  requires_preposition: null,
} as const

const NOUN = {
  entry_id: 'lex_msa_kitaab_n1', lemma: 'كِتَاب', unvocalized_lemma: 'كتاب', pos: 'noun',
  entry_type: 'simple', stem_category: 'type_1', profile: 'msa', gloss: 'book',
  root_letters: ['ك', 'ت', 'ب'], measure_id: null,
  stems: [
    stem('kitaab_base', 'كِتَاب', 'base_nominal', null),
    stem('kitaab_bp1', 'كُتُب', 'broken_plural', 1),
    stem('kitaab_bp2', 'كُتَّاب', 'broken_plural', 2),
  ],
  compound_info: null,
  specifiers: { nominal: NOMINAL, verbal: null, general: { notes: null, is_borrowing: false } },
  relations: [], provenance: PROV,
} as LexicalEntry

const VERB = {
  entry_id: 'lex_msa_zaara_v1', lemma: 'زَارَ', unvocalized_lemma: 'زار', pos: 'verb',
  entry_type: 'simple', stem_category: 'type_1', profile: 'msa', gloss: 'to visit',
  root_letters: ['ز', 'و', 'ر'], measure_id: null, stems: [], compound_info: null,
  specifiers: {
    nominal: null,
    verbal: { transitivity: 'transitive', form_1_vowel: null, hollow_class: 1, admits_passive: true,
      admits_imperative: true, admits_human_object_only: false, admits_non_human_object_only: false,
      preposition_subcategorization: [] },
    general: { notes: null, is_borrowing: false },
  },
  relations: [], provenance: PROV,
} as LexicalEntry

const PROPER = {
  entry_id: 'lex_msa_ismaaeel_prop1', lemma: 'إِسْمَاعِيل', unvocalized_lemma: 'اسماعيل',
  pos: 'proper_noun', entry_type: 'simple', stem_category: 'type_2', profile: 'msa',
  gloss: 'Ishmael', root_letters: null, measure_id: null, stems: [], compound_info: null,
  specifiers: {
    nominal: { ...NOMINAL, has_broken_plural: false, plural_strategy: 'sound_masculine' },
    verbal: null, general: { notes: null, is_borrowing: true },
  },
  relations: [], provenance: PROV,
} as LexicalEntry

const ENTRIES = [NOUN, VERB, PROPER]

const RULE: WFGRuleRecord = {
  rule_id: 'wfg_prep_entails_noun', operator: 'entails', source_context: 'Preposition proclitic',
  target_constraint: 'Nominal nucleus', description: 'A preposition requires a nominal nucleus.',
  provenance: PROV,
}

const RESULT: EngineStemResult = {
  success: true,
  package: {
    entry_id: NOUN.entry_id, lemma: NOUN.lemma, selected_stem: 'كُتُب', stem_role: 'broken_plural',
    pos: 'noun', declension: 'triptote', plural_strategy: 'broken', transitivity: null,
    admits_passive: true, admits_sound_plural: false, admits_enclitics: true,
    forbidden_enclitic_classes: [], required_proclitic: null,
  },
  selected_stem: NOUN.stems[1],
  operation_record: {
    operation_type: 'broken_plural_selection', is_stored: true, source_stem_form: 'كِتَاب',
    output_stem_form: 'كُتُب', applied_rule: 'bp_rank_selection',
    allomorph_alternatives: ['كُتَّاب'], citation: null,
  },
  wfg_results: [
    { rule_id: 'wfg_broken_plural_excludes_sound_masc', operator: 'excludes', is_applicable: true,
      status: 'satisfied', rationale: 'No sound plural suffix requested.', citation: null },
  ],
  issues: [],
}

beforeEach(() => {
  vi.mocked(getEntries).mockReset().mockResolvedValue(ENTRIES)
  vi.mocked(getWfgRules).mockReset().mockResolvedValue([RULE])
  vi.mocked(resolveStem).mockReset()
})

async function openNoun() {
  render(<LexiconPage />)
  fireEvent.click(await screen.findByRole('button', { name: /book/i }))
}

describe('Lexicon module registration', () => {
  it('is marked in development, not implemented', () => {
    expect(MODULES.find((m) => m.id === 'lexicon')?.status).toBe('in-development')
  })

  it('is rendered by ModulePage at /modules/lexicon', async () => {
    render(
      <MemoryRouter initialEntries={['/modules/lexicon']}>
        <Routes>
          <Route path="modules/:moduleId" element={<ModulePage />} />
        </Routes>
      </MemoryRouter>,
    )
    expect(await screen.findByRole('heading', { name: /Lexical Morphology Lab/ })).toBeInTheDocument()
  })
})

describe('lexicon browser', () => {
  it('lists entries with Type 1 and Type 2 labels', async () => {
    render(<LexiconPage />)
    expect(await screen.findByRole('button', { name: /book/i })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /Ishmael/ })).toHaveTextContent('Type 2')
    expect(screen.getByRole('button', { name: /book/i })).toHaveTextContent('Type 1')
    expect(screen.getByText('3 of 3 entries')).toBeInTheDocument()
  })

  it('searches by gloss', async () => {
    render(<LexiconPage />)
    await screen.findByRole('button', { name: /book/i })
    fireEvent.change(screen.getByLabelText('Search lexicon'), { target: { value: 'Ishmael' } })
    expect(screen.queryByRole('button', { name: /book/i })).not.toBeInTheDocument()
    expect(screen.getByRole('button', { name: /Ishmael/ })).toBeInTheDocument()
  })

  it('filters by part of speech and by stem category', async () => {
    render(<LexiconPage />)
    await screen.findByRole('button', { name: /book/i })
    fireEvent.change(screen.getByLabelText('Part of speech'), { target: { value: 'verb' } })
    expect(screen.getByRole('button', { name: /visit/ })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /book/i })).not.toBeInTheDocument()
    fireEvent.change(screen.getByLabelText('Part of speech'), { target: { value: '' } })
    fireEvent.change(screen.getByLabelText('Stem category'), { target: { value: 'type_2' } })
    expect(screen.getByText('1 of 3 entries')).toBeInTheDocument()
  })

  it('shows an empty state when nothing matches', async () => {
    render(<LexiconPage />)
    await screen.findByRole('button', { name: /book/i })
    fireEvent.change(screen.getByLabelText('Search lexicon'), { target: { value: 'zzzz' } })
    expect(screen.getByText(/No lexical entries match/)).toBeInTheDocument()
  })

  it('shows an error and recovers on retry', async () => {
    vi.mocked(getEntries).mockReset()
      .mockRejectedValueOnce(new Error('Cannot reach the MIZAN backend.'))
      .mockResolvedValue(ENTRIES)
    render(<LexiconPage />)
    const alert = await screen.findByRole('alert')
    expect(alert).toHaveTextContent('Cannot reach the MIZAN backend.')
    fireEvent.click(within(alert).getByRole('button', { name: 'Retry' }))
    expect(await screen.findByRole('button', { name: /book/i })).toBeInTheDocument()
  })
})

describe('entry details', () => {
  it('shows multiple broken plurals with their ranks', async () => {
    await openNoun()
    expect(screen.getByText('Rank 1')).toBeInTheDocument()
    expect(screen.getByText('Rank 2')).toBeInTheDocument()
    expect(screen.getByText(/2 broken-plural alternatives/)).toBeInTheDocument()
  })

  it('keeps evidence status and verification as separate badges, and teacher verification pending', async () => {
    await openNoun()
    expect(screen.getAllByText('Source supported').length).toBeGreaterThan(0)
    expect(screen.getAllByText('Unverified').length).toBeGreaterThan(0)
    expect(screen.getByText(/Teacher verification: pending/)).toBeInTheDocument()
  })

  it('shows a Type 2 entry without root or measure', async () => {
    render(<LexiconPage />)
    fireEvent.click(await screen.findByRole('button', { name: /Ishmael/ }))
    expect(screen.getByText(/No root or measure is asserted/)).toBeInTheDocument()
  })

  it('shows hollow class and Form I vowel specifiers for verbs', async () => {
    render(<LexiconPage />)
    fireEvent.click(await screen.findByRole('button', { name: /visit/ }))
    expect(screen.getByText('Hollow class')).toBeInTheDocument()
    expect(screen.getByText('Form I imperfective vowel (V2)')).toBeInTheDocument()
  })
})

describe('stem resolution', () => {
  it('sends the request and shows the operation trace, alternatives and WFG results', async () => {
    vi.mocked(resolveStem).mockResolvedValue(RESULT)
    await openNoun()
    fireEvent.click(screen.getByRole('button', { name: 'Resolve stem' }))
    expect(await screen.findByText('Broken plural selection')).toBeInTheDocument()
    expect(resolveStem).toHaveBeenCalledWith(
      expect.objectContaining({
        entry_id: 'lex_msa_kitaab_n1',
        prefer_broken_plural: true,
        allow_computed_variant: true,
        strict_wfg: false,
      }),
    )
    expect(screen.getByText('bp_rank_selection')).toBeInTheDocument()
    expect(screen.getByText('rank 2')).toBeInTheDocument()
    expect(screen.getByText('wfg_broken_plural_excludes_sound_masc')).toBeInTheDocument()
  })

  it('sends the chosen target role and preference rank', async () => {
    vi.mocked(resolveStem).mockResolvedValue(RESULT)
    await openNoun()
    fireEvent.change(screen.getByLabelText('Target stem role'), { target: { value: 'broken_plural' } })
    fireEvent.change(screen.getByLabelText('Preference rank (1 to 10)'), { target: { value: '2' } })
    fireEvent.click(screen.getByRole('button', { name: 'Resolve stem' }))
    await waitFor(() => expect(resolveStem).toHaveBeenCalled())
    expect(resolveStem).toHaveBeenCalledWith(
      expect.objectContaining({ target_role: 'broken_plural', preference_rank: 2 }),
    )
  })

  it('shows verbal controls only for verbal entries', async () => {
    render(<LexiconPage />)
    fireEvent.click(await screen.findByRole('button', { name: /visit/ }))
    expect(screen.getByLabelText('Aspect')).toBeInTheDocument()
    expect(screen.queryByLabelText('Preference rank (1 to 10)')).not.toBeInTheDocument()
  })

  it('blocks an invalid preference rank', async () => {
    await openNoun()
    fireEvent.change(screen.getByLabelText('Preference rank (1 to 10)'), { target: { value: '11' } })
    expect(screen.getByText(/whole number from 1 to 10/)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Resolve stem' })).toBeDisabled()
  })

  it('shows the backend error message when resolution fails', async () => {
    vi.mocked(resolveStem).mockRejectedValue(new Error('Lexical entry not found'))
    await openNoun()
    fireEvent.click(screen.getByRole('button', { name: 'Resolve stem' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Lexical entry not found')
  })

  it('reports WFG violations without hiding the result', async () => {
    vi.mocked(resolveStem).mockResolvedValue({
      ...RESULT,
      success: false,
      issues: ["WFG rule 'wfg_x' violated: not allowed"],
    })
    await openNoun()
    fireEvent.click(screen.getByRole('button', { name: 'Resolve stem' }))
    expect(await screen.findByText('WFG violations found')).toBeInTheDocument()
    expect(screen.getByText(/wfg_x/)).toBeInTheDocument()
  })
})

describe('WFG rules panel', () => {
  it('lists the rules', async () => {
    render(<LexiconPage />)
    expect(await screen.findByText('wfg_prep_entails_noun')).toBeInTheDocument()
  })

  it('shows an error state', async () => {
    vi.mocked(getWfgRules).mockReset().mockRejectedValue(new Error('WFG failed'))
    render(<LexiconPage />)
    await waitFor(() =>
      expect(screen.getByText('WFG failed')).toBeInTheDocument(),
    )
  })
})