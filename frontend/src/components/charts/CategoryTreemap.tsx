/**
 * Category Treemap - Proportional visualization of spending categories
 * Uses Recharts Treemap directly (not available in Tremor)
 */

import { Treemap, ResponsiveContainer, Tooltip } from "recharts"
import type { TreemapData } from "@/lib/chart-utils"
import { formatKRW, formatKRWShort, ACCOUNT_COLORS } from "@/lib/chart-utils"

interface CategoryTreemapProps {
  data: TreemapData[]
  title?: string
  showSplit?: boolean
  className?: string
}

/**
 * Calculate relative luminance of a hex color
 * Returns value between 0 (black) and 1 (white)
 * Used for WCAG contrast calculations
 */
function getLuminance(hexColor: string): number {
  // Remove # if present
  const hex = hexColor.replace("#", "")

  // Handle short hex colors (e.g., #fff -> #ffffff)
  const fullHex =
    hex.length === 3
      ? hex
          .split("")
          .map((c) => c + c)
          .join("")
      : hex

  // Parse RGB values
  const r = parseInt(fullHex.substring(0, 2), 16) / 255
  const g = parseInt(fullHex.substring(2, 4), 16) / 255
  const b = parseInt(fullHex.substring(4, 6), 16) / 255

  // Convert to linear RGB using sRGB transfer function
  const toLinear = (c: number) =>
    c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4)

  // Calculate luminance using WCAG formula
  return 0.2126 * toLinear(r) + 0.7152 * toLinear(g) + 0.0722 * toLinear(b)
}

/**
 * Get contrasting text color based on background color luminance
 * Returns appropriate colors for WCAG AA contrast compliance
 */
function getContrastTextColors(bgColor: string): {
  primary: string
  secondary: string
} {
  const luminance = getLuminance(bgColor)
  // Use dark text on light backgrounds, light text on dark backgrounds
  // Threshold of 0.4 provides good balance for most colors
  if (luminance > 0.4) {
    return {
      primary: "rgba(0, 0, 0, 0.87)",
      secondary: "rgba(0, 0, 0, 0.6)",
    }
  }
  return {
    primary: "rgba(255, 255, 255, 0.95)",
    secondary: "rgba(255, 255, 255, 0.7)",
  }
}

// Truncate text to fit within available width
const truncateText = (text: string, maxWidth: number, fontSize: number): string => {
  // Korean characters are approximately square (1:1 aspect ratio)
  // Use 0.9 for Korean to account for actual glyph width
  const avgCharWidth = fontSize * 0.9
  const maxChars = Math.floor(maxWidth / avgCharWidth)

  if (text.length <= maxChars) return text
  if (maxChars <= 1) return ""
  if (maxChars <= 3) return text.charAt(0) + ".."
  return text.substring(0, maxChars - 2) + ".."
}

/**
 * Generate a unique gradient ID for each treemap cell
 * Creates an elegant top-to-bottom gradient for a softer, modern look
 */
const generateGradientId = (index: number) => `treemap-gradient-${index}`

