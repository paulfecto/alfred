/**
 * Category Donut Chart - Expense breakdown by category
 * Using Recharts PieChart directly for full color control
 */

import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip } from "recharts"
import type { CategoryChartData } from "@/lib/chart-utils"
import { formatKRW, formatKRWShort } from "@/lib/chart-utils"

interface CategoryDonutChartProps {
  data: CategoryChartData[]
  title?: string
  showLegend?: boolean
  className?: string
}

// Custom tooltip component
const CustomTooltip = ({
  active,
  payload,
}: {
  active?: boolean
  payload?: { payload: { name: string; value: number; color: string } }[]
}) => {
  if (!active || !payload || payload.length === 0) return null

  const data = payload[0].payload
  return (
    <div className="bg-popover border border-border rounded-lg shadow-lg p-3 text-sm">
      <p className="font-medium mb-1">{data.name}</p>
      <p className="text-muted-foreground">{formatKRW(data.value)}</p>
    </div>
  )
}

export function CategoryDonutChart({
  data,
  title = "카테고리별 지출",
  showLegend = true,
  className = "",
}: CategoryDonutChartProps) {
  if (data.length === 0) {
    return (
      <div className={`flex items-center justify-center h-64 ${className}`}>
        <p className="text-muted-foreground text-sm">데이터가 없습니다</p>
      </div>
    )
  }

  // Prepare data for Recharts PieChart - use hex colors directly
  const chartData = data.slice(0, 8).map((item) => ({
    name: item.category,
    value: item.amount,
    color: item.color,
  }))

  const total = data.reduce((sum, item) => sum + item.amount, 0)

  return (
    <div className={`p-4 rounded-xl bg-card border border-border/50 ${className}`}>
      {title && (
        <h3 className="text-sm font-medium text-muted-foreground mb-4">
          {title}
        </h3>
      )}

      <div className="flex flex-col lg:flex-row items-center gap-6">
        {/* Donut Chart */}
        <div className="relative shrink-0 h-44 w-44">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie
                data={chartData}
                cx="50%"
                cy="50%"
                innerRadius={50}
                outerRadius={80}
                paddingAngle={2}
                dataKey="value"
                animationBegin={0}
                animationDuration={500}
              >
                {chartData.map((entry, index) => (
                  <Cell
                    key={`cell-${index}`}
                    fill={entry.color}
                    fillOpacity={0.85}
                    stroke={entry.color}
                    strokeOpacity={0.3}
                    strokeWidth={1}
                  />
                ))}
              </Pie>
              <Tooltip content={<CustomTooltip />} />
            </PieChart>
          </ResponsiveContainer>
          {/* Center label */}
          <div className="absolute inset-0 flex flex-col items-center justify-center pointer-events-none">
            <span
              className="text-[10px] sm:text-xs text-muted-foreground"
              style={{ fontFamily: "'Pretendard', 'Apple SD Gothic Neo', -apple-system, sans-serif" }}
            >
              총 지출
            </span>
            <span
              className="text-base sm:text-lg font-semibold"
              style={{ fontFamily: "'Pretendard', 'Apple SD Gothic Neo', -apple-system, sans-serif" }}
            >
              {formatKRWShort(total)}
            </span>
          </div>
        </div>

        {/* Legend and Details */}
        {showLegend && (
          <div className="flex-1 w-full min-w-0">
            <div className="space-y-1.5 sm:space-y-2 max-h-48 overflow-y-auto">
              {data.slice(0, 8).map((item) => (
                <div
                  key={item.categoryKey}
                  className="flex items-center justify-between gap-1.5 sm:gap-2 text-[10px] sm:text-xs"
                  style={{ fontFamily: "'Pretendard', 'Apple SD Gothic Neo', -apple-system, sans-serif" }}
                >
                  <div className="flex items-center gap-1.5 sm:gap-2 min-w-0">
                    <div
                      className="w-2 h-2 sm:w-2.5 sm:h-2.5 rounded-full shrink-0"
                      style={{
                        backgroundColor: item.color,
                        opacity: 0.85,
                        boxShadow: `0 0 0 1px ${item.color}30`
                      }}
                    />
                    <span className="truncate max-w-[80px] sm:max-w-[100px]">{item.category}</span>
                    <span className="text-muted-foreground text-[9px] sm:text-[10px] shrink-0">
                      ({item.percentage}%)
                    </span>
                  </div>
                  <span className="font-medium shrink-0 text-right tabular-nums">{formatKRWShort(item.amount)}</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default CategoryDonutChart
