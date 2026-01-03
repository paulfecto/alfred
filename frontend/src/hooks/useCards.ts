/**
 * Alfred - useCards Hook
 * Custom hook for fetching and managing card data
 */

import { useState, useEffect, useCallback } from "react"
import { cardApi, rankingApi, statsApi } from "@/services/api"
import type {
  CardSummary,
  CardListRequest,
  CardType,
  RewardType,
  BenefitCategory,
  RankingData,
} from "@/types/card"

interface UseCardsOptions {
  autoFetch?: boolean
  initialFilters?: CardListRequest
}

interface UseCardsReturn {
  cards: CardSummary[]
  isLoading: boolean
  error: Error | null
  totalCards: number
  hasMore: boolean
  filters: CardListRequest
  setFilters: (filters: CardListRequest) => void
  refresh: () => Promise<void>
  loadMore: () => Promise<void>
  searchCards: (query: string) => Promise<CardSummary[]>
}

export function useCards(options: UseCardsOptions = {}): UseCardsReturn {
  const { autoFetch = true, initialFilters = {} } = options

  const [cards, setCards] = useState<CardSummary[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<Error | null>(null)
  const [totalCards, setTotalCards] = useState(0)
  const [hasMore, setHasMore] = useState(false)
  const [filters, setFilters] = useState<CardListRequest>({
    limit: 100,
    offset: 0,
    sort_by: "ranking",
    sort_order: "asc",
    ...initialFilters,
  })

  const fetchCards = useCallback(async (request: CardListRequest, append = false) => {
    setIsLoading(true)
    setError(null)

    try {
      const response = await cardApi.getCards(request)

      if (append) {
        setCards((prev) => [...prev, ...response.items])
      } else {
        setCards(response.items)
      }

      setTotalCards(response.total)
      setHasMore(response.has_more)
    } catch (err) {
      setError(err instanceof Error ? err : new Error("Failed to fetch cards"))
    } finally {
      setIsLoading(false)
    }
  }, [])

  const refresh = useCallback(async () => {
    const resetFilters = { ...filters, offset: 0 }
    setFilters(resetFilters)
    await fetchCards(resetFilters)
  }, [filters, fetchCards])

  const loadMore = useCallback(async () => {
    if (isLoading || !hasMore) return

    const nextFilters = {
      ...filters,
      offset: (filters.offset || 0) + (filters.limit || 20),
    }
    setFilters(nextFilters)
    await fetchCards(nextFilters, true)
  }, [filters, isLoading, hasMore, fetchCards])

  const searchCards = useCallback(async (query: string): Promise<CardSummary[]> => {
    if (!query.trim()) return []

    try {
      return await cardApi.search(query)
    } catch (err) {
      console.error("Search failed:", err)
      return []
    }
  }, [])

  const updateFilters = useCallback((newFilters: CardListRequest) => {
    setFilters((prev) => ({
      ...prev,
      ...newFilters,
      offset: 0, // Reset offset when filters change
    }))
  }, [])

  useEffect(() => {
    if (autoFetch) {
      fetchCards(filters)
    }
  }, [autoFetch, filters, fetchCards])

  return {
    cards,
    isLoading,
    error,
    totalCards,
    hasMore,
    filters,
    setFilters: updateFilters,
    refresh,
    loadMore,
    searchCards,
  }
}

// Hook for rankings data
interface UseRankingsOptions {
  cardType?: CardType
  autoFetch?: boolean
}

interface UseRankingsReturn {
  rankings: RankingData | null
  isLoading: boolean
  error: Error | null
  refresh: () => Promise<void>
  setCardType: (type: CardType) => void
}

export function useRankings(options: UseRankingsOptions = {}): UseRankingsReturn {
  const { cardType: initialCardType = "credit", autoFetch = true } = options

  const [cardType, setCardType] = useState<CardType>(initialCardType)
  const [rankings, setRankings] = useState<RankingData | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<Error | null>(null)

  const fetchRankings = useCallback(async (type: CardType) => {
    setIsLoading(true)
    setError(null)

    try {
      const data = await rankingApi.getRankings(type)
      setRankings(data)
    } catch (err) {
      setError(err instanceof Error ? err : new Error("Failed to fetch rankings"))
    } finally {
      setIsLoading(false)
    }
  }, [])

  const refresh = useCallback(async () => {
    await fetchRankings(cardType)
  }, [cardType, fetchRankings])

  useEffect(() => {
    if (autoFetch) {
      fetchRankings(cardType)
    }
  }, [cardType, autoFetch, fetchRankings])

  return {
    rankings,
    isLoading,
    error,
    refresh,
    setCardType,
  }
}

// Hook for dashboard statistics
interface DashboardStats {
  total_cards: number
  credit_cards: number
  debit_cards: number
  issuers: number
  last_updated: string
}

interface UseDashboardStatsReturn {
  stats: DashboardStats | null
  isLoading: boolean
  error: Error | null
  refresh: () => Promise<void>
}

export function useDashboardStats(): UseDashboardStatsReturn {
  const [stats, setStats] = useState<DashboardStats | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<Error | null>(null)

  const fetchStats = useCallback(async () => {
    setIsLoading(true)
    setError(null)

    try {
      const data = await statsApi.getDashboardStats()
      setStats(data)
    } catch (err) {
      setError(err instanceof Error ? err : new Error("Failed to fetch stats"))
    } finally {
      setIsLoading(false)
    }
  }, [])

  useEffect(() => {
    fetchStats()
  }, [fetchStats])

  return {
    stats,
    isLoading,
    error,
    refresh: fetchStats,
  }
}

// Hook for trending cards
interface UseTrendingCardsReturn {
  trendingCards: CardSummary[]
  isLoading: boolean
  error: Error | null
  refresh: () => Promise<void>
}

export function useTrendingCards(limit: number = 10): UseTrendingCardsReturn {
  const [trendingCards, setTrendingCards] = useState<CardSummary[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<Error | null>(null)

  const fetchTrending = useCallback(async () => {
    setIsLoading(true)
    setError(null)

    try {
      const data = await rankingApi.getTrending(limit)
      setTrendingCards(data)
    } catch (err) {
      setError(err instanceof Error ? err : new Error("Failed to fetch trending"))
    } finally {
      setIsLoading(false)
    }
  }, [limit])

  useEffect(() => {
    fetchTrending()
  }, [fetchTrending])

  return {
    trendingCards,
    isLoading,
    error,
    refresh: fetchTrending,
  }
}

// Static filter options - defined outside hook to avoid recreation on each render
const CARD_TYPES: { value: CardType; label: string }[] = [
  { value: "credit", label: "신용카드" },
  { value: "debit", label: "체크카드" },
]

const REWARD_TYPES: { value: RewardType; label: string }[] = [
  { value: "discount", label: "할인" },
  { value: "points", label: "포인트" },
  { value: "mileage", label: "마일리지" },
  { value: "cashback", label: "캐시백" },
  { value: "mixed", label: "복합" },
]

const CATEGORIES: { value: BenefitCategory; label: string }[] = [
  { value: "all", label: "전체" },
  { value: "shopping", label: "쇼핑" },
  { value: "mart", label: "마트/편의점" },
  { value: "cafe", label: "카페/베이커리" },
  { value: "restaurant", label: "외식" },
  { value: "delivery", label: "배달앱" },
  { value: "ott", label: "OTT/스트리밍" },
  { value: "telecom", label: "통신" },
  { value: "transport", label: "대중교통" },
  { value: "gas", label: "주유" },
  { value: "travel", label: "여행" },
  { value: "medical", label: "의료" },
  { value: "education", label: "교육" },
  { value: "utility", label: "공과금" },
]

const SORT_OPTIONS: { value: string; label: string }[] = [
  { value: "ranking", label: "랭킹순" },
  { value: "annual_fee", label: "연회비순" },
  { value: "name", label: "이름순" },
]

// Filter options hook - returns stable references to static arrays
export function useFilterOptions() {
  return {
    cardTypes: CARD_TYPES,
    rewardTypes: REWARD_TYPES,
    categories: CATEGORIES,
    sortOptions: SORT_OPTIONS,
  }
}
