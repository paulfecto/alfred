/**
 * Expense Chart Data Hook - Transform expense data for chart visualizations
 * Provides pre-computed chart data with business/personal split
 */

import { useMemo } from "react"
import type { Expense, ExpenseAnalysis, BenefitCategory } from "@/types/card"
import {
  groupByDay,
  groupByWeek,
  groupByMonth,
  prepareCategoryDonutData,
  prepareTreemapData,
  prepareHeatmapData,
  prepareStackedBarData,
  getAccountType,
  detectCategoryFromExpense,
  type CategoryChartData,
  type TreemapData,
  type HeatmapMonth,
  type StackedBarData,
} from "@/lib/chart-utils"

export interface ExpenseChartData {
  // Time-based aggregations (all include business/personal split)
  daily: ReturnType<typeof groupByDay>
  weekly: ReturnType<typeof groupByWeek>
  monthly: ReturnType<typeof groupByMonth>

  // Category breakdown
  categoryDonut: CategoryChartData[]
  businessCategoryDonut: CategoryChartData[]
  personalCategoryDonut: CategoryChartData[]

  // Treemap data
  treemap: TreemapData[]
  businessTreemap: TreemapData[]
  personalTreemap: TreemapData[]

  // Heatmap (calendar view)
  heatmap: HeatmapMonth[]

  // Stacked bar data
  stackedByMonth: StackedBarData[]
  stackedByWeek: StackedBarData[]

  // Summary stats by account type
  summary: {
    totalSpending: number
    businessSpending: number
    personalSpending: number
    businessPercentage: number
    personalPercentage: number
    transactionCount: number
    businessTransactions: number
    personalTransactions: number
  }

  // Category breakdown by account
  businessByCategory: Record<BenefitCategory, number>
  personalByCategory: Record<BenefitCategory, number>
}

/**
 * Hook to compute chart-ready data from expenses
 */
export function useExpenseChartData(
  expenses: Expense[],
  analysis: ExpenseAnalysis | null
): ExpenseChartData | null {
  return useMemo(() => {
    if (!analysis || expenses.length === 0) {
      return null
    }

    // Filter valid spending transactions
    const spending = expenses.filter(
      (e) => e.type === "출금" && e.include_in_calc
    )

    // Separate by account type
    const businessExpenses = spending.filter(
      (e) => getAccountType(e.source) === "business"
    )
    const personalExpenses = spending.filter(
      (e) => getAccountType(e.source) === "personal"
    )

    // Calculate spending by account
    const businessSpending = businessExpenses.reduce(
      (sum, e) => sum + Math.abs(e.amount),
      0
    )
    const personalSpending = personalExpenses.reduce(
      (sum, e) => sum + Math.abs(e.amount),
      0
    )
    const totalSpending = businessSpending + personalSpending

    // Category breakdown by account type
    const businessByCategory = computeCategoryTotals(businessExpenses)
    const personalByCategory = computeCategoryTotals(personalExpenses)

    // Prepare all chart data
    const daily = groupByDay(expenses)
    const weekly = groupByWeek(expenses)
    const monthly = groupByMonth(expenses)

    // Category donut data
    const categoryDonut = prepareCategoryDonutData(
      analysis.by_category,
      "combined",
      businessByCategory,
      personalByCategory
    )
    const businessCategoryDonut = prepareCategoryDonutData(
      businessByCategory,
      "business"
    )
    const personalCategoryDonut = prepareCategoryDonutData(
      personalByCategory,
      "personal"
    )

    // Treemap data
    const treemap = prepareTreemapData(
      analysis.by_category,
      businessByCategory,
      personalByCategory
    )
    const businessTreemap = prepareTreemapData(businessByCategory)
    const personalTreemap = prepareTreemapData(personalByCategory)

    // Heatmap data
    const heatmap = prepareHeatmapData(expenses)

    // Stacked bar data
    const stackedByMonth = prepareStackedBarData(expenses, "month")
    const stackedByWeek = prepareStackedBarData(expenses, "week")

    return {
      daily,
      weekly,
      monthly,
      categoryDonut,
      businessCategoryDonut,
      personalCategoryDonut,
      treemap,
      businessTreemap,
      personalTreemap,
      heatmap,
      stackedByMonth,
      stackedByWeek,
      summary: {
        totalSpending,
        businessSpending,
        personalSpending,
        businessPercentage:
          totalSpending > 0 ? (businessSpending / totalSpending) * 100 : 0,
        personalPercentage:
          totalSpending > 0 ? (personalSpending / totalSpending) * 100 : 0,
        transactionCount: spending.length,
        businessTransactions: businessExpenses.length,
        personalTransactions: personalExpenses.length,
      },
      businessByCategory,
      personalByCategory,
    }
  }, [expenses, analysis])
}

/**
 * Compute category totals from expense list
 */
function computeCategoryTotals(
  expenses: Expense[]
): Record<BenefitCategory, number> {
  const totals: Record<BenefitCategory, number> = {
    all: 0,
    shopping: 0,
    mart: 0,
    cafe: 0,
    restaurant: 0,
    delivery: 0,
    ott: 0,
    saas: 0,
    telecom: 0,
    transport: 0,
    gas: 0,
    travel: 0,
    medical: 0,
    education: 0,
    utility: 0,
    insurance: 0,
    fitness: 0,
    government: 0,
  }

  expenses.forEach((exp) => {
    const cat = detectCategoryFromExpense(exp)
    totals[cat] += Math.abs(exp.amount)
  })

  return totals
}

export default useExpenseChartData
