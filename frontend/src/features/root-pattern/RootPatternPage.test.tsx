import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import {
  analyzeForm,
  generateStems,
  getMeasures,
  type AnalysisResult,
  type GenerationReport,
  type MeasuresResponse,
} from '../../services/rootPattern'
import RootPatternPage from './RootPatternPage'

vi.mock('../../services/rootPattern', () => ({
  getMeasures: vi.fn(),
  generateStems: vi.fn(),
  analyzeForm: vi.fn(),
  classifyRoot: vi.fn(),
}))

const ROOT = '\u0643\u062a\u0628'
const RADICALS = ['\u0643', '\u062a', '\u0628']
const SURFACE = '\u0643\u064e\u062a\u0651\u064e\u0628'

const MEASURES = {
  notice: 'Unverified output notice.',
  all_rules_unverified: true,
  measures: [
    { measure_id: 'II', arity: 3, variety: 'msa', msa_status: 'provisional', engine_enabled: false,
      generation_available: true, stem_types: ['perfective_active'], notations: {},
      surface_operations: [], unresolved: ['Example unresolved item'], notes: [],
      evidence_status: 'source_supported', verification: 'unverified' },
    { measure_id: 'XI', arity: 3, variety: 'archaic_poetic', msa_status: 'not_established',
      engine_enabled: false, generation_available: false, stem_types: [], notations: {},
      surface_operations: [], unresolved: [], notes: [],
      evidence_status: 'source_supported', verification: 'unverified' },
  ],
} as unknown as MeasuresResponse

const REPORT = {
  root: { radicals: RADICALS, root_class: 'sound', profile: 'msa' },
  measure_id: 'II',
  notice: 'Generation notice.',
  all_rules_unverified: true,
  entries: [
    { stem_type: 'perfective_active', features: { aspect: 'perfective', voice: 'active' },
      result: { success: true, issues: [], notice: 'n', all_rules_unverified: true,
        stem: { root: { radicals: RADICALS, root_class: 'sound', profile: 'msa' },
          measure_id: 'II', stem_type: 'perfective_active',
          underlying: SURFACE, surface: SURFACE, operations: [] } } },
    { stem_type: 'imperative', features: { mood: 'imperative', voice: 'active' },
      result: { success: false, stem: null, notice: 'n', all_rules_unverified: true,
        issues: [{ code: 'TEMPLATE_NOT_ENCODED', severity: 'error', message: 'No template here.' }] } },
  ],
} as unknown as GenerationReport

const AMBIGUOUS = {
  success: true, input: SURFACE, ambiguous: true, rejected: [], issues: [],
  notice: 'Recognition notice.', all_rules_unverified: true,
  candidates: [
    { root: { radicals: RADICALS, root_class: 'sound', profile: 'msa' }, measure_id: 'II',
      stem_type: 'perfective_active', lexical_vowel: null, surface: SURFACE, features: {},
      explanation: 'First explanation. Unverified.' },
    { root: { radicals: RADICALS, root_class: 'sound', profile: 'msa' }, measure_id: 'V',
      stem_type: 'perfective_active', lexical_vowel: null, surface: SURFACE, features: {},
      explanation: 'Second explanation. Unverified.' },
  ],
} as unknown as AnalysisResult

const FAILED_ANALYSIS = {
  success: false, input: 'x', candidates: [], ambiguous: false,
  rejected: [{ measure_id: 'II', stem_type: 'perfective_active', code: 'ROOT_CLASS_UNSUPPORTED',
    message: 'Weak roots are not supported.' }],
  issues: [{ code: 'NO_SUPPORTED_ANALYSIS', severity: 'error', message: 'Every candidate was rejected.' }],
  notice: 'Recognition notice.', all_rules_unverified: true,
} as unknown as AnalysisResult

const pageText = () => document.body.textContent ?? ''

