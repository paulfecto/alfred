/**
 * Weekly Comparison Chart - Bar chart comparing weekly spending
 * Using Recharts BarChart directly for full color control in dark mode
 */

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts"
import { formatKRW, formatKRWShort, ACCOUNT_COLORS } from "@/lib/chart-utils"

interface WeeklyData {
  week: string
  weekLabel: string
  amount: number
  business: number
  personal: number
}

interface WeeklyComparisonChartProps {
  data: WeeklyData[]
  title?: string
  showSplit?: boolean
  className?: string
}

// Custom tooltip
const CustomTooltip = ({
  active,
  payload,
  label,
  showSplit,
}: {
  active?: boolean
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  payload?: any[]
  label?: string
  showSplit?: boolean
}) => {
  if (!active || !payload || payload.length === 0) return null

  return (
    <div className="bg-popover border border-border rounded-lg shadow-lg p-3 text-sm">
      <p className="font-medium mb-2">{label}</p>
      <div className="space-y-1">
        {payload.map((p, idx) => (
          <div key={idx} className="flex items-center gap-2">
            <div
              className="w-2 h-2 rounded-full ring-1 ring-white/20"
              style={{ backgroundColor: p.color, opacity: 0.9 }}
            />
            <span className="text-muted-foreground">{p.name}:</span>
            <span className="font-medium">{formatKRW(p.value)}</span>
          </div>
        ))}
        {showSplit && payload.length === 2 && (
          <div className="pt-1 mt-1 border-t border-border/50 text-muted-foreground">
            총: {formatKRWShort(payload[0].value + payload[1].value)}
          </div>
        )}
      </div>
    </div>
  )
}

export function WeeklyComparisonChart({
  data,
  title = "주간 지출 비교",
  showSplit = true,
  className = "",
}: WeeklyComparisonChartProps) {
  if (data.length === 0) {
    return (
      <div className={`flex items-center justify-center h-64 ${className}`}>
        <p className="text-muted-foreground text-sm">데이터가 없습니다</p>
      </div>
    )
  }

  // Take last 8 weeks for better visibility
  const recentData = data.slice(-8)

  // Prepare data for Recharts
  const chartData = recentData.map((item) => ({
    week: item.weekLabel,
    총지출: item.amount,
    사업자: item.business,
    개인: item.personal,
  }))

  // Calculate stats
  const totalSpending = recentData.reduce((sum, d) => sum + d.amount, 0)
  const avgWeekly = recentData.length > 0 ? totalSpending / recentData.length : 0
  const thisWeek = recentData[recentData.length - 1]
  const lastWeek = recentData[recentData.length - 2]
  const weekChange = thisWeek && lastWeek
    ? ((thisWeek.amount - lastWeek.amount) / lastWeek.amount) * 100
    : 0

  return (
    <div className={`p-4 rounded-xl bg-card border border-border/50 ${className}`}>
      {title && (
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-sm font-medium text-muted-foreground">{title}</h3>
          {/* Week-over-week change */}
          {thisWeek && lastWeek && (
            <span
              className={`px-2 py-1 rounded-full text-xs ${
                weekChange > 0
                  ? "bg-rose-500/10 text-rose-500"
                  : weekChange < 0
                  ? "bg-emerald-500/10 text-emerald-500"
                  : "bg-secondary text-muted-foreground"
              }`}
            >
              {weekChange > 0 ? "+" : ""}
              {weekChange.toFixed(1)}% vs 지난주
            </span>
          )}
        </div>
      )}

      {/* Legend */}
      {showSplit && (
        <div className="flex gap-4 mb-4">
          <div className="flex items-center gap-2 text-sm">
            <div
              className="w-3 h-3 rounded-full ring-1 ring-white/20"
              style={{ backgroundColor: ACCOUNT_COLORS.business.primary, opacity: 0.85 }}
            />
            <span>사업자</span>
          </div>
          <div className="flex items-center gap-2 text-sm">
            <div
              className="w-3 h-3 rounded-full ring-1 ring-white/20"
              style={{ backgroundColor: ACCOUNT_COLORS.personal.primary, opacity: 0.85 }}
            />
            <span>개인</span>
          </div>
        </div>
      )}

      {/* Chart */}
      <div className="h-64 [&_.recharts-cartesian-axis-tick-value]:fill-muted-foreground">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={chartData} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
            <CartesianGrid
              strokeDasharray="3 3"
              vertical={false}
              stroke="hsl(var(--border))"
              opacity={0.5}
            />
            <XAxis
              dataKey="week"
              axisLine={false}
              tickLine={false}
              tick={{ fontSize: 10, fill: "hsl(var(--muted-foreground))" }}
              tickMargin={8}
            />
            <YAxis
              axisLine={false}
              tickLine={false}
              tick={{ fontSize: 10, fill: "hsl(var(--muted-foreground))" }}
              tickFormatter={(value) => formatKRWShort(value)}
              width={65}
            />
            <Tooltip content={<CustomTooltip showSplit={showSplit} />} />
            {showSplit ? (
              <>
                <Bar
                  dataKey="사업자"
                  stackId="stack"
                  fill={ACCOUNT_COLORS.business.primary}
                  fillOpacity={0.85}
                  radius={[0, 0, 0, 0]}
                />
                <Bar
                  dataKey="개인"
                  stackId="stack"
                  fill={ACCOUNT_COLORS.personal.primary}
                  fillOpacity={0.85}
                  radius={[4, 4, 0, 0]}
                />
              </>
            ) : (
              <Bar
                dataKey="총지출"
                fill={ACCOUNT_COLORS.combined.primary}
                fillOpacity={0.85}
                radius={[4, 4, 0, 0]}
              />
            )}
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Stats row */}
      <div className="grid grid-cols-2 gap-4 mt-4 pt-4 border-t border-border/50">
        <div className="text-center">
          <p className="text-xs text-muted-foreground">이번 주</p>
          <p className="text-lg font-semibold">
            {formatKRWShort(thisWeek?.amount || 0)}
          </p>
          {showSplit && thisWeek && (
            <div className="flex justify-center gap-2 text-xs mt-1">
              <span style={{ color: ACCOUNT_COLORS.business.primary }}>
                사업 {formatKRWShort(thisWeek.business)}
              </span>
              <span style={{ color: ACCOUNT_COLORS.personal.primary }}>
                개인 {formatKRWShort(thisWeek.personal)}
              </span>
            </div>
          )}
        </div>
        <div className="text-center">
          <p className="text-xs text-muted-foreground">주간 평균</p>
          <p className="text-lg font-semibold">{formatKRWShort(avgWeekly)}</p>
          <p className="text-xs text-muted-foreground mt-1">
            최근 {recentData.length}주 기준
          </p>
        </div>
      </div>
    </div>
  )
}

export default WeeklyComparisonChart
