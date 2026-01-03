/**
 * Stacked Category Chart - Shows category spending over time periods
 * Using Recharts BarChart directly for full color control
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
import { formatKRWShort } from "@/lib/chart-utils"

interface StackedBarData {
  label: string
  [key: string]: string | number
}

interface StackedCategoryChartProps {
  data: StackedBarData[]
  title?: string
  showLegend?: boolean
  className?: string
}

// Map category labels to hex colors - muted/elegant variants for modern look
const CATEGORY_HEX_COLORS: Record<string, string> = {
  "쇼핑": "#d97706",       // amber-600 (slightly muted)
  "마트/편의점": "#0d9488", // teal-600 (elegant teal)
  "카페/베이커리": "#9333ea", // purple-600 (rich purple)
  "외식": "#dc2626",        // red-600 (deeper red)
  "배달앱": "#ea580c",      // orange-600 (warm orange)
  "OTT/스트리밍": "#db2777", // pink-600 (muted pink)
  "SaaS/개발도구": "#4f46e5", // indigo-600 (deep indigo)
  "통신": "#0891b2",        // cyan-600 (stays elegant)
  "대중교통": "#7c3aed",    // violet-600 (muted violet)
  "주유": "#65a30d",        // lime-600 (less neon)
  "여행": "#0891b2",        // cyan-600 (consistent)
  "의료": "#e11d48",        // rose-600 (elegant rose)
  "교육": "#6d28d9",        // violet-700 (deep violet)
  "공과금": "#475569",      // slate-600 (muted gray)
  "보험": "#0284c7",        // sky-600 (muted sky)
  "헬스/운동": "#ea580c",   // orange-600 (consistent)
  "정부/세금": "#334155",   // slate-700 (darker muted)
  "기타": "#78716c",        // stone-500 (elegant gray)
}

// Custom tooltip
const CustomTooltip = ({
  active,
  payload,
  label,
}: {
  active?: boolean
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  payload?: any[]
  label?: string
}) => {
  if (!active || !payload || payload.length === 0) return null

  return (
    <div className="bg-popover border border-border rounded-lg shadow-lg p-3 text-sm">
      <p className="font-medium mb-2">{label}</p>
      <div className="space-y-1">
        {payload
          .filter((p) => p.value > 0)
          .map((p, idx) => (
            <div key={idx} className="flex items-center gap-2">
              <div
                className="w-2 h-2 rounded-full ring-1 ring-white/20"
                style={{ backgroundColor: p.color, opacity: 0.9 }}
              />
              <span className="text-muted-foreground">{p.name}:</span>
              <span className="font-medium">{formatKRWShort(p.value)}</span>
            </div>
          ))}
      </div>
    </div>
  )
}

export function StackedCategoryChart({
  data,
  title = "기간별 카테고리 지출",
  showLegend = true,
  className = "",
}: StackedCategoryChartProps) {
  if (data.length === 0) {
    return (
      <div className={`flex items-center justify-center h-64 ${className}`}>
        <p className="text-muted-foreground text-sm">데이터가 없습니다</p>
      </div>
    )
  }

  // Get all categories from the data (excluding 'label')
  const allCategories = new Set<string>()
  data.forEach((item) => {
    Object.keys(item).forEach((key) => {
      if (key !== "label" && typeof item[key] === "number" && item[key] > 0) {
        allCategories.add(key)
      }
    })
  })

  // Sort categories by total amount (most spending first)
  const categoryTotals = Array.from(allCategories).map((cat) => ({
    name: cat,
    total: data.reduce((sum, item) => sum + ((item[cat] as number) || 0), 0),
  }))
  categoryTotals.sort((a, b) => b.total - a.total)

  // Take top 8 categories for visibility
  const topCategories = categoryTotals.slice(0, 8).map((c) => c.name)

  // Calculate totals
  const grandTotal = categoryTotals.reduce((sum, c) => sum + c.total, 0)

  return (
    <div className={`p-4 rounded-xl bg-card border border-border/50 ${className}`}>
      {title && (
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-sm font-medium text-muted-foreground">{title}</h3>
          <span className="text-xs text-muted-foreground">
            총 {formatKRWShort(grandTotal)}
          </span>
        </div>
      )}

      {/* Custom Legend */}
      {showLegend && (
        <div className="flex flex-wrap gap-1.5 sm:gap-2 mb-4">
          {categoryTotals.slice(0, 8).map(({ name, total }) => (
            <div
              key={name}
              className="flex items-center gap-1 sm:gap-1.5 px-1.5 sm:px-2 py-0.5 sm:py-1 rounded-full bg-secondary/30 text-[10px] sm:text-xs"
            >
              <div
                className="w-1.5 h-1.5 sm:w-2 sm:h-2 rounded-full shrink-0 ring-1 ring-white/20"
                style={{
                  backgroundColor: CATEGORY_HEX_COLORS[name] || "#78716c",
                  opacity: 0.9,
                }}
              />
              <span className="truncate max-w-[70px] sm:max-w-none">{name}</span>
              <span className="text-muted-foreground shrink-0">
                ({Math.round((total / grandTotal) * 100)}%)
              </span>
            </div>
          ))}
        </div>
      )}

      {/* Chart */}
      <div className="h-72 [&_.recharts-cartesian-axis-tick-value]:fill-muted-foreground">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
            <CartesianGrid
              strokeDasharray="3 3"
              vertical={false}
              stroke="hsl(var(--border))"
              opacity={0.5}
            />
            <XAxis
              dataKey="label"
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
              width={70}
            />
            <Tooltip content={<CustomTooltip />} />
            {topCategories.map((category, index) => (
              <Bar
                key={category}
                dataKey={category}
                stackId="stack"
                fill={CATEGORY_HEX_COLORS[category] || "#78716c"}
                fillOpacity={0.85}
                // Top bar in stack gets rounded top corners
                radius={index === topCategories.length - 1 ? [4, 4, 0, 0] : [0, 0, 0, 0]}
              />
            ))}
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Category breakdown table */}
      <div className="mt-4 pt-4 border-t border-border/50">
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
          {categoryTotals.slice(0, 4).map(({ name, total }) => (
            <div key={name} className="text-center p-2 rounded-lg bg-secondary/20">
              <p className="text-xs text-muted-foreground truncate">{name}</p>
              <p className="text-sm font-medium">{formatKRWShort(total)}</p>
              <p className="text-xs text-muted-foreground">
                {Math.round((total / grandTotal) * 100)}%
              </p>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default StackedCategoryChart
