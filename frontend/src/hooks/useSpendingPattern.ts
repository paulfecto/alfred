/**
 * Alfred - useSpendingPattern Hook
 * Manages user spending patterns with localStorage persistence
 */

import { useState, useEffect, useCallback, useMemo } from "react"
import { cardApi } from "@/services/api"
import type {
  SpendingPattern,
  UserProfile,
  CardRecommendation,
  CardType,
  BenefitCategory,
} from "@/types/card"

const STORAGE_KEY = "alfred-spending-pattern"
const STORAGE_VERSION = 2 // Increment to force reset of old data (v2: monthly averages fix)

interface SpendingPatternState {
  version?: number
  patterns: SpendingPattern[]
  monthlyIncome?: number
  preferredCardType?: CardType
  maxAnnualFee?: number
  preferredIssuers: string[]
}

interface UseSpendingPatternReturn {
  patterns: SpendingPattern[]
  monthlyIncome?: number
  preferredCardType?: CardType
  maxAnnualFee?: number
  preferredIssuers: string[]
  recommendations: CardRecommendation[]
  isLoading: boolean
  error: Error | null
  isDirty: boolean
  totalMonthlySpending: number
  updatePattern: (category: BenefitCategory, amount: number, frequency?: number) => void
  removePattern: (category: BenefitCategory) => void
  setPatterns: (patterns: SpendingPattern[]) => void
  setMonthlyIncome: (income: number) => void
  setPreferredCardType: (type: CardType | undefined) => void
  setMaxAnnualFee: (fee: number) => void
  setPreferredIssuers: (issuers: string[]) => void
  resetPatterns: () => void
  getRecommendations: (limit?: number, overridePatterns?: SpendingPattern[]) => Promise<void>
  saveToStorage: () => void
}

const DEFAULT_STATE: SpendingPatternState = {
  patterns: [],
  preferredIssuers: [],
}

function loadFromStorage(): SpendingPatternState {
  try {
    const stored = localStorage.getItem(STORAGE_KEY)
    if (stored) {
      const parsed = JSON.parse(stored)
      // Check version - if old version or missing, reset data to fix stale totals
      if (!parsed.version || parsed.version < STORAGE_VERSION) {
        console.info("Resetting spending pattern storage (version upgrade)")
        localStorage.removeItem(STORAGE_KEY)
        return DEFAULT_STATE
      }
      return { ...DEFAULT_STATE, ...parsed }
    }
  } catch (err) {
    console.error("Failed to load spending pattern from storage:", err)
  }
  return DEFAULT_STATE
}

function saveToLocalStorage(state: SpendingPatternState) {
  try {
    // Always include version when saving
    const stateWithVersion = { ...state, version: STORAGE_VERSION }
    localStorage.setItem(STORAGE_KEY, JSON.stringify(stateWithVersion))
  } catch (err) {
    console.error("Failed to save spending pattern to storage:", err)
  }
}

