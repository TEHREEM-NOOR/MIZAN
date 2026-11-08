import { describe, it, expect, vi, beforeEach } from 'vitest'
import { act, renderHook, waitFor } from '@testing-library/react'

import { usePhonology } from './usePhonology'

import {
  compareSounds,
  getFeatures,
  getSound,
  getSounds,
  type ComparisonResponse,
} from '../services/phonology'

vi.mock('../services/phonology', () => ({
  compareSounds: vi.fn(),
  getFeatures: vi.fn(),
  getSound: vi.fn(),
  getSounds: vi.fn(),
}))

const mockSound = {
  sound_id: 'msa-c-b',
  kind: 'consonant' as const,
  profile: 'msa' as const,
  ipa: 'b',
  graphemes: ['\u0628'],
  features: {
    place: 'bilabial' as const,
    manner: 'stop' as const,
    voicing: 'voiced' as const,
    pharyngealized: false,
  },
  realizations: [],
  explanation: 'Voiced bilabial stop.',
  provenance: {
    evidence_status: 'generalization' as const,
    verification: 'unverified' as const,
    sources: [],
    notes: null,
  },
  schema_version: '1',
}

const mockInventory = {
  count: 1,
  unverified_count: 1,
  notice: 'Provisional inventory.',
  warnings: [] as string[],
  sounds: [mockSound],
}

const mockFeatures = {
  features: [],
}

const mockComparison: ComparisonResponse = {
  sound_ids: ['msa-c-b', 'msa-c-m'],
  kinds: ['consonant', 'consonant'],
  comparable: true,
  shared: [],
  differing: [
    {
      feature: 'manner',
      values: [
        { sound_id: 'msa-c-b', value: 'stop', description: null },
        { sound_id: 'msa-c-m', value: 'nasal', description: null },
      ],
    },
  ],
  differing_count: 1,
  unverified_count: 2,
  notice: 'Computed from provisional records.',
  notes: [],
}

