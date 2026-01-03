/**
 * Alfred - useComparison Hook
 * Manages card comparison state with sessionStorage persistence
 */

import { useState, useEffect, useCallback, useMemo } from "react"
import { cardApi } from "@/services/api"
import type { CardSummary, CardComparison } from "@/types/card"

const STORAGE_KEY = "alfred-comparison"
const MAX_COMPARISON_CARDS = 4

interface ComparisonState {
  selectedIds: string[]
  selectedCards: CardSummary[]
}

interface UseComparisonReturn {
  selectedCards: CardSummary[]
  selectedIds: string[]
  comparisonResult: CardComparison | null
  isLoading: boolean
  error: Error | null
  canAddMore: boolean
  isSelected: (cardId: string) => boolean
  addCard: (card: CardSummary) => void
  removeCard: (cardId: string) => void
  toggleCard: (card: CardSummary) => void
  clearAll: () => void
  compare: () => Promise<void>
}

function loadFromStorage(): ComparisonState {
  try {
    const stored = sessionStorage.getItem(STORAGE_KEY)
    if (stored) {
      const parsed = JSON.parse(stored)
      return {
        selectedIds: parsed.selectedIds || [],
        selectedCards: parsed.selectedCards || [],
      }
    }
  } catch (err) {
    console.error("Failed to load comparison from storage:", err)
  }
  return { selectedIds: [], selectedCards: [] }
}

function saveToStorage(state: ComparisonState) {
  try {
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(state))
  } catch (err) {
    console.error("Failed to save comparison to storage:", err)
  }
}

export function useComparison(): UseComparisonReturn {
  const [selectedCards, setSelectedCards] = useState<CardSummary[]>([])
  const [selectedIds, setSelectedIds] = useState<string[]>([])
  const [comparisonResult, setComparisonResult] = useState<CardComparison | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<Error | null>(null)

  // Load from storage on mount
  useEffect(() => {
    const stored = loadFromStorage()
    setSelectedIds(stored.selectedIds)
    setSelectedCards(stored.selectedCards)
  }, [])

  // Save to storage when selection changes
  useEffect(() => {
    saveToStorage({ selectedIds, selectedCards })
  }, [selectedIds, selectedCards])

  const canAddMore = useMemo(
    () => selectedCards.length < MAX_COMPARISON_CARDS,
    [selectedCards.length]
  )

  const isSelected = useCallback(
    (cardId: string) => selectedIds.includes(cardId),
    [selectedIds]
  )

  const addCard = useCallback(
    (card: CardSummary) => {
      if (selectedCards.length >= MAX_COMPARISON_CARDS) {
        return
      }

      if (selectedIds.includes(card.id)) {
        return
      }

      setSelectedCards((prev) => [...prev, card])
      setSelectedIds((prev) => [...prev, card.id])
      setComparisonResult(null) // Clear previous comparison
    },
    [selectedCards.length, selectedIds]
  )

  const removeCard = useCallback((cardId: string) => {
    setSelectedCards((prev) => prev.filter((card) => card.id !== cardId))
    setSelectedIds((prev) => prev.filter((id) => id !== cardId))
    setComparisonResult(null) // Clear previous comparison
  }, [])

  const toggleCard = useCallback(
    (card: CardSummary) => {
      if (isSelected(card.id)) {
        removeCard(card.id)
      } else {
        addCard(card)
      }
    },
    [isSelected, removeCard, addCard]
  )

  const clearAll = useCallback(() => {
    setSelectedCards([])
    setSelectedIds([])
    setComparisonResult(null)
    sessionStorage.removeItem(STORAGE_KEY)
  }, [])

  const compare = useCallback(async () => {
    if (selectedIds.length < 2) {
      setError(new Error("비교하려면 최소 2개의 카드를 선택하세요."))
      return
    }

    setIsLoading(true)
    setError(null)

    try {
      const result = await cardApi.compare(selectedIds)
      setComparisonResult(result)
    } catch (err) {
      setError(err instanceof Error ? err : new Error("비교에 실패했습니다."))
    } finally {
      setIsLoading(false)
    }
  }, [selectedIds])

  return {
    selectedCards,
    selectedIds,
    comparisonResult,
    isLoading,
    error,
    canAddMore,
    isSelected,
    addCard,
    removeCard,
    toggleCard,
    clearAll,
    compare,
  }
}

// Export max cards constant for UI
export const MAX_CARDS_TO_COMPARE = MAX_COMPARISON_CARDS