// Factory to create custom content renderer with showSplit prop
const createCustomizedContent = (showSplit: boolean) => {
  let cellIndex = 0

  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  return (props: any) => {
    const { x, y, width, height, name, color, size, business = 0, personal = 0 } = props
    const total = business + personal
    const currentIndex = cellIndex++

    // Don't render if dimensions are invalid - return empty group instead of null for type safety
    if (!width || !height || width <= 0 || height <= 0) return <g />

    const bgColor = color || "#8884d8"
    const textColors = getContrastTextColors(bgColor)
    const gradientId = generateGradientId(currentIndex)

    // Increased thresholds for label visibility to prevent overlapping
    // Larger thresholds ensure text fits comfortably
    const showFullLabel = width >= 90 && height >= 55
    const showNameOnly = width >= 55 && height >= 40
    // Split bar only shows when there's enough vertical space for text + bar
    const showSplitBar = showSplit && total > 0 && width >= 70 && height >= 65

    // Don't render any labels if cell is too small
    if (!showNameOnly) {
      return (
        <g>
          <defs>
            <linearGradient id={gradientId} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor={bgColor} stopOpacity={0.85} />
              <stop offset="100%" stopColor={bgColor} stopOpacity={0.65} />
            </linearGradient>
          </defs>
          <rect
            x={x}
            y={y}
            width={width}
            height={height}
            fill={`url(#${gradientId})`}
            className="stroke-border/40"
            strokeWidth={1}
            rx={6}
          />
        </g>
      )
    }

    // Calculate appropriate font sizes based on cell dimensions
    const nameFontSize = Math.min(13, Math.max(9, width / 7))
    const amountFontSize = Math.min(11, Math.max(8, width / 9))

    // Calculate available text width with padding
    const textPadding = 8
    const availableWidth = width - textPadding * 2

    // Truncate name if needed
    const displayName = truncateText(name || "", availableWidth, nameFontSize)

    // Split bar dimensions
    const barHeight = 4
    const barPadding = 6
    const barY = y + height - barHeight - barPadding
    const barWidth = width - barPadding * 2
    const businessRatio = total > 0 ? business / total : 0

    // Adjust text position when split bar is shown to prevent overlap
    const textOffset = showSplitBar ? -8 : 0

    return (
      <g>
        <defs>
          <linearGradient id={gradientId} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={bgColor} stopOpacity={0.85} />
            <stop offset="100%" stopColor={bgColor} stopOpacity={0.65} />
          </linearGradient>
        </defs>
        <rect
          x={x}
          y={y}
          width={width}
          height={height}
          fill={`url(#${gradientId})`}
          className="stroke-border/40 transition-all duration-200 hover:stroke-border"
          strokeWidth={1}
          rx={6}
        />
        <text
          x={x + width / 2}
          y={(showFullLabel ? y + height / 2 - 6 : y + height / 2) + textOffset}
          textAnchor="middle"
          dominantBaseline="middle"
          fill={textColors.primary}
          fontSize={nameFontSize}
          fontWeight={500}
          fontFamily="'Pretendard', 'Apple SD Gothic Neo', -apple-system, sans-serif"
          style={{ userSelect: "none", pointerEvents: "none" }}
        >
          {displayName}
        </text>
        {showFullLabel && (
          <text
            x={x + width / 2}
            y={y + height / 2 + 10 + textOffset}
            textAnchor="middle"
            dominantBaseline="middle"
            fill={textColors.secondary}
            fontSize={amountFontSize}
            fontFamily="'Pretendard', 'Apple SD Gothic Neo', -apple-system, sans-serif"
            style={{ userSelect: "none", pointerEvents: "none" }}
          >
            {formatKRWShort(size || 0)}
          </text>
        )}
        {/* Business/Personal split bar */}
        {showSplitBar && (
          <>
            {/* Background bar (personal - green) */}
            <rect
              x={x + barPadding}
              y={barY}
              width={barWidth}
              height={barHeight}
              fill={ACCOUNT_COLORS.personal.primary}
              fillOpacity={0.7}
              rx={2}
            />
            {/* Overlay bar (business - blue) */}
            {businessRatio > 0 && (
              <rect
                x={x + barPadding}
                y={barY}
                width={barWidth * businessRatio}
                height={barHeight}
                fill={ACCOUNT_COLORS.business.primary}
                fillOpacity={0.7}
                rx={2}
              />
            )}
          </>
        )}
      </g>
    )
  }
}