describe('usePhonology', () => {
  beforeEach(() => {
    vi.clearAllMocks()

    vi.mocked(getSounds).mockResolvedValue(mockInventory)
    vi.mocked(getFeatures).mockResolvedValue(mockFeatures)
    vi.mocked(getSound).mockResolvedValue(mockSound)
    vi.mocked(compareSounds).mockResolvedValue(mockComparison)
  })

  it('loads the initial inventory', async () => {
    const { result } = renderHook(() => usePhonology())

    await waitFor(() => {
      expect(result.current.inventoryStatus).toBe('success')
    })

    expect(result.current.inventory?.count).toBe(1)
    expect(getSounds).toHaveBeenCalled()
  })

  it('does not include realizations in search by default', async () => {
    const { result } = renderHook(() => usePhonology())

    await waitFor(() => {
      expect(result.current.inventoryStatus).toBe('success')
    })

    expect(getSounds).toHaveBeenCalledWith(
      expect.objectContaining({ include_realizations: false }),
    )
  })

  it('loads consonant feature definitions first', async () => {
    const { result } = renderHook(() => usePhonology())

    await waitFor(() => {
      expect(result.current.featuresStatus).toBe('success')
    })

    expect(result.current.features).toEqual(mockFeatures)
    expect(getFeatures).toHaveBeenCalledWith('consonant')
  })

  it('loads vowel feature definitions when the kind changes', async () => {
    const { result } = renderHook(() => usePhonology())

    await waitFor(() => {
      expect(result.current.featuresStatus).toBe('success')
    })

    await act(async () => {
      result.current.updateFilters({ kind: 'vowel' })
    })

    await waitFor(() => {
      expect(getFeatures).toHaveBeenCalledWith('vowel')
    })
  })

  it('clears kind-specific filters when the kind changes', async () => {
    const { result } = renderHook(() => usePhonology())

    await act(async () => {
      result.current.updateFilters({ place: 'bilabial' })
    })
    await act(async () => {
      result.current.updateFilters({ kind: 'vowel' })
    })

    expect(result.current.filters.kind).toBe('vowel')
    expect(result.current.filters.place).toBeUndefined()
  })

  it('selects a sound and loads its detail', async () => {
    const { result } = renderHook(() => usePhonology())

    await waitFor(() => {
      expect(result.current.inventoryStatus).toBe('success')
    })

    await act(async () => {
      await result.current.selectSound('msa-c-b')
    })

    expect(getSound).toHaveBeenCalledWith('msa-c-b')
    expect(result.current.selectedSound?.sound_id).toBe('msa-c-b')
    expect(result.current.detailStatus).toBe('success')
  })

  it('clears the selected sound', async () => {
    const { result } = renderHook(() => usePhonology())

    await waitFor(() => {
      expect(result.current.inventoryStatus).toBe('success')
    })

    await act(async () => {
      await result.current.selectSound('msa-c-b')
    })

    await act(async () => {
      await result.current.selectSound(null)
    })

    expect(result.current.selectedSound).toBeNull()
    expect(result.current.detailStatus).toBe('idle')
  })

  it('updates filters and reloads inventory', async () => {
    const { result } = renderHook(() => usePhonology())

    await waitFor(() => {
      expect(result.current.inventoryStatus).toBe('success')
    })

    await act(async () => {
      result.current.updateFilters({ place: 'bilabial' })
    })

    await waitFor(() => {
      expect(getSounds).toHaveBeenCalledWith(
        expect.objectContaining({ place: 'bilabial' }),
      )
    })
  })

  it('resets filters', async () => {
    const { result } = renderHook(() => usePhonology())

    await act(async () => {
      result.current.updateFilters({ place: 'bilabial' })
    })

    await act(async () => {
      result.current.resetFilters()
    })

    expect(result.current.filters).toEqual({
      kind: 'consonant',
      profile: 'msa',
      include_realizations: false,
    })
  })

  it('handles inventory errors', async () => {
    vi.mocked(getSounds).mockRejectedValue(new Error('Backend unavailable'))

    const { result } = renderHook(() => usePhonology())

    await waitFor(() => {
      expect(result.current.inventoryStatus).toBe('error')
    })

    expect(result.current.inventoryError).toBe('Backend unavailable')
  })

  it('handles feature errors', async () => {
    vi.mocked(getFeatures).mockRejectedValue(
      new Error('Feature service unavailable'),
    )

    const { result } = renderHook(() => usePhonology())

    await waitFor(() => {
      expect(result.current.featuresStatus).toBe('error')
    })

    expect(result.current.featuresError).toBe('Feature service unavailable')
  })

  it('handles detail errors', async () => {
    vi.mocked(getSound).mockRejectedValue(new Error('Sound not found'))

    const { result } = renderHook(() => usePhonology())

    await waitFor(() => {
      expect(result.current.inventoryStatus).toBe('success')
    })

    await act(async () => {
      await result.current.selectSound('msa-c-b')
    })

    expect(result.current.detailStatus).toBe('error')
    expect(result.current.detailError).toBe('Sound not found')
  })

  it('supports inventory refresh', async () => {
    const { result } = renderHook(() => usePhonology())

    await waitFor(() => {
      expect(result.current.inventoryStatus).toBe('success')
    })

    await act(async () => {
      await result.current.refreshInventory()
    })

    expect(getSounds).toHaveBeenCalledTimes(2)
  })

  it('toggles sounds for comparison and runs the comparison', async () => {
    const { result } = renderHook(() => usePhonology())

    await act(async () => {
      result.current.toggleCompare('msa-c-b')
    })
    await act(async () => {
      result.current.toggleCompare('msa-c-m')
    })

    expect(result.current.compareIds).toEqual(['msa-c-b', 'msa-c-m'])

    await act(async () => {
      await result.current.runCompare()
    })

    expect(compareSounds).toHaveBeenCalledWith(['msa-c-b', 'msa-c-m'])
    expect(result.current.comparison?.differing_count).toBe(1)
    expect(result.current.comparisonStatus).toBe('success')
  })

  it('does not run a comparison with fewer than two sounds', async () => {
    const { result } = renderHook(() => usePhonology())

    await act(async () => {
      result.current.toggleCompare('msa-c-b')
    })
    await act(async () => {
      await result.current.runCompare()
    })

    expect(compareSounds).not.toHaveBeenCalled()
  })

  it('allows at most four sounds in a comparison', async () => {
    const { result } = renderHook(() => usePhonology())

    for (const id of ['a', 'b', 'c', 'd', 'e']) {
      await act(async () => {
        result.current.toggleCompare(`msa-c-${id}`)
      })
    }

    expect(result.current.compareIds).toHaveLength(4)
  })

  it('removes a sound when toggled twice and clears everything', async () => {
    const { result } = renderHook(() => usePhonology())

    await act(async () => {
      result.current.toggleCompare('msa-c-b')
    })
    await act(async () => {
      result.current.toggleCompare('msa-c-b')
    })
    expect(result.current.compareIds).toEqual([])

    await act(async () => {
      result.current.toggleCompare('msa-c-b')
    })
    await act(async () => {
      result.current.clearCompare()
    })
    expect(result.current.compareIds).toEqual([])
    expect(result.current.comparison).toBeNull()
  })

  it('reports comparison errors', async () => {
    vi.mocked(compareSounds).mockRejectedValue(new Error('Compare failed'))

    const { result } = renderHook(() => usePhonology())

    await act(async () => {
      result.current.toggleCompare('msa-c-b')
    })
    await act(async () => {
      result.current.toggleCompare('msa-c-m')
    })
    await act(async () => {
      await result.current.runCompare()
    })

    expect(result.current.comparisonStatus).toBe('error')
    expect(result.current.comparisonError).toBe('Compare failed')
  })
})