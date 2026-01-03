/**
 * Compare Page - Notion-style card comparison
 */

import { useState } from "react"
import { X, Plus, BarChart3, Search } from "lucide-react"
import { useCards } from "@/hooks/useCards"
import { useComparison, MAX_CARDS_TO_COMPARE } from "@/hooks/useComparison"

export function ComparePage() {
  const [searchQuery, setSearchQuery] = useState("")
  const { cards } = useCards()
  const {
    selectedCards,
    isSelected,
    toggleCard,
    removeCard,
    clearAll,
    comparisonResult,
    compare,
    isLoading,
    canAddMore,
  } = useComparison()

  return (
    <div className="w-full">
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-xl font-medium mb-1">카드 비교</h1>
            <p className="text-sm text-muted-foreground">
              최대 {MAX_CARDS_TO_COMPARE}개의 카드를 비교할 수 있습니다
            </p>
          </div>
          {selectedCards.length > 0 && (
            <button
              onClick={clearAll}
              className="text-sm text-muted-foreground hover:text-foreground transition-colors"
            >
              초기화
            </button>
          )}
        </div>
      </div>

      {/* Selected Cards */}
      {selectedCards.length > 0 && (
        <div className="p-4 rounded-lg bg-card border border-border/50 mb-6">
          <p className="text-xs text-muted-foreground mb-3">
            선택됨 ({selectedCards.length}/{MAX_CARDS_TO_COMPARE})
          </p>
          <div className="flex flex-wrap gap-2">
            {selectedCards.map((card) => (
              <span
                key={card.id}
                className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-secondary text-sm"
              >
                {card.name}
                <button
                  onClick={() => removeCard(card.id)}
                  className="p-0.5 hover:bg-muted rounded transition-colors"
                >
                  <X className="h-3 w-3" />
                </button>
              </span>
            ))}
          </div>

          {selectedCards.length >= 2 && (
            <button
              onClick={compare}
              disabled={isLoading}
              className="mt-4 inline-flex items-center gap-2 px-4 py-2 rounded-md bg-primary text-primary-foreground text-sm font-medium hover:opacity-90 transition-opacity disabled:opacity-50"
            >
              <BarChart3 className="h-4 w-4" />
              {isLoading ? "분석 중..." : "비교 분석"}
            </button>
          )}
        </div>
      )}

      {/* Comparison Result */}
      {comparisonResult && (
        <div className="p-4 rounded-lg bg-card border border-border/50 mb-6">
          <h3 className="text-sm font-medium mb-2">비교 결과</h3>
          {comparisonResult.overall_recommendation && (
            <p className="text-sm text-muted-foreground">
              {comparisonResult.overall_recommendation}
            </p>
          )}
        </div>
      )}

      {/* Card Selection */}
      <div>
        <div className="flex items-center gap-3 mb-3">
          <h3 className="text-sm font-medium">카드 선택</h3>
          <div className="relative flex-1 max-w-xs">
            <Search className="absolute left-2.5 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-muted-foreground" />
            <input
              type="text"
              placeholder="카드 검색..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full h-8 pl-8 pr-3 rounded-md bg-secondary/50 border-0 text-sm placeholder:text-muted-foreground focus:outline-none focus:ring-1 focus:ring-border"
            />
          </div>
        </div>
        <div className="space-y-1 max-h-96 overflow-y-auto">
          {cards
            .filter((card) =>
              !searchQuery.trim() ||
              card.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
              card.issuer.toLowerCase().includes(searchQuery.toLowerCase())
            )
            .map((card) => (
            <div
              key={card.id}
              onClick={() => toggleCard(card)}
              className={`flex items-center gap-3 px-3 py-2.5 rounded-md cursor-pointer transition-colors ${
                isSelected(card.id)
                  ? "bg-secondary"
                  : "hover:bg-secondary/50"
              }`}
            >
              <div className="w-6 text-center text-xs text-muted-foreground">
                {card.ranking}
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium truncate">{card.name}</p>
                <p className="text-xs text-muted-foreground">{card.issuer}</p>
              </div>
              <div className="text-xs text-muted-foreground">
                {card.annual_fee.toLocaleString()}원
              </div>
              {isSelected(card.id) ? (
                <div className="w-5 h-5 rounded-full bg-primary flex items-center justify-center">
                  <span className="text-[10px] text-primary-foreground">✓</span>
                </div>
              ) : canAddMore ? (
                <Plus className="h-4 w-4 text-muted-foreground" />
              ) : null}
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default ComparePage
