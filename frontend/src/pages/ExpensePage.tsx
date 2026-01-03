/**
 * Expense Analysis Page - CSV import and spending dashboard
 */

import { useRef, useMemo, useState, useCallback, useEffect } from "react"
import { Upload, FileText, Trash2, TrendingDown, TrendingUp, CreditCard, Sparkles, Wallet } from "lucide-react"
import { useExpenseAnalysis } from "@/hooks/useExpenseAnalysis"
import { useSpendingPattern } from "@/hooks/useSpendingPattern"
import { CATEGORY_LABELS, type BenefitCategory } from "@/types/card"

// Format currency
const formatKRW = (amount: number) => {
  return new Intl.NumberFormat("ko-KR").format(Math.round(amount)) + "원"
}

// Category colors for chart - consistent with chart-utils.ts
// Avoids blue (business) and pure green (personal) for account type distinction
const CATEGORY_COLORS: Record<BenefitCategory, string> = {
  all: "bg-gray-500",
  shopping: "bg-amber-500",
  mart: "bg-teal-500",
  cafe: "bg-purple-500",
  restaurant: "bg-red-500",
  delivery: "bg-orange-500",
  ott: "bg-pink-500",
  saas: "bg-indigo-500",
  telecom: "bg-cyan-600",
  transport: "bg-violet-500",
  gas: "bg-lime-500",
  travel: "bg-cyan-500",
  medical: "bg-rose-500",
  education: "bg-violet-600",
  utility: "bg-slate-500",
  insurance: "bg-sky-500",
  fitness: "bg-orange-400",
  government: "bg-slate-600",
}

