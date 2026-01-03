/**
 * Cards Page - Notion-style card listing
 */

import { useState, useMemo } from "react"
import { TrendingUp, TrendingDown, Minus, Search } from "lucide-react"
import { useCards, useFilterOptions } from "@/hooks/useCards"
import type { CardType } from "@/types/card"

export function CardsPage() {
  const [searchQuery, setSearchQuery] = useState("")
  const { cards, isLoading, filters, setFilters } = useCards()
  const { cardTypes } = useFilterOptions()

  const displayCards = useMemo(() => {
    if (!searchQuery.trim()) {
      return cards
    }
    return cards.filter(
      (card) =>
        card.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        card.issuer.toLowerCase().includes(searchQuery.toLowerCase())
    )
  }, [cards, searchQuery])

  return (
    <div className="w-full">
      {/* Header */}
      <div className="mb-6">
        <h1 className="text-xl font-medium mb-1">카드 목록</h1>
        <p className="text-sm text-muted-foreground">{cards.length}개의 카드</p>
      </div>

      {/* Search & Filter */}
      <div className="flex gap-3 mb-6">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <input
            type="text"
            placeholder="카드명 또는 발급사 검색..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full h-9 pl-9 pr-3 rounded-md bg-secondary/50 border-0 text-sm placeholder:text-muted-foreground focus:outline-none focus:ring-1 focus:ring-border"
          />
        </div>
        <select
          value={filters.card_type || "all"}
          onChange={(e) =>
            setFilters({ card_type: e.target.value === "all" ? undefined : (e.target.value as CardType) })
          }
          className="h-9 px-3 rounded-md bg-secondary/50 border-0 text-sm focus:outline-none focus:ring-1 focus:ring-border"
        >
          <option value="all">전체</option>
          {cardTypes.map((t) => (
            <option key={t.value} value={t.value}>
              {t.label}
            </option>
          ))}
        </select>
      </div>

      {/* Card List */}
      <div className="space-y-1">
        {isLoading ? (
          <div className="py-12 text-center text-sm text-muted-foreground">
            로딩 중...
          </div>
        ) : displayCards.length === 0 ? (
          <div className="py-12 text-center text-sm text-muted-foreground">
            검색 결과가 없습니다
          </div>
        ) : (
          displayCards.map((card) => (
            <div
              key={card.id}
              className="flex items-center gap-4 px-3 py-2.5 rounded-md hover:bg-secondary/50 transition-colors cursor-pointer"
            >
              {/* Rank */}
              <div className="w-8 text-center text-sm text-muted-foreground font-medium">
                {card.ranking || "-"}
              </div>

              {/* Info */}
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium truncate">{card.name}</p>
                <p className="text-xs text-muted-foreground">
                  {card.issuer} · {card.annual_fee.toLocaleString()}원
                </p>
              </div>

              {/* Type */}
              <span className="text-xs px-2 py-0.5 rounded bg-secondary text-muted-foreground">
                {card.card_type === "credit" ? "신용" : "체크"}
              </span>

              {/* Change */}
              <div className="flex items-center gap-1 w-12 justify-end">
                {card.ranking_change > 0 && (
                  <TrendingUp className="h-3.5 w-3.5 text-green-500" />
                )}
                {card.ranking_change < 0 && (
                  <TrendingDown className="h-3.5 w-3.5 text-red-500" />
                )}
                {card.ranking_change === 0 && (
                  <Minus className="h-3.5 w-3.5 text-muted-foreground" />
                )}
                <span className={`text-xs ${
                  card.ranking_change > 0 ? "text-green-500" :
                  card.ranking_change < 0 ? "text-red-500" : "text-muted-foreground"
                }`}>
                  {card.ranking_change > 0 ? "+" : ""}{card.ranking_change}
                </span>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  )
}

export default CardsPage
