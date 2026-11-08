import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import {
  analyzeSyllables,
  getSyllableRules,
  type AnalysisResponse,
  type RulesResponse,
} from '../../services/syllable'
import SyllablePage from './SyllablePage'

vi.mock('../../services/syllable', () => ({
  analyzeSyllables: vi.fn(),
  getSyllableRules: vi.fn(),
}))

const MARK = '\u02c8'

const SUCCESS = {
  success: true,
  input_kind: 'ipa',
  input_text: 'maktab',
  form: 'full',
  use_inference: true,
  failed_stage: null,
  sound_ids: [],
  tokens: [],
  phonotactics: { valid: true, issues: [], checked_rules: [], not_implemented_rules: [] },
  syllabification: {
    success: true,
    steps: [{ rule_id: 'SY-05', message: 'run divided here', start: 2, end: 4, inference: true, verification: 'unverified' }],
    issues: [], warnings: [], applied_rules: ['SY-05'], inference_rules_used: ['SY-05'],
    alternatives: [], notes: ['No alternative analyses are offered'], notice: 'n',
  },
  weight: {
    form: 'full', weights: ['heavy', 'heavy'], notes: [], notice: 'n',
    syllables: [
      { index: 0, position: 'initial', pattern: 'CVC', weight: 'heavy', rule_id: 'WT-02', explanation: 'CVC explained heavy' },
      { index: 1, position: 'final', pattern: 'CVC', weight: 'heavy', rule_id: 'WT-02', explanation: 'CVC explained again' },
    ],
  },
  clusters: {
    ok: true, cluster_count: 1, prohibited_count: 0, notes: ['No consonant-pair restrictions'], issues: [],
    clusters: [{ start: 2, end: 4, length: 2, position: 'medial', role: 'heterosyllabic', ipa: 'kt', geminate: false, status: 'permitted', rule_ids: ['PT-03', 'SY-05'], inference: true, explanation: 'divided between syllables' }],
  },
  stress: {
    status: 'assigned', form: 'full', ipa: 'mak.tab', marked_ipa: MARK + 'mak.tab',
    stressed_index: 0, rule_id: 'ST-01', failed_stage: null, inference_enabled: true,
    decided_by_inference: false, inference_rules_used: [], warnings: [],
    not_implemented: ['Pause-form nisba (-iyy) stress: not implemented.'], notes: [], issues: [],
    steps: [{ rule_id: 'ST-01', message: 'Two-syllable word: stress the first syllable', inference: false, verification: 'unverified' }],
    syllables: [
      { index: 0, position: 'initial', pattern: 'CVC', weight: 'heavy', stressed: true, reason: 'Stressed: first syllable of a two-syllable word (ST-01).' },
      { index: 1, position: 'final', pattern: 'CVC', weight: 'heavy', stressed: false, reason: 'Not stressed: the final syllable is never stressed (ST-01).' },
    ],
  },
  ipa: 'mak.tab',
  syllables: [
    { index: 0, position: 'initial', pattern: 'CVC', weight: 'heavy', stressed: true, ipa: 'mak', onset_ipa: 'm', nucleus_ipa: 'a', coda_ipa: 'k', onset: [], nucleus: [], coda: [] },
    { index: 1, position: 'final', pattern: 'CVC', weight: 'heavy', stressed: false, ipa: 'tab', onset_ipa: 't', nucleus_ipa: 'a', coda_ipa: 'b', onset: [], nucleus: [], coda: [] },
  ],
  notice: 'MSA only. All rules unverified.',
  all_rules_unverified: true,
} as unknown as AnalysisResponse

const FAILURE = {
  ...SUCCESS,
  success: false,
  failed_stage: 'phonotactics',
  syllabification: {
    ...SUCCESS.syllabification,
    success: false,
    issues: [{ code: 'PT-01', severity: 'error', message: 'The word begins with a vowel.', start: 0, end: 1, sound_ids: [], verification: 'unverified' }],
  },
  syllables: [],
  weight: null,
  clusters: null,
} as unknown as AnalysisResponse

const RULES = {
  notice: 'rules notice',
  default_use_inference: true,
  all_rules_unverified: true,
  patterns: [],
  rules: [
    { group: 'stress', rule_id: 'ST-06', title: 'Non-final superheavy penult', description: 'inference rule', evidence_type: 'inference', implemented: true, verification: 'unverified', locator: null, context: 'pause', action: 'a', source_wording: null, inference_reasoning: 'because reasons', can_disable: true, limitations: ['Not stated by Ryding.'], notes: [] },
  ],
} as unknown as RulesResponse

const pageText = () => document.body.textContent ?? ''