export function ExpensePage() {
  const fileInputRef = useRef<HTMLInputElement>(null)
  const [isDragging, setIsDragging] = useState(false)
  // Track if we should auto-fetch recommendations (after CSV import) - use ref to avoid effect setState lint warning
  const shouldAutoRecommendRef = useRef(false)
  // Force re-render trigger for ref-based auto-recommend
  const [, forceUpdate] = useState({})

  const {
    expenses,
    analysis,
    spendingPatterns,
    exclusionStats,
    isLoading,
    error,
    importCSV,
    clearExpenses,
  } = useExpenseAnalysis()

  const {
    recommendations,
    isLoading: isRecommending,
    error: recommendError,
    getRecommendations,
    setPatterns,
  } = useSpendingPattern()

  // Apply patterns to recommendation - pass patterns directly to avoid race condition
  const handleGetRecommendations = useCallback(() => {
    if (spendingPatterns.length > 0) {
      setPatterns(spendingPatterns) // Save to localStorage for future
      getRecommendations(5, spendingPatterns) // Pass patterns directly
    }
  }, [spendingPatterns, setPatterns, getRecommendations])

  // Auto-fetch recommendations when CSV is imported and patterns are ready
  useEffect(() => {
    if (shouldAutoRecommendRef.current && spendingPatterns.length > 0 && !isLoading && !isRecommending) {
      shouldAutoRecommendRef.current = false // Reset flag (no setState needed)
      handleGetRecommendations()
    }
  }, [spendingPatterns, isLoading, isRecommending, handleGetRecommendations])

  // Handle file selection
  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      shouldAutoRecommendRef.current = true // Mark for auto-recommendation
      importCSV(file)
      forceUpdate({}) // Trigger re-render to check effect
    }
  }

  // Handle file from drop or input
  const handleFile = useCallback((file: File) => {
    if (file.name.endsWith('.csv') || file.type === 'text/csv') {
      shouldAutoRecommendRef.current = true // Mark for auto-recommendation
      importCSV(file)
      forceUpdate({}) // Trigger re-render to check effect
    }
  }, [importCSV])

  // Drag and drop handlers
  const handleDragEnter = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragging(true)
  }, [])

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragging(false)
  }, [])

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
  }, [])

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragging(false)

    const files = e.dataTransfer.files
    if (files.length > 0) {
      handleFile(files[0])
    }
  }, [handleFile])

  // Calculate number of months in the date range
  const monthsCount = useMemo(() => {
    if (!analysis) return 1
    const start = analysis.date_range.start
    const end = analysis.date_range.end
    return Math.max(
      1,
      (end.getFullYear() - start.getFullYear()) * 12 +
        (end.getMonth() - start.getMonth()) +
        1
    )
  }, [analysis])

  // Category breakdown sorted by amount
  // Uses card_spending_total for percentages since categories are from card transactions
  const categoryBreakdown = useMemo(() => {
    if (!analysis) return []
    const categoryTotal = analysis.card_spending_total
    if (categoryTotal === 0) return []

    return Object.entries(analysis.by_category)
      .filter(([, amount]) => amount > 0)
      .sort((a, b) => b[1] - a[1])
      .map(([cat, amount]) => ({
        category: cat as BenefitCategory,
        amount,
        // Calculate percentage of card spending total (should sum to ~100%)
        percent: Math.round((amount / categoryTotal) * 100),
      }))
  }, [analysis])

  // Source breakdown
  const sourceBreakdown = useMemo(() => {
    if (!analysis) return []
    return Object.entries(analysis.by_source)
      .sort((a, b) => b[1] - a[1])
  }, [analysis])

  return (
    <div className="w-full">
      {/* Header */}
      <div className="mb-4 sm:mb-6">
        <h1 className="text-lg sm:text-xl font-medium mb-1">소비 분석</h1>
        <p className="text-xs sm:text-sm text-muted-foreground">
          CSV 파일을 업로드하여 소비 패턴을 분석하고 맞춤 카드를 추천받으세요
        </p>
      </div>

      {/* Upload Section */}
      <div className="p-3 sm:p-4 rounded-lg bg-card border border-border/50 mb-4 sm:mb-6">
        <input
          ref={fileInputRef}
          type="file"
          accept=".csv"
          onChange={handleFileSelect}
          className="hidden"
        />

        {expenses.length === 0 ? (
          <div
            onClick={() => fileInputRef.current?.click()}
            onDragEnter={handleDragEnter}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            className={`flex flex-col items-center justify-center py-12 cursor-pointer rounded-lg transition-all border-2 border-dashed ${
              isDragging
                ? "border-primary bg-primary/10"
                : "border-transparent hover:bg-secondary/30"
            }`}
          >
            <Upload className={`h-10 w-10 mb-3 transition-colors ${isDragging ? "text-primary" : "text-muted-foreground"}`} />
            <p className="text-sm font-medium mb-1">
              {isDragging ? "파일을 여기에 놓으세요" : "CSV 파일 업로드"}
            </p>
            <p className="text-xs text-muted-foreground">
              클릭하거나 파일을 드래그하세요
            </p>
          </div>
        ) : (
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <FileText className="h-5 w-5 text-muted-foreground" />
              <div>
                <p className="text-sm font-medium">{expenses.length}개 거래 내역</p>
                {analysis && (
                  <p className="text-xs text-muted-foreground">
                    {analysis.date_range.start.toLocaleDateString("ko-KR")} ~{" "}
                    {analysis.date_range.end.toLocaleDateString("ko-KR")}
                  </p>
                )}
              </div>
            </div>
            <div className="flex gap-2">
              <button
                onClick={() => fileInputRef.current?.click()}
                className="text-xs px-4 py-2.5 sm:px-3 sm:py-1.5 min-h-[44px] sm:min-h-0 rounded-md bg-secondary hover:bg-secondary/80 active:bg-secondary/70 transition-colors"
              >
                다른 파일
              </button>
              <button
                onClick={clearExpenses}
                className="flex items-center justify-center w-11 h-11 sm:w-auto sm:h-auto sm:px-3 sm:py-1.5 rounded-md text-red-500 hover:bg-red-500/10 active:bg-red-500/20 transition-colors"
              >
                <Trash2 className="h-4 w-4 sm:h-3.5 sm:w-3.5" />
              </button>
            </div>
          </div>
        )}

        {isLoading && (
          <p className="text-sm text-muted-foreground text-center py-4">분석 중...</p>
        )}
        {error && (
          <p className="text-sm text-red-500 text-center py-4">{error}</p>
        )}
      </div>

      {/* Analysis Dashboard */}
      {analysis && (
        <>
          {/* Summary Cards */}
          <div className="grid grid-cols-2 sm:grid-cols-2 md:grid-cols-4 gap-2 sm:gap-3 md:gap-4 mb-4 sm:mb-6">
            <div className="p-3 sm:p-4 rounded-lg bg-card border border-border/50">
              <div className="flex items-center gap-1.5 sm:gap-2 mb-1 sm:mb-2">
                <TrendingUp className="h-3.5 w-3.5 sm:h-4 sm:w-4 text-green-500" />
                <span className="text-[10px] sm:text-xs text-muted-foreground">총 수입</span>
              </div>
              <p className="text-base sm:text-xl font-semibold text-green-500">
                {formatKRW(analysis.total_income)}
              </p>
            </div>
            <div className="p-3 sm:p-4 rounded-lg bg-card border border-border/50">
              <div className="flex items-center gap-1.5 sm:gap-2 mb-1 sm:mb-2">
                <TrendingDown className="h-3.5 w-3.5 sm:h-4 sm:w-4 text-red-500" />
                <span className="text-[10px] sm:text-xs text-muted-foreground">총 지출</span>
              </div>
              <p className="text-base sm:text-xl font-semibold text-red-500">
                {formatKRW(analysis.total_spending)}
              </p>
            </div>
            <div className="p-3 sm:p-4 rounded-lg bg-card border border-border/50">
              <div className="flex items-center gap-1.5 sm:gap-2 mb-1 sm:mb-2">
                <Wallet className="h-3.5 w-3.5 sm:h-4 sm:w-4 text-blue-500" />
                <span className="text-[10px] sm:text-xs text-muted-foreground">현재 잔액</span>
              </div>
              <p className="text-base sm:text-xl font-semibold text-blue-500">
                {analysis.current_balance !== undefined
                  ? formatKRW(analysis.current_balance)
                  : "N/A"}
              </p>
            </div>
            <div className="p-3 sm:p-4 rounded-lg bg-card border border-border/50">
              <div className="flex items-center gap-1.5 sm:gap-2 mb-1 sm:mb-2">
                <CreditCard className="h-3.5 w-3.5 sm:h-4 sm:w-4 text-muted-foreground" />
                <span className="text-[10px] sm:text-xs text-muted-foreground">거래 건수</span>
              </div>
              <p className="text-base sm:text-xl font-semibold">{analysis.transaction_count}건</p>
            </div>
          </div>

          {/* Exclusion Stats */}
          {exclusionStats && exclusionStats.excluded > 0 && (
            <div className="p-2 sm:p-3 rounded-lg bg-muted/30 border border-border/30 mb-4 sm:mb-6">
              <p className="text-[10px] sm:text-xs text-muted-foreground">
                {exclusionStats.excluded}건 제외됨 (총 {exclusionStats.total}건 중):
                카드대금 결제, ATM 출금, 내부 이체 등 중복 거래 필터링
              </p>
            </div>
          )}

          {/* Category Breakdown */}
          <div className="p-3 sm:p-4 rounded-lg bg-card border border-border/50 mb-4 sm:mb-6">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1 sm:gap-0 mb-3 sm:mb-4">
              <h2 className="text-xs sm:text-sm font-medium">카테고리별 지출</h2>
              {analysis.card_spending_total > 0 && (
                <span className="text-[10px] sm:text-xs text-muted-foreground">
                  카드 거래 기준 | 총 {formatKRW(analysis.card_spending_total)}
                </span>
              )}
            </div>

            <div className="space-y-2 sm:space-y-3">
              {categoryBreakdown.slice(0, 10).map(({ category, amount, percent }) => (
                <div key={category} className="flex items-center gap-2 sm:gap-3">
                  <div className="w-16 sm:w-24 md:w-28 shrink-0 text-[10px] sm:text-xs text-muted-foreground truncate">
                    {CATEGORY_LABELS[category]}
                  </div>
                  <div className="flex-1 h-4 sm:h-6 bg-secondary rounded overflow-hidden min-w-0">
                    <div
                      className={`h-full ${CATEGORY_COLORS[category]} transition-all duration-500`}
                      style={{ width: `${percent}%` }}
                    />
                  </div>
                  <div className="shrink-0 text-right text-[10px] sm:text-xs whitespace-nowrap">
                    <span className="font-medium hidden sm:inline">{formatKRW(amount)}</span>
                    <span className="text-muted-foreground ml-0.5 sm:ml-1">({percent}%)</span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Payment Sources */}
          <div className="p-3 sm:p-4 rounded-lg bg-card border border-border/50 mb-4 sm:mb-6">
            <h2 className="text-xs sm:text-sm font-medium mb-3 sm:mb-4">결제수단별 사용액</h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 sm:gap-3">
              {sourceBreakdown.map(([source, amount]) => (
                <div key={source} className="flex items-center justify-between p-2 sm:p-3 rounded-lg bg-secondary/30">
                  <span className="text-xs sm:text-sm truncate">{source}</span>
                  <span className="text-xs sm:text-sm font-medium whitespace-nowrap ml-2">{formatKRW(amount)}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Top Merchants */}
          <div className="p-3 sm:p-4 rounded-lg bg-card border border-border/50 mb-4 sm:mb-6">
            <h2 className="text-xs sm:text-sm font-medium mb-3 sm:mb-4">자주 이용한 가맹점</h2>
            <div className="space-y-1.5 sm:space-y-2">
              {analysis.by_merchant.slice(0, 10).map((merchant, i) => (
                <div key={merchant.name} className="flex items-center gap-2 sm:gap-3 py-0.5 sm:py-1">
                  <span className="w-4 sm:w-6 text-center text-[10px] sm:text-xs text-muted-foreground">{i + 1}</span>
                  <span className="flex-1 text-xs sm:text-sm truncate min-w-0">{merchant.name}</span>
                  <span className="text-[10px] sm:text-xs text-muted-foreground whitespace-nowrap">{merchant.count}회</span>
                  <span className="text-xs sm:text-sm font-medium w-20 sm:w-28 text-right whitespace-nowrap">{formatKRW(merchant.amount)}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Card Recommendation Section */}
          <div className="p-3 sm:p-4 rounded-lg bg-card border border-border/50">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 sm:gap-0 mb-3 sm:mb-4">
              <h2 className="text-xs sm:text-sm font-medium">맞춤 카드 추천</h2>
              <button
                onClick={handleGetRecommendations}
                disabled={isRecommending || spendingPatterns.length === 0}
                className="inline-flex items-center justify-center gap-1.5 sm:gap-2 px-4 py-2.5 sm:px-3 sm:py-1.5 min-h-[44px] sm:min-h-0 rounded-md bg-primary text-primary-foreground text-xs sm:text-xs font-medium hover:opacity-90 active:opacity-80 transition-opacity disabled:opacity-50 w-full sm:w-auto"
              >
                <Sparkles className="h-4 w-4 sm:h-3.5 sm:w-3.5" />
                {isRecommending ? "분석 중..." : "카드 추천받기"}
              </button>
            </div>

            <div className="text-[10px] sm:text-xs text-muted-foreground mb-3 sm:mb-4 space-y-0.5 sm:space-y-1">
              <p>
                월평균 소비 기준 ({monthsCount}개월 평균) |{" "}
                상위 카테고리: {spendingPatterns.slice(0, 5).map(p => CATEGORY_LABELS[p.category]).join(", ")}
              </p>
              {spendingPatterns.length > 0 && (
                <p className="hidden sm:block">
                  {spendingPatterns.slice(0, 3).map(p =>
                    `${CATEGORY_LABELS[p.category]} ${formatKRW(p.amount)}/월`
                  ).join(" | ")}
                </p>
              )}
            </div>

            {recommendError && (
              <div className="p-2 sm:p-3 rounded-lg bg-red-500/10 border border-red-500/30 mb-3 sm:mb-4">
                <p className="text-[10px] sm:text-xs text-red-500">{recommendError.message}</p>
              </div>
            )}

            {recommendations.length > 0 ? (
              <div className="space-y-2 sm:space-y-3">
                {recommendations.slice(0, 5).map((rec, i) => (
                  <div key={rec.card.id} className="p-3 sm:p-4 rounded-lg bg-secondary/30 border border-border/30">
                    <div className="flex items-start gap-2 sm:gap-3">
                      <span className="w-5 h-5 sm:w-6 sm:h-6 rounded bg-primary/10 flex items-center justify-center text-[10px] sm:text-xs font-medium text-primary shrink-0 mt-0.5">
                        {i + 1}
                      </span>
                      <div className="flex-1 min-w-0">
                        <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-1 sm:gap-2">
                          <div className="min-w-0">
                            <p className="text-xs sm:text-sm font-medium truncate">{rec.card.name}</p>
                            <p className="text-[10px] sm:text-xs text-muted-foreground">{rec.card.issuer} | 연회비 {formatKRW(rec.card.annual_fee)}</p>
                          </div>
                          <div className="text-left sm:text-right shrink-0">
                            <p className="text-xs sm:text-sm font-semibold text-primary">
                              월 {formatKRW(rec.estimated_monthly_benefit)}
                            </p>
                            <p className="text-[10px] sm:text-xs text-muted-foreground">예상 혜택</p>
                          </div>
                        </div>

                        {/* Matching categories */}
                        {rec.matching_categories && rec.matching_categories.length > 0 && (
                          <div className="mt-1.5 sm:mt-2 flex flex-wrap gap-0.5 sm:gap-1">
                            {rec.matching_categories.slice(0, 5).map((cat) => (
                              <span
                                key={cat}
                                className={`text-[8px] sm:text-[10px] px-1 sm:px-1.5 py-0.5 rounded ${CATEGORY_COLORS[cat as BenefitCategory] || 'bg-gray-500'} text-white`}
                              >
                                {CATEGORY_LABELS[cat as BenefitCategory] || cat}
                              </span>
                            ))}
                          </div>
                        )}

                        {/* Recommendation reason */}
                        {rec.recommendation_reason && (
                          <p className="mt-1.5 sm:mt-2 text-[10px] sm:text-xs text-muted-foreground line-clamp-2">
                            {rec.recommendation_reason}
                          </p>
                        )}
                      </div>
                    </div>
                  </div>
                ))}

                {/* Total potential savings summary */}
                {recommendations.length > 0 && (
                  <div className="mt-3 sm:mt-4 p-2 sm:p-3 rounded-lg bg-primary/5 border border-primary/20">
                    <p className="text-xs sm:text-sm text-center">
                      <span className="text-muted-foreground">1위 카드 사용시 연간 예상 혜택: </span>
                      <span className="font-semibold text-primary">
                        {formatKRW(recommendations[0].estimated_monthly_benefit * 12)}
                      </span>
                    </p>
                  </div>
                )}
              </div>
            ) : !recommendError && (
              <p className="text-center py-6 sm:py-8 text-xs sm:text-sm text-muted-foreground">
                "카드 추천받기"를 클릭하면 소비 패턴에 맞는 카드를 추천해드립니다
              </p>
            )}
          </div>
        </>
      )}

      {/* Empty State */}
      {expenses.length === 0 && !isLoading && (
        <div className="text-center py-8 sm:py-12">
          <FileText className="h-10 w-10 sm:h-12 sm:w-12 mx-auto mb-3 sm:mb-4 text-muted-foreground/30" />
          <p className="text-xs sm:text-sm text-muted-foreground mb-1 sm:mb-2">
            소비 내역 CSV 파일을 업로드해주세요
          </p>
          <p className="text-[10px] sm:text-xs text-muted-foreground">
            카카오뱅크, 삼성카드, 현대카드 내역을 지원합니다
          </p>
        </div>
      )}
    </div>
  )
}

export default ExpensePage
