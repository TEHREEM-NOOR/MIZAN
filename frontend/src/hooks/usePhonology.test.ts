import { describe, it, expect, vi, beforeEach } from 'vitest'
import { act, renderHook, waitFor } from '@testing-library/react'

import { usePhonology } from './usePhonology'

import {
  getFeatures,
  getSound,
  getSounds,
} from '../services/phonology'

vi.mock('../services/phonology', () => ({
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

describe('usePhonology', () => {
  beforeEach(() => {
    vi.clearAllMocks()

    vi.mocked(getSounds).mockResolvedValue(mockInventory)
    vi.mocked(getFeatures).mockResolvedValue(mockFeatures)
    vi.mocked(getSound).mockResolvedValue(mockSound)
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

  it('loads feature definitions', async () => {
    const { result } = renderHook(() => usePhonology())

    await waitFor(() => {
      expect(result.current.featuresStatus).toBe('success')
    })

    expect(result.current.features).toEqual(mockFeatures)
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
})