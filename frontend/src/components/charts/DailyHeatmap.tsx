/**
 * Daily Heatmap - Calendar-style heatmap showing daily spending intensity
 * Similar to GitHub contribution graph
 */

import { formatKRW, formatKRWShort } from "@/lib/chart-utils"
import type { HeatmapMonth } from "@/lib/chart-utils"

interface DailyHeatmapProps {
  data: HeatmapMonth[]
  title?: string
  showLegend?: boolean
  className?: string
}

// Heatmap colors - using violet to avoid confusion with business (blue) or personal (green)
const HEATMAP_COLORS = {
  0: "bg-secondary/30",
  1: "bg-violet-500/25",
  2: "bg-violet-500/45",
  3: "bg-violet-500/65",
  4: "bg-violet-500/85",
}

const DAY_LABELS = ["일", "월", "화", "수", "목", "금", "토"]

export function DailyHeatmap({
  data,
  title = "일별 지출 히트맵",
  showLegend = true,
  className = "",
}: DailyHeatmapProps) {
  if (data.length === 0) {
    return (
      <div className={`flex items-center justify-center h-64 ${className}`}>
        <p className="text-muted-foreground text-sm">데이터가 없습니다</p>
      </div>
    )
  }

  // Take last 3 months for display
  const recentMonths = data.slice(-3)

  // Calculate stats
  const allDays = recentMonths.flatMap((m) => m.days)
  const totalSpending = allDays.reduce((sum, d) => sum + d.amount, 0)
  const avgDaily = allDays.length > 0 ? totalSpending / allDays.length : 0
  const maxDay = allDays.reduce(
    (max, d) => (d.amount > max.amount ? d : max),
    allDays[0] || { amount: 0 }
  )
  const spendingDays = allDays.filter((d) => d.amount > 0).length

  return (
    <div className={`p-4 rounded-xl bg-card border border-border/50 ${className}`}>
      {title && (
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-sm font-medium text-muted-foreground">{title}</h3>
          <span className="text-xs text-muted-foreground">
            최근 {recentMonths.length}개월
          </span>
        </div>
      )}

      {/* Heatmap Grid */}
      <div className="space-y-4 overflow-x-auto">
        {recentMonths.map((month) => (
          <div key={month.month}>
            <p className="text-xs text-muted-foreground mb-2 font-medium" style={{ fontFamily: "'Pretendard', 'Apple SD Gothic Neo', -apple-system, sans-serif" }}>
              {month.monthLabel}
            </p>
            <div className="flex gap-1">
              {/* Day labels - fixed width to prevent overlap */}
              <div className="flex flex-col gap-1 mr-2 shrink-0" style={{ width: "18px" }}>
                {DAY_LABELS.map((day, idx) => (
                  <div
                    key={day}
                    className="h-4 flex items-center justify-end text-[9px] text-muted-foreground leading-none"
                    style={{ fontFamily: "'Pretendard', 'Apple SD Gothic Neo', -apple-system, sans-serif" }}
                  >
                    {idx % 2 === 0 ? day : ""}
                  </div>
                ))}
              </div>

              {/* Calendar grid */}
              <div className="flex gap-1">
                {/* Group days by week */}
                {Array.from({ length: 6 }).map((_, weekIdx) => {
                  const weekDays = month.days.filter(
                    (d) => d.weekOfMonth === weekIdx
                  )
                  if (weekDays.length === 0 && weekIdx > 0) return null

                  return (
                    <div key={weekIdx} className="flex flex-col gap-1">
                      {Array.from({ length: 7 }).map((_, dayIdx) => {
                        const day = weekDays.find((d) => d.dayOfWeek === dayIdx)
                        if (!day) {
                          return (
                            <div
                              key={dayIdx}
                              className="w-4 h-4 rounded-sm bg-transparent"
                            />
                          )
                        }

                        return (
                          <div
                            key={dayIdx}
                            className={`w-4 h-4 rounded-sm cursor-pointer transition-all hover:ring-1 hover:ring-primary/50 ${HEATMAP_COLORS[day.level]}`}
                            title={`${day.date}: ${formatKRW(day.amount)}`}
                          />
                        )
                      })}
                    </div>
                  )
                })}
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Legend */}
      {showLegend && (
        <div className="flex items-center justify-between mt-4 pt-4 border-t border-border/50">
          <div className="flex items-center gap-1 text-xs text-muted-foreground">
            <span>적음</span>
            {Object.entries(HEATMAP_COLORS).map(([level, color]) => (
              <div key={level} className={`w-3 h-3 rounded-sm ${color}`} />
            ))}
            <span>많음</span>
          </div>
          <div className="text-xs text-muted-foreground">
            {spendingDays}일 지출
          </div>
        </div>
      )}

      {/* Stats */}
      <div className="grid grid-cols-3 gap-2 sm:gap-4 mt-4">
        <div className="text-center p-2 rounded-lg bg-secondary/20">
          <p className="text-[10px] sm:text-xs text-muted-foreground whitespace-nowrap" style={{ fontFamily: "'Pretendard', 'Apple SD Gothic Neo', -apple-system, sans-serif" }}>
            일 평균
          </p>
          <p className="text-xs sm:text-sm font-semibold truncate" style={{ fontFamily: "'Pretendard', 'Apple SD Gothic Neo', -apple-system, sans-serif" }}>
            {formatKRWShort(avgDaily)}
          </p>
        </div>
        <div className="text-center p-2 rounded-lg bg-secondary/20">
          <p className="text-[10px] sm:text-xs text-muted-foreground whitespace-nowrap" style={{ fontFamily: "'Pretendard', 'Apple SD Gothic Neo', -apple-system, sans-serif" }}>
            최대 지출
          </p>
          <p className="text-xs sm:text-sm font-semibold text-rose-500 truncate" style={{ fontFamily: "'Pretendard', 'Apple SD Gothic Neo', -apple-system, sans-serif" }}>
            {formatKRWShort(maxDay?.amount || 0)}
          </p>
        </div>
        <div className="text-center p-2 rounded-lg bg-secondary/20">
          <p className="text-[10px] sm:text-xs text-muted-foreground whitespace-nowrap" style={{ fontFamily: "'Pretendard', 'Apple SD Gothic Neo', -apple-system, sans-serif" }}>
            총 지출
          </p>
          <p className="text-xs sm:text-sm font-semibold truncate" style={{ fontFamily: "'Pretendard', 'Apple SD Gothic Neo', -apple-system, sans-serif" }}>
            {formatKRWShort(totalSpending)}
          </p>
        </div>
      </div>
    </div>
  )
}

export default DailyHeatmap