// Custom tooltip
const CustomTooltip = ({
  active,
  payload,
  showSplit,
}: {
  active?: boolean
  payload?: { payload: TreemapData }[]
  showSplit?: boolean
}) => {
  if (!active || !payload || payload.length === 0) return null

  const data = payload[0].payload
  const total = data.business + data.personal

  return (
    <div className="bg-popover border border-border rounded-lg shadow-lg p-3 text-sm">
      <p className="font-medium mb-1">{data.name}</p>
      <p className="text-muted-foreground">{formatKRW(data.size)}</p>
      {showSplit && total > 0 && (
        <div className="mt-2 pt-2 border-t border-border/50 space-y-1">
          {data.business > 0 && (
            <div className="flex items-center gap-2">
              <div
                className="w-2 h-2 rounded-full"
                style={{ backgroundColor: ACCOUNT_COLORS.business.primary }}
              />
              <span>사업자: {formatKRWShort(data.business)}</span>
              <span className="text-muted-foreground">
                ({Math.round((data.business / data.size) * 100)}%)
              </span>
            </div>
          )}
          {data.personal > 0 && (
            <div className="flex items-center gap-2">
              <div
                className="w-2 h-2 rounded-full"
                style={{ backgroundColor: ACCOUNT_COLORS.personal.primary }}
              />
              <span>개인: {formatKRWShort(data.personal)}</span>
              <span className="text-muted-foreground">
                ({Math.round((data.personal / data.size) * 100)}%)
              </span>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export function CategoryTreemap({
  data,
  title = "카테고리 비율",
  showSplit = true,
  className = "",
}: CategoryTreemapProps) {
  if (data.length === 0) {
    return (
      <div className={`flex items-center justify-center h-64 ${className}`}>
        <p className="text-muted-foreground text-sm">데이터가 없습니다</p>
      </div>
    )
  }

  // Format data for Recharts Treemap - use flat structure
  const treemapData = data.map((item) => ({
    name: item.name,
    size: item.size,
    color: item.color,
    category: item.category,
    business: item.business,
    personal: item.personal,
  }))

  // Calculate total
  const total = data.reduce((sum, d) => sum + d.size, 0)

  return (
    <div className={`p-4 rounded-xl bg-card border border-border/50 ${className}`}>
      {title && (
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-sm font-medium text-muted-foreground">{title}</h3>
          <span className="text-xs text-muted-foreground">
            총 {formatKRWShort(total)}
          </span>
        </div>
      )}

      {/* Legend */}
      {showSplit && (
        <div className="flex gap-4 mb-4">
          <div className="flex items-center gap-2 text-sm">
            <div
              className="w-3 h-3 rounded-full"
              style={{ backgroundColor: ACCOUNT_COLORS.business.primary }}
            />
            <span>사업자</span>
          </div>
          <div className="flex items-center gap-2 text-sm">
            <div
              className="w-3 h-3 rounded-full"
              style={{ backgroundColor: ACCOUNT_COLORS.personal.primary }}
            />
            <span>개인</span>
          </div>
        </div>
      )}

      {/* Treemap */}
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <Treemap
            data={treemapData}
            dataKey="size"
            aspectRatio={4 / 3}
            fill="#8884d8"
            content={createCustomizedContent(showSplit)}
          >
            <Tooltip
              content={<CustomTooltip showSplit={showSplit} />}
              cursor={{ fill: "hsl(var(--muted) / 0.3)" }}
            />
          </Treemap>
        </ResponsiveContainer>
      </div>

      {/* Top categories list */}
      <div className="mt-4 pt-4 border-t border-border/50">
        <div className="flex flex-wrap gap-1.5 sm:gap-2">
          {data.slice(0, 5).map((item) => (
            <div
              key={item.category}
              className="flex items-center gap-1 sm:gap-2 px-1.5 sm:px-2 py-0.5 sm:py-1 rounded-full text-[10px] sm:text-xs"
              style={{ backgroundColor: `${item.color}20` }}
            >
              <div
                className="w-1.5 h-1.5 sm:w-2 sm:h-2 rounded-full shrink-0"
                style={{ backgroundColor: item.color }}
              />
              <span className="truncate max-w-[60px] sm:max-w-none">{item.name}</span>
              <span className="text-muted-foreground shrink-0">
                {Math.round((item.size / total) * 100)}%
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default CategoryTreemap
