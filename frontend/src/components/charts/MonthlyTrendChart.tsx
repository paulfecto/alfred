/**
 * Monthly Trend Chart - Line/Area chart showing spending trends over months
 * Using Recharts directly for full color control in dark mode
 */

import {
  AreaChart,
  Area,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts"
import { formatKRW, formatKRWShort, ACCOUNT_COLORS } from "@/lib/chart-utils"

interface MonthlyData {
  month: string
  monthLabel: string
  amount: number
  business: number
  personal: number
}

interface MonthlyTrendChartProps {
  data: MonthlyData[]
  title?: string
  showSplit?: boolean
  variant?: "line" | "area"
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

export function MonthlyTrendChart({
  data,
  title = "월별 지출 추이",
  showSplit = true,
  variant = "area",
  className = "",
}: MonthlyTrendChartProps) {
  if (data.length === 0) {
    return (
      <div className={`flex items-center justify-center h-64 ${className}`}>
        <p className="text-muted-foreground text-sm">데이터가 없습니다</p>
      </div>
    )
  }

  // Prepare data for Recharts
  const chartData = data.map((item) => ({
    date: item.monthLabel.replace("년 ", ".").replace("월", ""),
    총지출: item.amount,
    사업자: item.business,
    개인: item.personal,
  }))

  // Calculate summary stats
  const totalSpending = data.reduce((sum, d) => sum + d.amount, 0)
  const avgMonthly = data.length > 0 ? totalSpending / data.length : 0
  const maxMonth = data.reduce(
    (max, d) => (d.amount > max.amount ? d : max),
    data[0]
  )
  const minMonth = data.reduce(
    (min, d) => (d.amount < min.amount ? d : min),
    data[0]
  )

  return (
    <div className={`p-4 rounded-xl bg-card border border-border/50 ${className}`}>
      {title && (
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-sm font-medium text-muted-foreground">{title}</h3>
          {/* Summary badges */}
          <div className="flex gap-2 text-xs">
            <span className="px-2 py-1 rounded-full bg-secondary/50">
              평균 {formatKRWShort(avgMonthly)}/월
            </span>
          </div>
        </div>
      )}

      {/* Legend for business/personal */}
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
          {variant === "area" ? (
            <AreaChart data={chartData} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
              <defs>
                <linearGradient id="gradientBusiness" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor={ACCOUNT_COLORS.business.primary} stopOpacity={0.4} />
                  <stop offset="95%" stopColor={ACCOUNT_COLORS.business.primary} stopOpacity={0.05} />
                </linearGradient>
                <linearGradient id="gradientPersonal" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor={ACCOUNT_COLORS.personal.primary} stopOpacity={0.4} />
                  <stop offset="95%" stopColor={ACCOUNT_COLORS.personal.primary} stopOpacity={0.05} />
                </linearGradient>
                <linearGradient id="gradientCombined" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor={ACCOUNT_COLORS.combined.primary} stopOpacity={0.4} />
                  <stop offset="95%" stopColor={ACCOUNT_COLORS.combined.primary} stopOpacity={0.05} />
                </linearGradient>
              </defs>
              <CartesianGrid
                strokeDasharray="3 3"
                vertical={false}
                stroke="hsl(var(--border))"
                opacity={0.5}
              />
              <XAxis
                dataKey="date"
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
                  <Area
                    type="monotone"
                    dataKey="사업자"
                    stroke={ACCOUNT_COLORS.business.primary}
                    strokeWidth={2}
                    fill="url(#gradientBusiness)"
                    fillOpacity={1}
                  />
                  <Area
                    type="monotone"
                    dataKey="개인"
                    stroke={ACCOUNT_COLORS.personal.primary}
                    strokeWidth={2}
                    fill="url(#gradientPersonal)"
                    fillOpacity={1}
                  />
                </>
              ) : (
                <Area
                  type="monotone"
                  dataKey="총지출"
                  stroke={ACCOUNT_COLORS.combined.primary}
                  strokeWidth={2}
                  fill="url(#gradientCombined)"
                  fillOpacity={1}
                />
              )}
            </AreaChart>
          ) : (
            <LineChart data={chartData} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
              <CartesianGrid
                strokeDasharray="3 3"
                vertical={false}
                stroke="hsl(var(--border))"
                opacity={0.5}
              />
              <XAxis
                dataKey="date"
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
                  <Line
                    type="monotone"
                    dataKey="사업자"
                    stroke={ACCOUNT_COLORS.business.primary}
                    strokeWidth={2}
                    dot={{ fill: ACCOUNT_COLORS.business.primary, strokeWidth: 0, r: 3 }}
                    activeDot={{ r: 5, strokeWidth: 2, stroke: "hsl(var(--background))" }}
                  />
                  <Line
                    type="monotone"
                    dataKey="개인"
                    stroke={ACCOUNT_COLORS.personal.primary}
                    strokeWidth={2}
                    dot={{ fill: ACCOUNT_COLORS.personal.primary, strokeWidth: 0, r: 3 }}
                    activeDot={{ r: 5, strokeWidth: 2, stroke: "hsl(var(--background))" }}
                  />
                </>
              ) : (
                <Line
                  type="monotone"
                  dataKey="총지출"
                  stroke={ACCOUNT_COLORS.combined.primary}
                  strokeWidth={2}
                  dot={{ fill: ACCOUNT_COLORS.combined.primary, strokeWidth: 0, r: 3 }}
                  activeDot={{ r: 5, strokeWidth: 2, stroke: "hsl(var(--background))" }}
                />
              )}
            </LineChart>
          )}
        </ResponsiveContainer>
      </div>

      {/* Stats row */}
      <div className="grid grid-cols-3 gap-4 mt-4 pt-4 border-t border-border/50">
        <div className="text-center">
          <p className="text-xs text-muted-foreground">최고</p>
          <p className="text-sm font-medium text-rose-500">
            {maxMonth?.monthLabel?.replace("년 ", ".").replace("월", "")}
          </p>
          <p className="text-xs text-muted-foreground">
            {formatKRWShort(maxMonth?.amount || 0)}
          </p>
        </div>
        <div className="text-center">
          <p className="text-xs text-muted-foreground">평균</p>
          <p className="text-sm font-medium">{formatKRWShort(avgMonthly)}</p>
          <p className="text-xs text-muted-foreground">월 평균</p>
        </div>
        <div className="text-center">
          <p className="text-xs text-muted-foreground">최저</p>
          <p className="text-sm font-medium text-emerald-500">
            {minMonth?.monthLabel?.replace("년 ", ".").replace("월", "")}
          </p>
          <p className="text-xs text-muted-foreground">
            {formatKRWShort(minMonth?.amount || 0)}
          </p>
        </div>
      </div>
    </div>
  )
}

export default MonthlyTrendChart
