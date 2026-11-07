import '@testing-library/jest-dom/vitest'
import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
  within,
} from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { ApiError } from '../../services/apiClient'
import {
  getPolicies,
  processText,
  type PoliciesResponse,
  type PolicyDefinition,
  type TextProcessResponse,
} from '../../services/textProcessing'
import TextProcessingPage from './TextProcessingPage'

vi.mock('../../services/textProcessing', () => ({
  getPolicies: vi.fn(),
  processText: vi.fn(),
}))

const KAF = '\u0643'
const FATHA = '\u064e'
const WORD = KAF + FATHA

function policy(name: string, quranic: boolean): PolicyDefinition {
  return {
    policy: name,
    kind: 'test',
    description: `Description of ${name}.`,
    changes: 'x',
    preserves: 'x',
    reason: 'x',
    limitations: `Limits of ${name}.`,
    suitable_for_msa: true,
    suitable_for_quranic: quranic,
  }
}

const POLICIES: PoliciesResponse = {
  default_policy: 'none',
  policies: [
    policy('none', true),
    policy('unicode_nfc', true),
    policy('unicode_nfd', true),
    policy('remove_diacritics', false),
    policy('remove_tatweel', false),
    policy('normalize_alif', false),
    policy('normalize_hamza', false),
  ],
}

function response(overrides: Partial<TextProcessResponse> = {}): TextProcessResponse {
  return {
    original_text: WORD,
    profile: 'msa',
    normalization_policy: 'none',
    normalized_text: WORD,
    characters: [
      {
        position: 0,
        character: KAF,
        code_point: 'U+0643',
        unicode_name: 'ARABIC LETTER KAF',
        unicode_category: 'Lo',
        combining_class: 0,
        character_type: 'arabic_letter',
        is_arabic_letter: true,
        is_combining_mark: false,
        is_arabic_script: true,
        diacritic_name: null,
      },
      {
        position: 1,
        character: FATHA,
        code_point: 'U+064E',
        unicode_name: 'ARABIC FATHA',
        unicode_category: 'Mn',
        combining_class: 30,
        character_type: 'arabic_diacritic',
        is_arabic_letter: false,
        is_combining_mark: true,
        is_arabic_script: true,
        diacritic_name: 'fatha',
      },
    ],
    orthography: [
      {
        position: 0,
        character: KAF,
        category: 'base_letter',
        family: 'letter',
        is_letter: true,
        is_ordinary_diacritic: false,
        is_quranic_specific: false,
        is_arabic_punctuation: false,
      },
      {
        position: 1,
        character: FATHA,
        category: 'short_vowel',
        family: 'diacritic',
        is_letter: false,
        is_ordinary_diacritic: true,
        is_quranic_specific: false,
        is_arabic_punctuation: false,
      },
    ],
    orthography_summary: { base_letter: 1, short_vowel: 1 },
    tokens: [{ index: 0, text: WORD, start: 0, end: 2, token_type: 'arabic_word' }],
    normalization: {
      policy: 'none',
      profile: 'msa',
      original_text: WORD,
      normalized_text: WORD,
      changed: false,
      length_before: 2,
      length_after: 2,
      warnings: [],
    },
    warnings: [],
    metadata: {
      processor_version: 'm2.5',
      profile: 'msa',
      profile_note: 'MSA profile note.',
      offsets_unit: 'unicode_code_points',
      character_count: 2,
      token_count: 1,
      normalization_applied: false,
      morphological_analysis_performed: false,
    },
    ...overrides,
  }
}

function renderPage() {
  return render(
    <MemoryRouter>
      <TextProcessingPage />
    </MemoryRouter>,
  )
}

async function pageReady() {
  renderPage()
  // Wait until the policy list has loaded from the (mocked) API.
  await screen.findByRole('option', { name: 'remove_diacritics' })
}

function typeText(value: string) {
  fireEvent.change(screen.getByLabelText('Arabic text'), { target: { value } })
}

beforeEach(() => {
  vi.mocked(getPolicies).mockResolvedValue(POLICIES)
  vi.mocked(processText).mockResolvedValue(response())
})

afterEach(() => {
  cleanup()
  vi.clearAllMocks()
})

