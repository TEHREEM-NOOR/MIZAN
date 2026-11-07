
import {
  useCallback,
  useEffect,
  useRef,
  useState,
} from 'react'

import {
  getFeatures,
  getSound,
  getSounds,
  type Consonant,
  type FeaturesResponse,
  type SoundFilters,
  type SoundListResponse,
} from '../services/phonology'

import { ApiError } from '../services/apiClient'

// -----------------------------------------------------------------------------
// State types
// -----------------------------------------------------------------------------

export type RequestStatus =
  | 'idle'
  | 'loading'
  | 'success'
  | 'error'

export interface PhonologyState {
  inventory: SoundListResponse | null
  features: FeaturesResponse | null

  selectedSound: Consonant | null

  inventoryStatus: RequestStatus
  featuresStatus: RequestStatus
  detailStatus: RequestStatus

  inventoryError: string | null
  featuresError: string | null
  detailError: string | null
}

const INITIAL_STATE: PhonologyState = {
  inventory: null,
  features: null,
  selectedSound: null,

  inventoryStatus: 'idle',
  featuresStatus: 'idle',
  detailStatus: 'idle',

  inventoryError: null,
  featuresError: null,
  detailError: null,
}

// -----------------------------------------------------------------------------
// Error handling
// -----------------------------------------------------------------------------

function errorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    return error.message
  }

  if (error instanceof Error) {
    return error.message
  }

  return 'An unexpected error occurred while loading phonology data.'
}

// -----------------------------------------------------------------------------
// Hook
// -----------------------------------------------------------------------------

export function usePhonology() {
  const [state, setState] =
    useState<PhonologyState>(INITIAL_STATE)

  const [filters, setFilters] = useState<SoundFilters>({
    kind: 'consonant',
    profile: 'msa',
    include_realizations: false,
  })

  const inventoryRequestId = useRef(0)
  const featureRequestId = useRef(0)
  const detailRequestId = useRef(0)

  const selectedSoundId = useRef<string | null>(null)

  // ---------------------------------------------------------------------------
  // Inventory
  // ---------------------------------------------------------------------------

  const loadInventory = useCallback(async () => {
    const requestId = ++inventoryRequestId.current

    setState((previous) => ({
      ...previous,
      inventoryStatus: 'loading',
      inventoryError: null,
    }))

    try {
      const result = await getSounds(filters)

      if (requestId !== inventoryRequestId.current) {
        return
      }

      setState((previous) => {
        const stillSelected = result.sounds.some(
          (sound) =>
            sound.sound_id === selectedSoundId.current,
        )

        return {
          ...previous,
          inventory: result,
          selectedSound: stillSelected
            ? previous.selectedSound
            : null,
          inventoryStatus: 'success',
          inventoryError: null,
          detailStatus: stillSelected
            ? previous.detailStatus
            : 'idle',
          detailError: null,
        }
      })

      if (
        selectedSoundId.current &&
        !result.sounds.some(
          (sound) =>
            sound.sound_id === selectedSoundId.current,
        )
      ) {
        selectedSoundId.current = null
        detailRequestId.current++
      }
    } catch (error) {
      if (requestId !== inventoryRequestId.current) {
        return
      }

      setState((previous) => ({
        ...previous,
        inventoryStatus: 'error',
        inventoryError: errorMessage(error),
      }))
    }
  }, [filters])

  // ---------------------------------------------------------------------------
  // Feature definitions
  // ---------------------------------------------------------------------------

  const loadFeatures = useCallback(async () => {
    const requestId = ++featureRequestId.current

    setState((previous) => ({
      ...previous,
      featuresStatus: 'loading',
      featuresError: null,
    }))

    try {
      const result = await getFeatures()

      if (requestId !== featureRequestId.current) {
        return
      }

      setState((previous) => ({
        ...previous,
        features: result,
        featuresStatus: 'success',
        featuresError: null,
      }))
    } catch (error) {
      if (requestId !== featureRequestId.current) {
        return
      }

      setState((previous) => ({
        ...previous,
        featuresStatus: 'error',
        featuresError: errorMessage(error),
      }))
    }
  }, [])

  // ---------------------------------------------------------------------------
  // Selected sound detail
  // ---------------------------------------------------------------------------

  const selectSound = useCallback(async (
    soundId: string | null,
  ) => {
    selectedSoundId.current = soundId

    const requestId = ++detailRequestId.current

    if (!soundId) {
      setState((previous) => ({
        ...previous,
        selectedSound: null,
        detailStatus: 'idle',
        detailError: null,
      }))
      return
    }

    // Display the inventory record immediately while detail loads.
    setState((previous) => ({
      ...previous,
      selectedSound:
        previous.inventory?.sounds.find(
          (sound) => sound.sound_id === soundId,
        ) ?? null,
      detailStatus: 'loading',
      detailError: null,
    }))

    try {
      const result = await getSound(soundId)

      if (
        requestId !== detailRequestId.current ||
        selectedSoundId.current !== soundId
      ) {
        return
      }

      setState((previous) => ({
        ...previous,
        selectedSound: result,
        detailStatus: 'success',
        detailError: null,
      }))
    } catch (error) {
      if (
        requestId !== detailRequestId.current ||
        selectedSoundId.current !== soundId
      ) {
        return
      }

      setState((previous) => ({
        ...previous,
        detailStatus: 'error',
        detailError: errorMessage(error),
      }))
    }
  }, [])

  // ---------------------------------------------------------------------------
  // Filter updates
  // ---------------------------------------------------------------------------

  const updateFilters = useCallback((
    updates: Partial<SoundFilters>,
  ) => {
    setFilters((previous) => ({
      ...previous,
      ...updates,
    }))

    // Invalidate any pending detail request.
    selectedSoundId.current = null
    detailRequestId.current++

    setState((previous) => ({
      ...previous,
      selectedSound: null,
      detailStatus: 'idle',
      detailError: null,
    }))
  }, [])

  const resetFilters = useCallback(() => {
    setFilters({
      kind: 'consonant',
      profile: 'msa',
      include_realizations: false,
    })

    selectedSoundId.current = null
    detailRequestId.current++

    setState((previous) => ({
      ...previous,
      selectedSound: null,
      detailStatus: 'idle',
      detailError: null,
    }))
  }, [])

  // ---------------------------------------------------------------------------
  // Initial loading and filter-driven loading
  // ---------------------------------------------------------------------------

  useEffect(() => {
    void loadInventory()
  }, [loadInventory])

  useEffect(() => {
    void loadFeatures()
  }, [loadFeatures])

  // Invalidate requests on unmount.
  useEffect(() => {
    return () => {
      inventoryRequestId.current++
      featureRequestId.current++
      detailRequestId.current++
    }
  }, [])

  // ---------------------------------------------------------------------------
  // Public API
  // ---------------------------------------------------------------------------

  return {
    ...state,

    filters,

    updateFilters,
    resetFilters,

    selectSound,

    refreshInventory: loadInventory,
    refreshFeatures: loadFeatures,
  }
}