export function useSpendingPattern(): UseSpendingPatternReturn {
  const [patterns, setPatterns] = useState<SpendingPattern[]>([])
  const [monthlyIncome, setMonthlyIncomeState] = useState<number | undefined>()
  const [preferredCardType, setPreferredCardTypeState] = useState<CardType | undefined>()
  const [maxAnnualFee, setMaxAnnualFeeState] = useState<number | undefined>()
  const [preferredIssuers, setPreferredIssuersState] = useState<string[]>([])
  const [recommendations, setRecommendations] = useState<CardRecommendation[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<Error | null>(null)
  const [isDirty, setIsDirty] = useState(false)
  const [isInitialized, setIsInitialized] = useState(false)

  // Load from storage on mount
  useEffect(() => {
    const stored = loadFromStorage()
    setPatterns(stored.patterns)
    setMonthlyIncomeState(stored.monthlyIncome)
    setPreferredCardTypeState(stored.preferredCardType)
    setMaxAnnualFeeState(stored.maxAnnualFee)
    setPreferredIssuersState(stored.preferredIssuers)
    setIsInitialized(true)
  }, [])

  // Calculate total monthly spending
  const totalMonthlySpending = useMemo(
    () => patterns.reduce((sum, p) => sum + p.amount * p.frequency, 0),
    [patterns]
  )

  const updatePattern = useCallback(
    (category: BenefitCategory, amount: number, frequency: number = 1) => {
      setPatterns((prev) => {
        const existing = prev.find((p) => p.category === category)
        if (existing) {
          return prev.map((p) =>
            p.category === category ? { ...p, amount, frequency } : p
          )
        }
        return [...prev, { category, amount, frequency }]
      })
      setIsDirty(true)
    },
    []
  )

  const removePattern = useCallback((category: BenefitCategory) => {
    setPatterns((prev) => prev.filter((p) => p.category !== category))
    setIsDirty(true)
  }, [])

  const setBulkPatterns = useCallback((newPatterns: SpendingPattern[]) => {
    setPatterns(newPatterns)
    setIsDirty(true)
  }, [])

  const setMonthlyIncome = useCallback((income: number) => {
    setMonthlyIncomeState(income > 0 ? income : undefined)
    setIsDirty(true)
  }, [])

  const setPreferredCardType = useCallback((type: CardType | undefined) => {
    setPreferredCardTypeState(type)
    setIsDirty(true)
  }, [])

  const setMaxAnnualFee = useCallback((fee: number) => {
    setMaxAnnualFeeState(fee > 0 ? fee : undefined)
    setIsDirty(true)
  }, [])

  const setPreferredIssuers = useCallback((issuers: string[]) => {
    setPreferredIssuersState(issuers)
    setIsDirty(true)
  }, [])

  const resetPatterns = useCallback(() => {
    setPatterns([])
    setMonthlyIncomeState(undefined)
    setPreferredCardTypeState(undefined)
    setMaxAnnualFeeState(undefined)
    setPreferredIssuersState([])
    setRecommendations([])
    setIsDirty(true)
    localStorage.removeItem(STORAGE_KEY)
  }, [])

  const saveToStorage = useCallback(() => {
    const state: SpendingPatternState = {
      patterns,
      monthlyIncome,
      preferredCardType,
      maxAnnualFee,
      preferredIssuers,
    }
    saveToLocalStorage(state)
    setIsDirty(false)
  }, [patterns, monthlyIncome, preferredCardType, maxAnnualFee, preferredIssuers])

  // Auto-save when dirty and initialized
  useEffect(() => {
    if (!isDirty || !isInitialized) {
      return
    }

    const timeout = setTimeout(() => {
      saveToStorage()
    }, 1000) // Debounce auto-save

    return () => clearTimeout(timeout)
  }, [isDirty, isInitialized, saveToStorage])

  const getRecommendations = useCallback(
    async (limit: number = 5, overridePatterns?: SpendingPattern[]) => {
      // Use override patterns if provided (fixes race condition from ExpensePage)
      const patternsToUse = overridePatterns || patterns

      if (patternsToUse.length === 0) {
        setError(new Error("지출 패턴을 먼저 입력해주세요."))
        return
      }

      setIsLoading(true)
      setError(null)

      try {
        const userProfile: UserProfile = {
          spending_patterns: patternsToUse,
          monthly_income: monthlyIncome,
          preferred_card_type: preferredCardType,
          max_annual_fee: maxAnnualFee,
          preferred_issuers: preferredIssuers,
        }

        const result = await cardApi.getRecommendations({
          user_profile: userProfile,
          limit,
        })

        setRecommendations(result)
      } catch (err) {
        setError(err instanceof Error ? err : new Error("추천을 가져오는데 실패했습니다."))
      } finally {
        setIsLoading(false)
      }
    },
    [patterns, monthlyIncome, preferredCardType, maxAnnualFee, preferredIssuers]
  )

  return {
    patterns,
    monthlyIncome,
    preferredCardType,
    maxAnnualFee,
    preferredIssuers,
    recommendations,
    isLoading,
    error,
    isDirty,
    totalMonthlySpending,
    updatePattern,
    removePattern,
    setPatterns: setBulkPatterns,
    setMonthlyIncome,
    setPreferredCardType,
    setMaxAnnualFee,
    setPreferredIssuers,
    resetPatterns,
    getRecommendations,
    saveToStorage,
  }
}

// Default spending categories with icons
export const SPENDING_CATEGORIES: {
  category: BenefitCategory
  label: string
  icon: string
  description: string
}[] = [
  { category: "shopping", label: "쇼핑", icon: "ShoppingBag", description: "온라인 쇼핑몰" },
  { category: "mart", label: "마트/편의점", icon: "Store", description: "대형마트, 편의점" },
  { category: "cafe", label: "카페/베이커리", icon: "Coffee", description: "커피, 빵집" },
  { category: "restaurant", label: "외식", icon: "UtensilsCrossed", description: "레스토랑, 음식점" },
  { category: "delivery", label: "배달앱", icon: "Truck", description: "배달의민족, 쿠팡이츠" },
  { category: "ott", label: "OTT/스트리밍", icon: "Play", description: "넷플릭스, 유튜브" },
  { category: "telecom", label: "통신", icon: "Smartphone", description: "휴대폰, 인터넷" },
  { category: "transport", label: "대중교통", icon: "Train", description: "버스, 지하철" },
  { category: "gas", label: "주유", icon: "Fuel", description: "주유소" },
  { category: "travel", label: "여행", icon: "Plane", description: "항공, 호텔" },
  { category: "medical", label: "의료", icon: "Heart", description: "병원, 약국" },
  { category: "education", label: "교육", icon: "GraduationCap", description: "학원, 교재" },
  { category: "utility", label: "공과금", icon: "Zap", description: "전기, 수도, 가스" },
]