describe('TextProcessingPage', () => {
  it('renders the form with MSA and "none" as defaults', async () => {
    await pageReady()
    expect(
      screen.getByRole('heading', { name: 'Arabic Text Processing Lab' }),
    ).toBeInTheDocument()
    expect(screen.getByLabelText('Profile')).toHaveValue('msa')
    expect(screen.getByLabelText('Normalization')).toHaveValue('none')
    expect(screen.getByRole('button', { name: 'Process' })).toBeEnabled()
    expect(processText).not.toHaveBeenCalled() // nothing runs on load
  })

  it('shows the Arabic input as right-to-left Arabic', async () => {
    await pageReady()
    const input = screen.getByLabelText('Arabic text')
    expect(input).toHaveAttribute('dir', 'rtl')
    expect(input).toHaveAttribute('lang', 'ar')
  })

  it('offers all 7 policies for MSA and only 3 for Quranic', async () => {
    await pageReady()
    const select = screen.getByLabelText('Normalization')
    expect(within(select).getAllByRole('option')).toHaveLength(7)

    fireEvent.change(screen.getByLabelText('Profile'), {
      target: { value: 'quranic' },
    })
    const names = within(select)
      .getAllByRole('option')
      .map((o) => (o as HTMLOptionElement).value)
    expect(names).toEqual(['none', 'unicode_nfc', 'unicode_nfd'])
  })

  it('falls back to "none" when the new profile rejects the chosen policy', async () => {
    await pageReady()
    fireEvent.change(screen.getByLabelText('Normalization'), {
      target: { value: 'remove_diacritics' },
    })
    expect(screen.getByLabelText('Normalization')).toHaveValue('remove_diacritics')

    fireEvent.change(screen.getByLabelText('Profile'), {
      target: { value: 'quranic' },
    })
    expect(screen.getByLabelText('Normalization')).toHaveValue('none')
  })

  it('fills the input from an example button', async () => {
    await pageReady()
    fireEvent.click(screen.getByRole('button', { name: 'Hamza' }))
    expect(screen.getByLabelText('Arabic text')).toHaveValue(
      '\u0623\u064e\u0643\u064e\u0644\u064e',
    )
  })

  it('sends the text exactly as typed, with the chosen profile and policy', async () => {
    await pageReady()
    const typed = '  ' + WORD + ' '
    typeText(typed)
    fireEvent.change(screen.getByLabelText('Normalization'), {
      target: { value: 'unicode_nfc' },
    })
    fireEvent.click(screen.getByRole('button', { name: 'Process' }))

    await waitFor(() => expect(processText).toHaveBeenCalledTimes(1))
    expect(processText).toHaveBeenCalledWith({
      text: typed, // not trimmed, not normalized
      profile: 'msa',
      normalization_policy: 'unicode_nfc',
    })
  })

  it('shows a loading state while the request is running', async () => {
    vi.mocked(processText).mockReturnValue(new Promise(() => {}))
    await pageReady()
    typeText(WORD)
    fireEvent.click(screen.getByRole('button', { name: 'Process' }))

    expect(await screen.findByRole('button', { name: 'Processing...' })).toBeDisabled()
    expect(screen.getByRole('status')).toHaveTextContent('Processing...')
  })

  it('shows the results from the real response shape', async () => {
    await pageReady()
    typeText(WORD)
    fireEvent.click(screen.getByRole('button', { name: 'Process' }))

    expect(await screen.findByText(/2 characters, 1 tokens/)).toBeInTheDocument()
    expect(screen.getByText(/Morphological analysis performed: no/)).toBeInTheDocument()
    for (const name of [
      'Normalization',
      'Tokenization',
      'Orthographic classification',
      'Character inspection',
    ]) {
      expect(screen.getByRole('heading', { name })).toBeInTheDocument()
    }
    expect(screen.getByText('U+064E')).toBeInTheDocument()
    expect(screen.getByText('ARABIC LETTER KAF')).toBeInTheDocument()
    expect(screen.getByText('0 to 2')).toBeInTheDocument()
    expect(screen.getByText(/No normalization was applied/)).toBeInTheDocument()
  })

  it('shows original and result side by side with warnings when normalized', async () => {
    vi.mocked(processText).mockResolvedValue(
      response({
        normalized_text: KAF,
        normalization_policy: 'remove_diacritics',
        warnings: ['This policy removes or merges distinctions.'],
        normalization: {
          policy: 'remove_diacritics',
          profile: 'msa',
          original_text: WORD,
          normalized_text: KAF,
          changed: true,
          length_before: 2,
          length_after: 1,
          warnings: ['This policy removes or merges distinctions.'],
        },
      }),
    )
    await pageReady()
    typeText(WORD)
    fireEvent.click(screen.getByRole('button', { name: 'Process' }))

    expect(await screen.findByText(/The text was changed/)).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Original' })).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Result' })).toBeInTheDocument()
    expect(
      screen.getAllByText('This policy removes or merges distinctions.').length,
    ).toBeGreaterThan(0)
  })

  it('shows the backend validation error and its details', async () => {
    vi.mocked(processText).mockRejectedValue(
      new ApiError('Request validation failed.', 422, 'validation_error', [
        { loc: ['body', 'text'], msg: 'Text must contain at least one Arabic letter.' },
      ]),
    )
    await pageReady()
    typeText('hello')
    fireEvent.click(screen.getByRole('button', { name: 'Process' }))

    const alert = await screen.findByRole('alert')
    expect(alert).toHaveTextContent('Request validation failed.')
    expect(alert).toHaveTextContent('Text must contain at least one Arabic letter.')
    expect(screen.getByRole('button', { name: 'Process' })).toBeEnabled()
  })

  it('shows a network error message', async () => {
    vi.mocked(processText).mockRejectedValue(
      new ApiError('Cannot reach the MIZAN backend. Check that it is running.', 0, 'network_error'),
    )
    await pageReady()
    typeText(WORD)
    fireEvent.click(screen.getByRole('button', { name: 'Process' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Cannot reach the MIZAN backend')
  })

  it('still works with "none" when the policy list cannot be loaded', async () => {
    vi.mocked(getPolicies).mockRejectedValue(new Error('down'))
    renderPage()
    expect(await screen.findByText(/Could not load the policy list/)).toBeInTheDocument()
    expect(screen.getByLabelText('Normalization')).toHaveValue('none')
  })

  it('clears the input and the results', async () => {
    await pageReady()
    typeText(WORD)
    fireEvent.click(screen.getByRole('button', { name: 'Process' }))
    await screen.findByText(/2 characters, 1 tokens/)

    fireEvent.click(screen.getByRole('button', { name: 'Clear' }))
    expect(screen.getByLabelText('Arabic text')).toHaveValue('')
    expect(screen.queryByText(/2 characters, 1 tokens/)).not.toBeInTheDocument()
  })
})