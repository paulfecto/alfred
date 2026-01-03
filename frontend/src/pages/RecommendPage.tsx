/**
 * Recommend Page - Notion-style card recommendations
 */

import { Sparkles, RefreshCw } from "lucide-react"
import { useSpendingPattern, SPENDING_CATEGORIES } from "@/hooks/useSpendingPattern"
import { CATEGORY_LABELS } from "@/types/card"

export function RecommendPage() {
  const {
    patterns,
    recommendations,
    isLoading,
    totalMonthlySpending,
    updatePattern,
    removePattern,
    getRecommendations,
    resetPatterns,
  } = useSpendingPattern()

  return (
    <div className="w-full">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-xl font-medium mb-1">카드 추천</h1>
          <p className="text-sm text-muted-foreground">
            소비 패턴을 입력하면 맞춤 카드를 추천해드립니다
          </p>
        </div>
        {patterns.length > 0 && (
          <button
            onClick={resetPatterns}
            className="text-sm text-muted-foreground hover:text-foreground transition-colors"
          >
            초기화
          </button>
        )}
      </div>

      {/* Spending Input */}
      <div className="p-4 rounded-lg bg-card border border-border/50 mb-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-sm font-medium">월 지출 내역</h3>
          <span className="text-xs text-muted-foreground">
            총 {totalMonthlySpending.toLocaleString()}원/월
          </span>
        </div>

        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {SPENDING_CATEGORIES.slice(0, 9).map((item) => {
            const currentPattern = patterns.find((p) => p.category === item.category)
            const amount = currentPattern?.amount || 0

            return (
              <div key={item.category} className="flex items-center gap-2">
                <span className="text-xs text-muted-foreground w-14 shrink-0">
                  {item.label}
                </span>
                <input
                  type="number"
                  placeholder="0"
                  value={amount || ""}
                  onChange={(e) => {
                    const value = parseInt(e.target.value) || 0
                    if (value > 0) {
                      updatePattern(item.category, value, 1)
                    } else {
                      removePattern(item.category)
                    }
                  }}
                  className="flex-1 h-8 px-2 text-right rounded-md bg-secondary/50 border-0 text-sm focus:outline-none focus:ring-1 focus:ring-border"
                />
                <span className="text-xs text-muted-foreground">원</span>
              </div>
            )
          })}
        </div>

        {patterns.length > 0 && (
          <button
            onClick={() => getRecommendations()}
            disabled={isLoading}
            className="mt-4 inline-flex items-center gap-2 px-4 py-2 rounded-md bg-primary text-primary-foreground text-sm font-medium hover:opacity-90 transition-opacity disabled:opacity-50"
          >
            <Sparkles className="h-4 w-4" />
            {isLoading ? "분석 중..." : "추천 받기"}
          </button>
        )}
      </div>

      {/* Recommendations */}
      {recommendations.length > 0 && (
        <div>
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-medium">추천 카드</h3>
            <button
              onClick={() => getRecommendations()}
              disabled={isLoading}
              className="inline-flex items-center gap-1 text-xs text-muted-foreground hover:text-foreground transition-colors"
            >
              <RefreshCw className={`h-3 w-3 ${isLoading ? "animate-spin" : ""}`} />
              새로고침
            </button>
          </div>

          <div className="space-y-2">
            {recommendations.map((rec, index) => (
              <div
                key={rec.card.id}
                className="flex items-center gap-4 p-3 rounded-lg bg-card border border-border/50"
              >
                <div className="w-8 h-8 rounded-md bg-primary/10 flex items-center justify-center text-sm font-semibold text-primary">
                  {index + 1}
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium truncate">{rec.card.name}</p>
                  <p className="text-xs text-muted-foreground">
                    {rec.card.issuer} · 연회비 {rec.card.annual_fee.toLocaleString()}원
                  </p>
                </div>
                <div className="text-right">
                  <p className="text-sm font-medium text-primary">
                    월 {rec.estimated_monthly_benefit.toLocaleString()}원
                  </p>
                  <div className="flex gap-1 mt-1 justify-end">
                    {rec.matching_categories.slice(0, 3).map((cat) => (
                      <span
                        key={cat}
                        className="text-[10px] px-1.5 py-0.5 rounded bg-secondary text-muted-foreground"
                      >
                        {CATEGORY_LABELS[cat]}
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Empty State */}
      {patterns.length === 0 && recommendations.length === 0 && (
        <div className="text-center py-12">
          <Sparkles className="h-10 w-10 mx-auto mb-3 text-muted-foreground/50" />
          <p className="text-sm text-muted-foreground">월별 지출 금액을 입력하면</p>
          <p className="text-sm text-muted-foreground">맞춤 카드를 추천해드립니다</p>
        </div>
      )}
    </div>
  )
}

export default RecommendPage