describe('SyllablePage', () => {
  beforeEach(() => {
    vi.mocked(analyzeSyllables).mockReset()
    vi.mocked(getSyllableRules).mockReset()
    vi.mocked(getSyllableRules).mockResolvedValue(RULES)
  })
  afterEach(cleanup)

  it('renders the title and the idle state', () => {
    render(<SyllablePage />)
    expect(pageText()).toContain('Phonotactics, Syllable and Stress Lab')
    expect(pageText()).toContain('Enter a word and press Analyze.')
  })

  it('disables Analyze until there is input', () => {
    render(<SyllablePage />)
    const button = screen.getByRole('button', { name: 'Analyze' }) as HTMLButtonElement
    expect(button.disabled).toBe(true)
    fireEvent.change(screen.getByLabelText('Input'), { target: { value: 'maktab' } })
    expect(button.disabled).toBe(false)
  })

  it('sends the text exactly as typed with the chosen options', async () => {
    vi.mocked(analyzeSyllables).mockResolvedValue(SUCCESS)
    render(<SyllablePage />)
    fireEvent.change(screen.getByLabelText('Input'), { target: { value: 'maktab' } })
    fireEvent.change(screen.getByLabelText('Pronunciation form'), { target: { value: 'pause' } })
    fireEvent.click(screen.getByRole('checkbox'))
    fireEvent.click(screen.getByRole('button', { name: 'Analyze' }))
    await waitFor(() => expect(analyzeSyllables).toHaveBeenCalledTimes(1))
    expect(analyzeSyllables).toHaveBeenCalledWith({
      input_kind: 'ipa', text: 'maktab', form: 'pause', use_inference: false,
    })
  })

  it('splits sound IDs on whitespace', async () => {
    vi.mocked(analyzeSyllables).mockResolvedValue(SUCCESS)
    render(<SyllablePage />)
    fireEvent.change(screen.getByLabelText('Input type'), { target: { value: 'sound_ids' } })
    fireEvent.change(screen.getByLabelText('Input'), { target: { value: ' msa-c-m   msa-v-a_short ' } })
    fireEvent.click(screen.getByRole('button', { name: 'Analyze' }))
    await waitFor(() => expect(analyzeSyllables).toHaveBeenCalled())
    expect(analyzeSyllables).toHaveBeenCalledWith({
      input_kind: 'sound_ids', sound_ids: ['msa-c-m', 'msa-v-a_short'], form: 'full', use_inference: true,
    })
  })

  it('uses right-to-left direction for Arabic input only', () => {
    render(<SyllablePage />)
    const input = screen.getByLabelText('Input')
    expect(input.getAttribute('dir')).toBe('ltr')
    fireEvent.change(screen.getByLabelText('Input type'), { target: { value: 'arabic' } })
    expect(input.getAttribute('dir')).toBe('rtl')
    expect(input.getAttribute('lang')).toBe('ar')
  })

  it('shows syllables, weights, stress, reasons and the unverified notice', async () => {
    vi.mocked(analyzeSyllables).mockResolvedValue(SUCCESS)
    render(<SyllablePage />)
    fireEvent.change(screen.getByLabelText('Input'), { target: { value: 'maktab' } })
    fireEvent.click(screen.getByRole('button', { name: 'Analyze' }))
    await waitFor(() => expect(pageText()).toContain(MARK + 'mak.tab'))
    const t = pageText()
    expect(t).toContain('CVC')
    expect(t).toContain('heavy')
    expect(t).toContain('Stress on syllable 1 (rule ST-01)')
    expect(t).toContain('the final syllable is never stressed')
    expect(t).toContain('run divided here')
    expect(t).toContain('divided between syllables')
    expect(t).toContain('All rules unverified')
    expect(t).toContain('nisba')
  })

  it('shows the failing stage and its issues', async () => {
    vi.mocked(analyzeSyllables).mockResolvedValue(FAILURE)
    render(<SyllablePage />)
    fireEvent.change(screen.getByLabelText('Input'), { target: { value: 'am' } })
    fireEvent.click(screen.getByRole('button', { name: 'Analyze' }))
    await waitFor(() => expect(pageText()).toContain('Analysis stopped'))
    expect(pageText()).toContain('phonotactic validation')
    expect(pageText()).toContain('The word begins with a vowel.')
  })

  it('shows a request error', async () => {
    vi.mocked(analyzeSyllables).mockRejectedValue(new Error('Cannot reach the MIZAN backend.'))
    render(<SyllablePage />)
    fireEvent.change(screen.getByLabelText('Input'), { target: { value: 'ma' } })
    fireEvent.click(screen.getByRole('button', { name: 'Analyze' }))
    await waitFor(() => expect(screen.getByRole('alert').textContent).toContain('Cannot reach'))
  })

  it('fills the input from an example and clears it', () => {
    render(<SyllablePage />)
    fireEvent.click(screen.getByRole('button', { name: 'Arabic: maktab' }))
    const input = screen.getByLabelText('Input') as HTMLInputElement
    expect(input.value).toBe('\u0645\u064e\u0643\u0652\u062a\u064e\u0628\u0652')
    fireEvent.click(screen.getByRole('button', { name: 'Clear' }))
    expect(input.value).toBe('')
  })

  it('lists rules with inference labelled and unverified', async () => {
    render(<SyllablePage />)
    await waitFor(() => expect(pageText()).toContain('ST-06'))
    expect(pageText()).toContain('inference')
    expect(pageText()).toContain('unverified')
    expect(pageText()).toContain('Not stated by Ryding.')
  })
})
