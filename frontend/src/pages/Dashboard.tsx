/**
 * Dashboard - Professional expense analysis with Tremor charts
 * Hyundai Card-inspired annual report style visualizations
 * Business vs Personal account split with different colors
 */

import { useState, useMemo } from "react"
import { useNavigate } from "react-router-dom"
import {
  Wallet,
  TrendingUp,
  TrendingDown,
  PieChart,
  CreditCard,
  Upload,
  Sparkles,
  Building2,
  User,
  Calendar,
  BarChart3,
} from "lucide-react"
import { useExpenseAnalysis } from "@/hooks/useExpenseAnalysis"
import { useSpendingPattern, SPENDING_CATEGORIES } from "@/hooks/useSpendingPattern"
import { useExpenseChartData } from "@/hooks/useExpenseChartData"
import { formatKRWShort, ACCOUNT_COLORS } from "@/lib/chart-utils"
import {
  CategoryDonutChart,
  MonthlyTrendChart,
  WeeklyComparisonChart,
  StackedCategoryChart,
  DailyHeatmap,
  CategoryTreemap,
} from "@/components/charts"

type TimeView = "monthly" | "weekly" | "daily"
type AccountView = "combined" | "split"

export function Dashboard() {
  const navigate = useNavigate()
  const { analysis, expenses } = useExpenseAnalysis()
  const { patterns, totalMonthlySpending, recommendations } = useSpendingPattern()
  const chartData = useExpenseChartData(expenses, analysis)

  // View state
  const [timeView, setTimeView] = useState<TimeView>("monthly")
  const [accountView, setAccountView] = useState<AccountView>("split")

  // Calculate monthly averages from analysis
  const monthlyStats = useMemo(() => {
    if (!analysis) return null

    const startDate = analysis.date_range.start
    const endDate = analysis.date_range.end
    const monthsDiff = Math.max(
      1,
      (endDate.getFullYear() - startDate.getFullYear()) * 12 +
        (endDate.getMonth() - startDate.getMonth()) +
        1
    )

    return {
      monthlySpending: Math.round(analysis.total_spending / monthsDiff),
      monthlyIncome: Math.round(analysis.total_income / monthsDiff),
      monthlyNet: Math.round((analysis.total_income - analysis.total_spending) / monthsDiff),
      months: monthsDiff,
      balance: analysis.current_balance,
    }
  }, [analysis])

  // No data state - prompt user to import or enter data
  const hasExpenseData = expenses.length > 0
  const hasSpendingPatterns = patterns.length > 0
  const hasAnyData = hasExpenseData || hasSpendingPatterns

  if (!hasAnyData) {
    return (
      <div className="w-full">
        <div className="text-center py-12 sm:py-16">
          <div className="w-16 h-16 sm:w-20 sm:h-20 mx-auto mb-6 rounded-full bg-primary/10 flex items-center justify-center">
            <Wallet className="w-8 h-8 sm:w-10 sm:h-10 text-primary" />
          </div>
          <h1 className="text-xl sm:text-2xl font-semibold mb-2">소비 데이터가 없습니다</h1>
          <p className="text-sm sm:text-base text-muted-foreground mb-8 max-w-md mx-auto">
            지출 내역을 업로드하거나 직접 입력하여 맞춤 카드 추천을 받아보세요
          </p>

          <div className="flex flex-col sm:flex-row gap-3 sm:gap-4 justify-center">
            <button
              onClick={() => navigate("/expenses")}
              className="flex items-center justify-center gap-2 px-6 py-3 rounded-lg bg-primary text-primary-foreground hover:bg-primary/90 transition-colors min-h-[48px]"
            >
              <Upload className="w-5 h-5" />
              CSV 업로드
            </button>
            <button
              onClick={() => navigate("/expenses/recommend")}
              className="flex items-center justify-center gap-2 px-6 py-3 rounded-lg bg-secondary hover:bg-secondary/80 transition-colors min-h-[48px]"
            >
              <Sparkles className="w-5 h-5" />
              직접 입력
            </button>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="w-full space-y-4 sm:space-y-6">
      {/* Header with Account Toggle */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-lg sm:text-xl font-medium mb-0.5 sm:mb-1">내 소비 현황</h1>
          {monthlyStats && (
            <p className="text-xs sm:text-sm text-muted-foreground">
              최근 {monthlyStats.months}개월 데이터 기준
            </p>
          )}
        </div>

        {/* Account View Toggle */}
        {chartData && (
          <div className="flex items-center gap-2">
            <div className="flex rounded-lg bg-secondary/50 p-1">
              <button
                onClick={() => setAccountView("combined")}
                className={`flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
                  accountView === "combined"
                    ? "bg-card text-foreground shadow-sm"
                    : "text-muted-foreground hover:text-foreground"
                }`}
              >
                <BarChart3 className="w-3.5 h-3.5" />
                합계
              </button>
              <button
                onClick={() => setAccountView("split")}
                className={`flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
                  accountView === "split"
                    ? "bg-card text-foreground shadow-sm"
                    : "text-muted-foreground hover:text-foreground"
                }`}
              >
                <User className="w-3.5 h-3.5" />
                분리
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Summary Cards - Business vs Personal */}
      {monthlyStats && chartData && (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-2 sm:gap-3 md:gap-4">
          {/* Monthly Spending */}
          <div className="p-3 sm:p-4 rounded-xl bg-card border border-border/50">
            <div className="flex items-center gap-1.5 sm:gap-2 mb-2">
              <TrendingDown className="h-4 w-4 text-rose-500" />
              <span className="text-xs text-muted-foreground">월 평균 지출</span>
            </div>
            <div className="text-xl font-semibold text-rose-500">
              {formatKRWShort(monthlyStats.monthlySpending)}
            </div>
            {accountView === "split" && (
              <div className="flex gap-3 mt-2 text-xs">
                <span style={{ color: ACCOUNT_COLORS.business.primary }}>
                  <Building2 className="w-3 h-3 inline mr-1" />
                  {formatKRWShort(chartData.summary.businessSpending / monthlyStats.months)}
                </span>
                <span style={{ color: ACCOUNT_COLORS.personal.primary }}>
                  <User className="w-3 h-3 inline mr-1" />
                  {formatKRWShort(chartData.summary.personalSpending / monthlyStats.months)}
                </span>
              </div>
            )}
          </div>

          {/* Monthly Income */}
          <div className="p-3 sm:p-4 rounded-xl bg-card border border-border/50">
            <div className="flex items-center gap-1.5 sm:gap-2 mb-2">
              <TrendingUp className="h-4 w-4 text-emerald-500" />
              <span className="text-xs text-muted-foreground">월 평균 수입</span>
            </div>
            <div className="text-xl font-semibold text-emerald-500">
              {formatKRWShort(monthlyStats.monthlyIncome)}
            </div>
          </div>

          {/* Net */}
          <div className="p-3 sm:p-4 rounded-xl bg-card border border-border/50">
            <div className="flex items-center gap-1.5 sm:gap-2 mb-2">
              <Wallet className="h-4 w-4 text-muted-foreground" />
              <span className="text-xs text-muted-foreground">월 순이익</span>
            </div>
            <div className={`text-xl font-semibold ${monthlyStats.monthlyNet >= 0 ? "text-emerald-500" : "text-rose-500"}`}>
              {monthlyStats.monthlyNet >= 0 ? "+" : ""}{formatKRWShort(monthlyStats.monthlyNet)}
            </div>
          </div>

          {/* Balance */}
          <div className="p-3 sm:p-4 rounded-xl bg-card border border-border/50">
            <div className="flex items-center gap-1.5 sm:gap-2 mb-2">
              <CreditCard className="h-4 w-4 text-primary" />
              <span className="text-xs text-muted-foreground">현재 잔액</span>
            </div>
            <div className="text-xl font-semibold">
              {formatKRWShort(monthlyStats.balance ?? 0)}
            </div>
          </div>
        </div>
      )}

      {/* Account Split Summary Bar */}
      {chartData && chartData.summary.totalSpending > 0 && accountView === "split" && (
        <div className="p-4 rounded-xl bg-card border border-border/50">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-medium">사업자 vs 개인 비율</h3>
            <span className="text-xs text-muted-foreground">
              총 {formatKRWShort(chartData.summary.totalSpending)}
            </span>
          </div>
          <div className="h-3 rounded-full overflow-hidden flex bg-secondary/30">
            <div
              className="h-full transition-all duration-500"
              style={{
                width: `${chartData.summary.businessPercentage}%`,
                backgroundColor: ACCOUNT_COLORS.business.primary,
              }}
            />
            <div
              className="h-full transition-all duration-500"
              style={{
                width: `${chartData.summary.personalPercentage}%`,
                backgroundColor: ACCOUNT_COLORS.personal.primary,
              }}
            />
          </div>
          <div className="flex justify-between mt-2 text-xs">
            <span style={{ color: ACCOUNT_COLORS.business.primary }}>
              <Building2 className="w-3 h-3 inline mr-1" />
              사업자 {chartData.summary.businessPercentage.toFixed(0)}%
              ({formatKRWShort(chartData.summary.businessSpending)})
            </span>
            <span style={{ color: ACCOUNT_COLORS.personal.primary }}>
              <User className="w-3 h-3 inline mr-1" />
              개인 {chartData.summary.personalPercentage.toFixed(0)}%
              ({formatKRWShort(chartData.summary.personalSpending)})
            </span>
          </div>
        </div>
      )}

      {/* Time Period Tabs */}
      {chartData && (
        <div className="flex items-center gap-2">
          <Calendar className="w-4 h-4 text-muted-foreground" />
          <div className="flex rounded-lg bg-secondary/50 p-1">
            <button
              onClick={() => setTimeView("monthly")}
              className={`px-4 py-1.5 rounded-md text-xs font-medium transition-colors ${
                timeView === "monthly"
                  ? "bg-card text-foreground shadow-sm"
                  : "text-muted-foreground hover:text-foreground"
              }`}
            >
              월간
            </button>
            <button
              onClick={() => setTimeView("weekly")}
              className={`px-4 py-1.5 rounded-md text-xs font-medium transition-colors ${
                timeView === "weekly"
                  ? "bg-card text-foreground shadow-sm"
                  : "text-muted-foreground hover:text-foreground"
              }`}
            >
              주간
            </button>
            <button
              onClick={() => setTimeView("daily")}
              className={`px-4 py-1.5 rounded-md text-xs font-medium transition-colors ${
                timeView === "daily"
                  ? "bg-card text-foreground shadow-sm"
                  : "text-muted-foreground hover:text-foreground"
              }`}
            >
              일간
            </button>
          </div>
        </div>
      )}

      {/* Charts Grid */}
      {chartData && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 md:gap-6">
          {/* Category Donut Chart */}
          <CategoryDonutChart
            data={chartData.categoryDonut}
            title="카테고리별 지출"
            showLegend={true}
          />

          {/* Category Treemap */}
          <CategoryTreemap
            data={chartData.treemap}
            title="지출 비율"
            showSplit={accountView === "split"}
          />
        </div>
      )}

      {/* Time-based Charts */}
      {chartData && (
        <>
          {timeView === "monthly" && (
            <MonthlyTrendChart
              data={chartData.monthly}
              title="월별 지출 추이"
              showSplit={accountView === "split"}
              variant="area"
            />
          )}

          {timeView === "weekly" && (
            <WeeklyComparisonChart
              data={chartData.weekly}
              title="주간 지출 비교"
              showSplit={accountView === "split"}
            />
          )}

          {timeView === "daily" && (
            <DailyHeatmap
              data={chartData.heatmap}
              title="일별 지출 히트맵"
              showLegend={true}
            />
          )}
        </>
      )}

      {/* Stacked Category Chart */}
      {chartData && timeView === "monthly" && (
        <StackedCategoryChart
          data={chartData.stackedByMonth}
          title="월별 카테고리 지출"
          showLegend={true}
        />
      )}

      {chartData && timeView === "weekly" && (
        <StackedCategoryChart
          data={chartData.stackedByWeek}
          title="주별 카테고리 지출"
          showLegend={true}
        />
      )}

      {/* Spending Patterns from Manual Input */}
      {patterns.length > 0 && (
        <div className="p-4 rounded-xl bg-card border border-border/50">
          <div className="flex items-center gap-2 mb-4">
            <Wallet className="h-4 w-4 text-primary" />
            <h2 className="text-sm font-medium">입력된 월 지출</h2>
            <span className="text-xs text-muted-foreground ml-auto">
              총 {totalMonthlySpending.toLocaleString()}원/월
            </span>
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
            {patterns.slice(0, 6).map((pattern) => {
              const catInfo = SPENDING_CATEGORIES.find((c) => c.category === pattern.category)
              return (
                <div key={pattern.category} className="p-3 rounded-lg bg-secondary/30 text-center">
                  <p className="text-xs text-muted-foreground truncate mb-1">
                    {catInfo?.label || pattern.category}
                  </p>
                  <p className="text-sm font-semibold">
                    {formatKRWShort(pattern.amount * pattern.frequency)}
                  </p>
                </div>
              )
            })}
          </div>
          <button
            onClick={() => navigate("/expenses/recommend")}
            className="w-full mt-4 py-2 text-xs text-muted-foreground hover:text-foreground transition-colors"
          >
            지출 패턴 수정 →
          </button>
        </div>
      )}

      {/* Card Recommendations */}
      {recommendations.length > 0 && (
        <div className="p-4 rounded-xl bg-card border border-border/50">
          <div className="flex items-center gap-2 mb-4">
            <Sparkles className="h-4 w-4 text-amber-500" />
            <h2 className="text-sm font-medium">추천 카드</h2>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {recommendations.slice(0, 3).map((rec, i) => (
              <div key={rec.card.id} className="p-4 rounded-lg bg-secondary/30 border border-border/30">
                <div className="flex items-start gap-2 mb-2">
                  <span className="w-5 h-5 rounded-full bg-amber-500/20 text-amber-500 text-xs font-bold flex items-center justify-center shrink-0">
                    {i + 1}
                  </span>
                  <div className="min-w-0">
                    <p className="text-sm font-medium truncate">{rec.card.name}</p>
                    <p className="text-xs text-muted-foreground">{rec.card.issuer}</p>
                  </div>
                </div>
                <div className="flex items-center justify-between text-xs">
                  <span className="text-muted-foreground">예상 혜택</span>
                  <span className="font-medium text-emerald-500">
                    월 {Math.round(rec.estimated_monthly_benefit).toLocaleString()}원
                  </span>
                </div>
              </div>
            ))}
          </div>
          <button
            onClick={() => navigate("/expenses/recommend")}
            className="w-full mt-4 py-2 text-xs text-muted-foreground hover:text-foreground transition-colors"
          >
            더 많은 추천 보기 →
          </button>
        </div>
      )}

      {/* No Recommendations Yet - CTA */}
      {recommendations.length === 0 && hasAnyData && (
        <div className="p-6 rounded-xl bg-card border border-border/50 text-center">
          <Sparkles className="w-10 h-10 mx-auto mb-3 text-amber-500/50" />
          <h3 className="text-base font-medium mb-1">맞춤 카드 추천 받기</h3>
          <p className="text-sm text-muted-foreground mb-4">
            지출 패턴을 기반으로 최적의 카드를 추천해드립니다
          </p>
          <button
            onClick={() => navigate("/expenses/recommend")}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-primary text-primary-foreground hover:bg-primary/90 transition-colors text-sm"
          >
            <Sparkles className="w-4 h-4" />
            추천 받기
          </button>
        </div>
      )}

      {/* Quick Actions */}
      {hasExpenseData && (
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
          <button
            onClick={() => navigate("/expenses")}
            className="p-4 rounded-xl bg-card border border-border/50 hover:bg-secondary/50 transition-colors text-left group"
          >
            <PieChart className="w-5 h-5 text-primary mb-2 group-hover:scale-110 transition-transform" />
            <span className="text-sm font-medium block">상세 분석</span>
            <span className="text-xs text-muted-foreground">카테고리별 지출</span>
          </button>
          <button
            onClick={() => navigate("/expenses/recommend")}
            className="p-4 rounded-xl bg-card border border-border/50 hover:bg-secondary/50 transition-colors text-left group"
          >
            <Sparkles className="w-5 h-5 text-amber-500 mb-2 group-hover:scale-110 transition-transform" />
            <span className="text-sm font-medium block">카드 추천</span>
            <span className="text-xs text-muted-foreground">맞춤 카드 찾기</span>
          </button>
          <button
            onClick={() => navigate("/expenses/compare")}
            className="p-4 rounded-xl bg-card border border-border/50 hover:bg-secondary/50 transition-colors text-left group"
          >
            <CreditCard className="w-5 h-5 text-blue-500 mb-2 group-hover:scale-110 transition-transform" />
            <span className="text-sm font-medium block">카드 비교</span>
            <span className="text-xs text-muted-foreground">혜택 비교하기</span>
          </button>
          <button
            onClick={() => navigate("/expenses/cards")}
            className="p-4 rounded-xl bg-card border border-border/50 hover:bg-secondary/50 transition-colors text-left group"
          >
            <Wallet className="w-5 h-5 text-emerald-500 mb-2 group-hover:scale-110 transition-transform" />
            <span className="text-sm font-medium block">카드 목록</span>
            <span className="text-xs text-muted-foreground">전체 카드 보기</span>
          </button>
        </div>
      )}
    </div>
  )
}

export default Dashboard
