import { useCallback, useEffect, useRef, useState } from 'react'

import {
  compareSounds,
  getFeatures,
  getSound,
  getSounds,
  type ComparisonResponse,
  type FeaturesResponse,
  type Sound,
  type SoundFilters,
  type SoundListResponse,
} from '../services/phonology'

import { ApiError } from '../services/apiClient'

export type RequestStatus = 'idle' | 'loading' | 'success' | 'error'

export const MAX_COMPARE = 4

export interface PhonologyState {
  inventory: SoundListResponse | null
  features: FeaturesResponse | null

  selectedSound: Sound | null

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

const DEFAULT_FILTERS: SoundFilters = {
  kind: 'consonant',
  profile: 'msa',
  include_realizations: false,
}

function errorMessage(error: unknown): string {
  if (error instanceof ApiError) return error.message
  if (error instanceof Error) return error.message
  return 'An unexpected error occurred while loading phonology data.'
}

export function usePhonology() {
  const [state, setState] = useState<PhonologyState>(INITIAL_STATE)
  const [filters, setFilters] = useState<SoundFilters>(DEFAULT_FILTERS)

  const [compareIds, setCompareIds] = useState<string[]>([])
  const [comparison, setComparison] = useState<ComparisonResponse | null>(null)
  const [comparisonStatus, setComparisonStatus] =
    useState<RequestStatus>('idle')
  const [comparisonError, setComparisonError] = useState<string | null>(null)

  const inventoryRequestId = useRef(0)
  const featureRequestId = useRef(0)
  const detailRequestId = useRef(0)
  const comparisonRequestId = useRef(0)
  const selectedSoundId = useRef<string | null>(null)

  const featureKind = filters.kind ?? 'consonant'

  const loadInventory = useCallback(async () => {
    const requestId = ++inventoryRequestId.current

    setState((previous) => ({
      ...previous,
      inventoryStatus: 'loading',
      inventoryError: null,
    }))

    try {
      const result = await getSounds(filters)

      if (requestId !== inventoryRequestId.current) return

      const stillSelected = result.sounds.some(
        (sound) => sound.sound_id === selectedSoundId.current,
      )

      if (selectedSoundId.current && !stillSelected) {
        selectedSoundId.current = null
        detailRequestId.current++
      }

      setState((previous) => ({
        ...previous,
        inventory: result,
        selectedSound: stillSelected ? previous.selectedSound : null,
        inventoryStatus: 'success',
        inventoryError: null,
        detailStatus: stillSelected ? previous.detailStatus : 'idle',
        detailError: null,
      }))
    } catch (error) {
      if (requestId !== inventoryRequestId.current) return

      setState((previous) => ({
        ...previous,
        inventoryStatus: 'error',
        inventoryError: errorMessage(error),
      }))
    }
  }, [filters])

  const loadFeatures = useCallback(async () => {
    const requestId = ++featureRequestId.current

    setState((previous) => ({
      ...previous,
      featuresStatus: 'loading',
      featuresError: null,
    }))

    try {
      const result = await getFeatures(featureKind)

      if (requestId !== featureRequestId.current) return

      setState((previous) => ({
        ...previous,
        features: result,
        featuresStatus: 'success',
        featuresError: null,
      }))
    } catch (error) {
      if (requestId !== featureRequestId.current) return

      setState((previous) => ({
        ...previous,
        featuresStatus: 'error',
        featuresError: errorMessage(error),
      }))
    }
  }, [featureKind])

  const selectSound = useCallback(async (soundId: string | null) => {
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

  const updateFilters = useCallback((updates: Partial<SoundFilters>) => {
    setFilters((previous) => {
      const next: SoundFilters = { ...previous, ...updates }
      if (updates.kind !== undefined && updates.kind !== previous.kind) {
        // Consonant and vowel filters do not apply to each other.
        next.place = undefined
        next.manner = undefined
        next.voicing = undefined
        next.pharyngealized = undefined
        next.quality = undefined
        next.length = undefined
      }
      return next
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

  const resetFilters = useCallback(() => {
    setFilters(DEFAULT_FILTERS)

    selectedSoundId.current = null
    detailRequestId.current++

    setState((previous) => ({
      ...previous,
      selectedSound: null,
      detailStatus: 'idle',
      detailError: null,
    }))
  }, [])

  const toggleCompare = useCallback((soundId: string) => {
    comparisonRequestId.current++
    setComparison(null)
    setComparisonStatus('idle')
    setComparisonError(null)
    setCompareIds((previous) => {
      if (previous.includes(soundId)) {
        return previous.filter((id) => id !== soundId)
      }
      if (previous.length >= MAX_COMPARE) return previous
      return [...previous, soundId]
    })
  }, [])

  const clearCompare = useCallback(() => {
    comparisonRequestId.current++
    setCompareIds([])
    setComparison(null)
    setComparisonStatus('idle')
    setComparisonError(null)
  }, [])

  const runCompare = useCallback(async () => {
    if (compareIds.length < 2) return

    const requestId = ++comparisonRequestId.current
    setComparisonStatus('loading')
    setComparisonError(null)

    try {
      const result = await compareSounds(compareIds)
      if (requestId !== comparisonRequestId.current) return
      setComparison(result)
      setComparisonStatus('success')
    } catch (error) {
      if (requestId !== comparisonRequestId.current) return
      setComparisonStatus('error')
      setComparisonError(errorMessage(error))
    }
  }, [compareIds])

  useEffect(() => {
    void loadInventory()
  }, [loadInventory])

  useEffect(() => {
    void loadFeatures()
  }, [loadFeatures])

  /* eslint-disable react-hooks/exhaustive-deps */
  useEffect(() => {
    return () => {
      inventoryRequestId.current++
      featureRequestId.current++
      detailRequestId.current++
      comparisonRequestId.current++
    }
  }, [])

  return {
    ...state,
    filters,
    updateFilters,
    resetFilters,
    selectSound,
    refreshInventory: loadInventory,
    refreshFeatures: loadFeatures,
    compareIds,
    comparison,
    comparisonStatus,
    comparisonError,
    toggleCompare,
    clearCompare,
    runCompare,
  }
}