describe('RootPatternPage', () => {
  beforeEach(() => {
    vi.mocked(getMeasures).mockReset()
    vi.mocked(generateStems).mockReset()
    vi.mocked(analyzeForm).mockReset()
    vi.mocked(getMeasures).mockResolvedValue(MEASURES)
  })
  afterEach(cleanup)

  it('renders the title and the unverified warning', async () => {
    render(<RootPatternPage />)
    await waitFor(() => expect(getMeasures).toHaveBeenCalled())
    expect(pageText()).toContain('Root-and-Pattern Engine')
    expect(pageText()).toContain('unverified')
  })

  it('uses right-to-left direction for the Arabic inputs', () => {
    render(<RootPatternPage />)
    const input = screen.getByLabelText('Root (3 or 4 Arabic letters)')
    expect(input.getAttribute('dir')).toBe('rtl')
    expect(input.getAttribute('lang')).toBe('ar')
  })

  it('keeps Generate disabled until the root is valid and the notice is acknowledged', () => {
    render(<RootPatternPage />)
    const button = screen.getByRole('button', { name: 'Generate' }) as HTMLButtonElement
    expect(button.disabled).toBe(true)
    fireEvent.change(screen.getByLabelText('Root (3 or 4 Arabic letters)'), { target: { value: ROOT } })
    expect(button.disabled).toBe(true)
    fireEvent.click(screen.getByRole('checkbox'))
    expect(button.disabled).toBe(false)
    fireEvent.change(screen.getByLabelText('Root (3 or 4 Arabic letters)'), { target: { value: '\u0643\u062a' } })
    expect(button.disabled).toBe(true)
  })

  it('marks catalogue-only measures as disabled options', async () => {
    render(<RootPatternPage />)
    const option = (await screen.findByRole('option', { name: 'XI (catalogue only)' })) as HTMLOptionElement
    expect(option.disabled).toBe(true)
  })

  it('sends the radicals, measure and acknowledgement', async () => {
    vi.mocked(generateStems).mockResolvedValue(REPORT)
    render(<RootPatternPage />)
    await screen.findByRole('option', { name: 'II' })
    fireEvent.change(screen.getByLabelText('Root (3 or 4 Arabic letters)'), { target: { value: ROOT } })
    fireEvent.click(screen.getByRole('checkbox'))
    fireEvent.click(screen.getByRole('button', { name: 'Generate' }))
    await waitFor(() => expect(generateStems).toHaveBeenCalledTimes(1))
    expect(generateStems).toHaveBeenCalledWith({
      radicals: RADICALS, measure_id: 'II', acknowledge_unverified: true,
    })
  })

  it('shows generated stems and unsupported cells with their reason', async () => {
    vi.mocked(generateStems).mockResolvedValue(REPORT)
    render(<RootPatternPage />)
    await screen.findByRole('option', { name: 'II' })
    fireEvent.change(screen.getByLabelText('Root (3 or 4 Arabic letters)'), { target: { value: ROOT } })
    fireEvent.click(screen.getByRole('checkbox'))
    fireEvent.click(screen.getByRole('button', { name: 'Generate' }))
    await waitFor(() => expect(pageText()).toContain(SURFACE))
    expect(pageText()).toContain('Perfective active')
    expect(pageText()).toContain('Not generated')
    expect(pageText()).toContain('TEMPLATE_NOT_ENCODED')
    expect(pageText()).toContain('Generation notice.')
  })

  it('shows ambiguity and does not prefer an analysis', async () => {
    vi.mocked(analyzeForm).mockResolvedValue(AMBIGUOUS)
    render(<RootPatternPage />)
    fireEvent.click(screen.getByRole('checkbox'))
    fireEvent.change(screen.getByLabelText('Recognise a fully vocalized stem'), { target: { value: SURFACE } })
    fireEvent.click(screen.getByRole('button', { name: 'Analyze' }))
    await waitFor(() => expect(pageText()).toContain('2 analyses fit this form; none is preferred.'))
    expect(analyzeForm).toHaveBeenCalledWith({ text: SURFACE, acknowledge_unverified: true })
    expect(pageText()).toContain('First explanation')
    expect(pageText()).toContain('Second explanation')
  })

  it('shows failed recognition with rejected candidates', async () => {
    vi.mocked(analyzeForm).mockResolvedValue(FAILED_ANALYSIS)
    render(<RootPatternPage />)
    fireEvent.click(screen.getByRole('checkbox'))
    fireEvent.change(screen.getByLabelText('Recognise a fully vocalized stem'), { target: { value: 'x' } })
    fireEvent.click(screen.getByRole('button', { name: 'Analyze' }))
    await waitFor(() => expect(pageText()).toContain('NO_SUPPORTED_ANALYSIS'))
    expect(pageText()).toContain('ROOT_CLASS_UNSUPPORTED')
  })

  it('shows a request error', async () => {
    vi.mocked(generateStems).mockRejectedValue(new Error('Cannot reach the MIZAN backend.'))
    render(<RootPatternPage />)
    await screen.findByRole('option', { name: 'II' })
    fireEvent.change(screen.getByLabelText('Root (3 or 4 Arabic letters)'), { target: { value: ROOT } })
    fireEvent.click(screen.getByRole('checkbox'))
    fireEvent.click(screen.getByRole('button', { name: 'Generate' }))
    await waitFor(() => expect(screen.getByRole('alert').textContent).toContain('Cannot reach'))
  })
})