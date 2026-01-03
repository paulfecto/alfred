/**
 * Alfred - API Client
 * Handles all communication with the backend
 */

import type {
  Card,
  CardSummary,
  CardListRequest,
  CardComparison,
  CompareRequest,
  CardRecommendation,
  RecommendRequest,
  RankingData,
  CategoryRanking,
  BenefitCategory,
  CardType,
  PaginatedResponse,
} from "@/types/card"

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000"

class ApiError extends Error {
  status: number
  detail?: string

  constructor(status: number, detail?: string) {
    super(`API Error: ${status}`)
    this.name = "ApiError"
    this.status = status
    this.detail = detail
  }
}

async function apiRequest<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`

  const defaultHeaders: HeadersInit = {
    "Content-Type": "application/json",
  }

  const response = await fetch(url, {
    ...options,
    headers: {
      ...defaultHeaders,
      ...options.headers,
    },
  })

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}))
    throw new ApiError(response.status, errorData.detail || response.statusText)
  }

  return response.json()
}

// Card API
export const cardApi = {
  /**
   * Get paginated list of cards with filters
   */
  getCards: async (
    params: CardListRequest = {}
  ): Promise<PaginatedResponse<CardSummary>> => {
    const searchParams = new URLSearchParams()

    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== null) {
        searchParams.append(key, String(value))
      }
    })

    const query = searchParams.toString()
    const response = await apiRequest<{ success: boolean; data: { cards: CardSummary[]; total: number; limit: number; offset: number } }>(
      `/api/cards${query ? `?${query}` : ""}`
    )

    // Transform to expected format
    const { cards, total, limit, offset } = response.data
    return {
      items: cards || [],
      total: total || 0,
      limit: limit || 20,
      offset: offset || 0,
      has_more: (offset || 0) + (cards?.length || 0) < (total || 0),
    }
  },

  /**
   * Get single card by ID
   */
  getCard: async (id: string): Promise<Card> => {
    const response = await apiRequest<{ success: boolean; data: { card: Card } }>(
      `/api/cards/${id}`
    )
    return response.data.card
  },

  /**
   * Compare multiple cards
   */
  compare: async (cardIds: string[]): Promise<CardComparison> => {
    const body: CompareRequest = { card_ids: cardIds }
    const response = await apiRequest<{ success: boolean; data: CardComparison }>(
      "/api/cards/compare",
      {
        method: "POST",
        body: JSON.stringify(body),
      }
    )
    return response.data
  },

  /**
   * Get card recommendations based on user profile
   */
  getRecommendations: async (
    requestData: RecommendRequest
  ): Promise<CardRecommendation[]> => {
    const response = await apiRequest<{ success: boolean; data: { recommendations: CardRecommendation[] } }>(
      "/api/cards/recommend",
      {
        method: "POST",
        body: JSON.stringify(requestData),
      }
    )
    return response.data.recommendations || []
  },

  /**
   * Search cards by name or issuer
   */
  search: async (query: string): Promise<CardSummary[]> => {
    const response = await apiRequest<{ success: boolean; data: { cards: CardSummary[] } }>(
      `/api/cards/search?q=${encodeURIComponent(query)}`
    )
    return response.data.cards || []
  },
}

// Ranking API
export const rankingApi = {
  /**
   * Get current rankings by card type
   */
  getRankings: async (cardType: CardType = "credit"): Promise<RankingData> => {
    const response = await apiRequest<{ success: boolean; data: RankingData }>(
      `/api/rankings/${cardType}`
    )
    return response.data
  },

  /**
   * Get rankings by benefit category
   */
  getCategoryRankings: async (
    category: BenefitCategory
  ): Promise<CategoryRanking> => {
    const response = await apiRequest<{ success: boolean; data: CategoryRanking }>(
      `/api/rankings/category/${category}`
    )
    return response.data
  },

  /**
   * Get trending cards (biggest ranking changes)
   */
  getTrending: async (limit: number = 10): Promise<CardSummary[]> => {
    const response = await apiRequest<{ success: boolean; data: { cards: CardSummary[] } }>(
      `/api/rankings/trending?limit=${limit}`
    )
    return response.data.cards || []
  },
}

// Statistics API
export const statsApi = {
  /**
   * Get dashboard statistics
   */
  getDashboardStats: async (): Promise<{
    total_cards: number
    credit_cards: number
    debit_cards: number
    issuers: number
    last_updated: string
  }> => {
    const response = await apiRequest<{ success: boolean; data: {
      total_cards: number
      credit_cards: number
      debit_cards: number
      issuers: number
      last_updated: string
    } }>("/api/stats/dashboard")
    return response.data
  },

  /**
   * Get category distribution
   */
  getCategoryDistribution: async (): Promise<
    { category: string; count: number }[]
  > => {
    const response = await apiRequest<{ success: boolean; data: { category: string; count: number }[] }>(
      "/api/stats/categories"
    )
    return response.data || []
  },

  /**
   * Get issuer distribution
   */
  getIssuerDistribution: async (): Promise<
    { issuer: string; count: number }[]
  > => {
    const response = await apiRequest<{ success: boolean; data: { issuer: string; count: number }[] }>(
      "/api/stats/issuers"
    )
    return response.data || []
  },
}

// Health check
export const healthApi = {
  check: async (): Promise<{ status: string }> => {
    // Health endpoint returns {status, timestamp, stats} directly (not wrapped)
    return apiRequest<{ status: string }>("/health")
  },
}

// WebSocket connection for real-time updates
export function createWebSocketConnection(
  onMessage: (data: unknown) => void,
  onError?: (error: Event) => void
): WebSocket {
  const wsUrl = API_BASE_URL.replace(/^http/, "ws")
  const ws = new WebSocket(`${wsUrl}/ws`)

  ws.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data)
      onMessage(data)
    } catch (error) {
      console.error("WebSocket message parse error:", error)
    }
  }

  ws.onerror = (error) => {
    console.error("WebSocket error:", error)
    onError?.(error)
  }

  return ws
}

export { ApiError }
