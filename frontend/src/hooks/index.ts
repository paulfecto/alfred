/**
 * Alfred - Hooks Index
 */

export {
  useCards,
  useRankings,
  useDashboardStats,
  useTrendingCards,
  useFilterOptions,
} from "./useCards"

export { useComparison, MAX_CARDS_TO_COMPARE } from "./useComparison"

export {
  useSpendingPattern,
  SPENDING_CATEGORIES,
} from "./useSpendingPattern"

export { useWebSocket, formatRelativeTime } from "./useWebSocket"

export {
  useExpenseAnalysis,
  parseCSV,
  analyzeExpenses,
  toSpendingPatterns,
  getExclusionStats,
  shouldExcludeTransaction,
  MERCHANT_CATEGORY_MAP,
} from "./useExpenseAnalysis"
