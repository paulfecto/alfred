/**
 * Expense Analysis Hook - CSV parsing and spending analysis
 * With transaction exclusion filters and improved category detection
 */

import { useState, useMemo, useCallback, useEffect } from "react"
import type {
  Expense,
  ExpenseAnalysis,
  BenefitCategory,
  SpendingPattern,
  ExclusionReason,
} from "@/types/card"
import { detectCategoryFromExpense } from "@/lib/chart-utils"

// Re-export for use in components
export { MERCHANT_CATEGORY_MAP } from "@/types/card"

// localStorage key for persisting expense data
const EXPENSE_STORAGE_KEY = "alfred_expense_data"

// Credit card companies for detecting bill payments
const CREDIT_CARD_COMPANIES = [
  "현대카드",
  "삼성카드",
  "신한카드",
  "KB국민카드",
  "우리카드",
  "우리비씨카드",
  "하나카드",
  "롯데카드",
  "BC카드",
  "NH농협카드",
  "씨티카드",
]

// My own name for detecting internal transfers
const MY_NAMES = ["홍바울", "HONG PAUL", "Paul Hong"]

/**
 * Determines if a transaction should be excluded from expense analysis
 * Returns true for: credit card payments, ATM withdrawals, internal transfers,
 * account verification deposits, and cancelled transactions
 */
export function shouldExcludeTransaction(expense: Expense): boolean {
  const { category, description, notes, amount, type } = expense
  const text = `${description} ${notes || ""}`.toLowerCase()

  // 1. Credit card bill payments (avoid double-counting)
  if (category === "자동이체(기타)" || category === "자동이체") {
    const isCardPayment = CREDIT_CARD_COMPANIES.some(
      (card) => description.includes(card) || (notes && notes.includes(card))
    )
    if (isCardPayment) return true
  }

  // 2. ATM withdrawals (cash withdrawal is not spending)
  if (category === "카드출금") return true
  if (text.includes("atm") || text.includes("현금인출") || text.includes("출금")) {
    if (category !== "체크카드결제" && category !== "일시불") return true
  }

  // 3. Internal transfers between my own accounts
  const isInternalTransfer = MY_NAMES.some(
    (name) => description.includes(name) || (notes && notes.toLowerCase().includes(name.toLowerCase()))
  )
  if (isInternalTransfer && (category === "일반이체" || category === "자동이체(기타)")) {
    return true
  }

  // 4. Bank account verification deposits (1 KRW transfers)
  if (Math.abs(amount) === 1) return true
  if (text.includes("계좌개설") || text.includes("계좌확인") || text.includes("account verification")) {
    return true
  }

  // 5. Cancelled transactions
  if (type === ("취소" as typeof type)) return true
  if (text.includes("cancelled") || text.includes("취소") || text.includes("refund")) {
    // Only exclude if notes explicitly say cancelled, not partial matches
    if (notes && (notes.toLowerCase().includes("cancelled") || notes.includes("취소"))) {
      return true
    }
  }

  // 6. Loan payments (not spending, debt repayment)
  if (text.includes("대출") && text.includes("상환")) return true

  return false
}

// Parse CSV row handling quoted fields
function parseRow(row: string): string[] {
  const result: string[] = []
  let current = ""
  let inQuotes = false

  for (let i = 0; i < row.length; i++) {
    const char = row[i]
    if (char === '"') {
      inQuotes = !inQuotes
    } else if (char === "," && !inQuotes) {
      result.push(current.trim())
      current = ""
    } else {
      current += char
    }
  }
  result.push(current.trim())
  return result
}

// Parse date from various formats
function parseDate(dateStr: string): Date {
  // Supported formats:
  // - Dot-separated: "2025.12.27" or "2025.12.27 14:30:22"
  // - Dash-separated: "2025-01-15" or "2025-01-15 14:30:22"
  const datePart = dateStr.split(" ")[0]

  // Try dot-separated format first (e.g., "2025.12.27")
  if (datePart.includes(".")) {
    const parts = datePart.split(".")
    if (parts.length >= 3) {
      return new Date(parseInt(parts[0]), parseInt(parts[1]) - 1, parseInt(parts[2]))
    }
  }

  // Try dash-separated format (e.g., "2025-01-15")
  if (datePart.includes("-")) {
    const parts = datePart.split("-")
    if (parts.length >= 3) {
      return new Date(parseInt(parts[0]), parseInt(parts[1]) - 1, parseInt(parts[2]))
    }
  }

  // Fallback to native Date parsing
  return new Date(dateStr)
}

/**
 * Parse CSV content to expenses
 * CSV columns: source, date, type, amount, balance, category, description, memo, notes,
 *              card_number, merchant_id, business_number, include_in_calc, exclusion_reason
 *
 * Handles:
 * - BOM (Byte Order Mark) at start of file
 * - Windows line endings (CRLF)
 * - Backwards compatibility with CSVs without include_in_calc column
 */
export function parseCSV(content: string): Expense[] {
  // Strip BOM if present (UTF-8 BOM is \uFEFF)
  const cleanContent = content.replace(/^\uFEFF/, "")

  // Split lines and handle Windows line endings
  const lines = cleanContent
    .split("\n")
    .map((line) => line.replace(/\r$/, ""))
    .filter((line) => line.trim())

  if (lines.length < 2) return []

  // Parse header to check if include_in_calc column exists
  const headerValues = parseRow(lines[0])
  const includeInCalcIndex = headerValues.findIndex(
    (col) => col.toLowerCase().trim() === "include_in_calc"
  )
  const exclusionReasonIndex = headerValues.findIndex(
    (col) => col.toLowerCase().trim() === "exclusion_reason"
  )
  const hasIncludeColumn = includeInCalcIndex !== -1

  // Skip header row
  const dataLines = lines.slice(1)

  return dataLines
    .map((line, index) => {
      const values = parseRow(line)

      // Build expense object first (needed for shouldExcludeTransaction fallback)
      const expense: Expense = {
        id: `exp-${index}`,
        source: values[0] || "",
        date: parseDate(values[1] || ""),
        type: (values[2] as "입금" | "출금") || "출금",
        amount: parseFloat(values[3]) || 0,
        balance: values[4] ? parseFloat(values[4]) : undefined,
        category: values[5] || "",
        description: values[6] || "",
        memo: values[7] || undefined,
        notes: values[8] || undefined,
        card_number: values[9] || undefined,
        merchant_id: values[10] || undefined,
        business_number: values[11] || undefined,
        include_in_calc: true, // Will be set below
        exclusion_reason: undefined,
      }

      // Determine include_in_calc based on CSV column or fallback logic
      if (hasIncludeColumn && includeInCalcIndex !== -1) {
        // Get the raw value from CSV and normalize it
        const rawValue = values[includeInCalcIndex] || ""
        const includeInCalcStr = rawValue.trim().toUpperCase()

        // Only use CSV value if it's explicitly "TRUE" or "FALSE"
        // Empty/whitespace values fall back to shouldExcludeTransaction logic
        if (includeInCalcStr === "TRUE" || includeInCalcStr === "FALSE") {
          expense.include_in_calc = includeInCalcStr === "TRUE"
        } else {
          // Empty or invalid value - use fallback logic
          expense.include_in_calc = !shouldExcludeTransaction(expense)
        }

        // Get exclusion_reason if column exists
        if (exclusionReasonIndex !== -1) {
          const exclusionReasonStr = values[exclusionReasonIndex]?.trim() || undefined
          expense.exclusion_reason = exclusionReasonStr as ExclusionReason | undefined
        }
      } else {
        // Fallback: use shouldExcludeTransaction logic for old CSVs
        expense.include_in_calc = !shouldExcludeTransaction(expense)
      }

      return expense
    })
    .filter((exp) => exp.source && exp.source !== "SUMMARY" && exp.amount !== 0)
}

/**
 * Analyze expenses using CSV's include_in_calc column
 * This respects the pre-marked exclusions from the CSV file
 */
export function analyzeExpenses(expenses: Expense[]): ExpenseAnalysis {
  // Use include_in_calc from CSV - this is the source of truth
  const validExpenses = expenses.filter((exp) => exp.include_in_calc)

  // Separate bank vs card transactions
  const isBank = (e: Expense) => e.source.includes("카카오뱅크")
  const isCard = (e: Expense) => e.source.includes("카드") && !e.source.includes("카카오뱅크")

  // For TOTAL spending/income: Use bank transactions only (actual money flow)
  // Card payments are already included in bank withdrawals
  const bankExpenses = validExpenses.filter(isBank)
  const bankSpending = bankExpenses.filter((e) => e.type === "출금")
  const bankIncome = bankExpenses.filter((e) => e.type === "입금")

  const totalSpending = bankSpending.reduce((sum, e) => sum + Math.abs(e.amount), 0)
  const totalIncome = bankIncome.reduce((sum, e) => sum + Math.abs(e.amount), 0)

  // For CATEGORY breakdown: Use card transactions (detailed merchant info)
  // Cards have better merchant categorization than bank lump sums
  const cardSpending = validExpenses.filter((e) => isCard(e) && e.type === "출금")

  // Group by detected category (using card transactions for accuracy)
  const byCategory: Record<BenefitCategory, number> = {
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

  // Use card transactions for category breakdown (better merchant detail)
  const cardSpendingTotal = cardSpending.reduce((sum, e) => sum + Math.abs(e.amount), 0)
  cardSpending.forEach((exp) => {
    // Use shared category detection (checks CSV category first, then pattern matching)
    const cat = detectCategoryFromExpense(exp)
    byCategory[cat] += Math.abs(exp.amount)
  })

  // Categorize uncategorized into "all"
  byCategory.all = cardSpendingTotal - Object.entries(byCategory)
    .filter(([key]) => key !== "all")
    .reduce((sum, [, val]) => sum + val, 0)

  // Group by source (card transactions only for detail)
  const bySource: Record<string, number> = {}
  cardSpending.forEach((exp) => {
    const source = exp.source.replace(/\(.*\)/, "").trim()
    bySource[source] = (bySource[source] || 0) + Math.abs(exp.amount)
  })

  // Top merchants (from card transactions - better merchant names)
  const merchantMap: Record<string, { amount: number; count: number }> = {}
  cardSpending.forEach((exp) => {
    const name = exp.description.split(" ")[0]
    if (!merchantMap[name]) {
      merchantMap[name] = { amount: 0, count: 0 }
    }
    merchantMap[name].amount += Math.abs(exp.amount)
    merchantMap[name].count += 1
  })

  const byMerchant = Object.entries(merchantMap)
    .map(([name, data]) => ({ name, ...data }))
    .sort((a, b) => b.amount - a.amount)
    .slice(0, 20)

  // Date range - use ALL expenses for date range (not just valid ones)
  const allDates = expenses.map((e) => e.date.getTime())
  const dateRange = {
    start: new Date(Math.min(...allDates)),
    end: new Date(Math.max(...allDates)),
  }

  // Get current balance = SUM of last balance from EACH bank account
  // (사업자통장 + 개인통장)
  const bankAccounts = ["카카오뱅크(사업자통장)", "카카오뱅크(개인통장)"]
  let currentBalance = 0

  for (const account of bankAccounts) {
    const accountTxs = expenses
      .filter((e) => e.source === account && e.balance !== undefined)
      .sort((a, b) => b.date.getTime() - a.date.getTime())

    if (accountTxs.length > 0 && accountTxs[0].balance !== undefined) {
      currentBalance += accountTxs[0].balance
    }
  }

  return {
    total_spending: totalSpending,
    total_income: totalIncome,
    net: totalIncome - totalSpending,
    current_balance: currentBalance,
    by_category: byCategory,
    by_source: bySource,
    by_merchant: byMerchant,
    date_range: dateRange,
    transaction_count: validExpenses.length, // All included transactions from all sources
    card_spending_total: cardSpendingTotal, // Total from card transactions for category percentages
  }
}

/**
 * Convert analysis to spending patterns for card recommendation
 * Calculates MONTHLY AVERAGE spending per category based on the date range
 */
export function toSpendingPatterns(analysis: ExpenseAnalysis): SpendingPattern[] {
  // Calculate the number of months in the date range
  const startDate = analysis.date_range.start
  const endDate = analysis.date_range.end

  // Calculate months difference (minimum 1 month to avoid division by zero)
  const monthsDiff = Math.max(
    1,
    (endDate.getFullYear() - startDate.getFullYear()) * 12 +
      (endDate.getMonth() - startDate.getMonth()) +
      1 // Include both start and end months
  )

  return Object.entries(analysis.by_category)
    .filter(([cat, amount]) => cat !== "all" && amount > 0)
    .map(([category, totalAmount]) => ({
      category: category as BenefitCategory,
      // Convert total spending to monthly average
      amount: Math.round(totalAmount / monthsDiff),
      frequency: 1,
    }))
    .sort((a, b) => b.amount - a.amount)
}

/**
 * Get exclusion statistics from CSV's exclusion_reason column
 */
export function getExclusionStats(expenses: Expense[]): {
  total: number
  excluded: number
  included: number
  reasons: Record<string, number>
} {
  const reasons: Record<string, number> = {
    internal_transfer: 0,
    credit_card_payment: 0,
    loan_repayment: 0,
    atm_withdrawal: 0,
    cancelled: 0,
    verification: 0,
    loan_proceeds: 0,
  }

  let excluded = 0
  let included = 0

  expenses.forEach((exp) => {
    if (!exp.include_in_calc) {
      excluded++
      // Use exclusion_reason from CSV
      const reason = exp.exclusion_reason || "other"
      reasons[reason] = (reasons[reason] || 0) + 1
    } else {
      included++
    }
  })

  return { total: expenses.length, excluded, included, reasons }
}

/**
 * Load expenses from localStorage
 */
function loadExpensesFromStorage(): Expense[] {
  try {
    const stored = localStorage.getItem(EXPENSE_STORAGE_KEY)
    if (!stored) return []

    const parsed = JSON.parse(stored)
    // Restore Date objects from ISO strings
    return parsed.map((exp: Expense & { date: string }) => ({
      ...exp,
      date: new Date(exp.date),
    }))
  } catch {
    console.warn("Failed to load expenses from localStorage")
    return []
  }
}

/**
 * Save expenses to localStorage
 */
function saveExpensesToStorage(expenses: Expense[]): void {
  try {
    // Dates are automatically serialized to ISO strings by JSON.stringify
    localStorage.setItem(EXPENSE_STORAGE_KEY, JSON.stringify(expenses))
  } catch {
    console.warn("Failed to save expenses to localStorage")
  }
}

/**
 * Main hook for expense analysis
 */
export function useExpenseAnalysis() {
  // Initialize from localStorage
  const [expenses, setExpenses] = useState<Expense[]>(() => loadExpensesFromStorage())
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  // Save to localStorage whenever expenses change
  useEffect(() => {
    if (expenses.length > 0) {
      saveExpensesToStorage(expenses)
    }
  }, [expenses])

  const analysis = useMemo(() => {
    if (expenses.length === 0) return null
    return analyzeExpenses(expenses)
  }, [expenses])

  const spendingPatterns = useMemo(() => {
    if (!analysis) return []
    return toSpendingPatterns(analysis)
  }, [analysis])

  const exclusionStats = useMemo(() => {
    if (expenses.length === 0) return null
    return getExclusionStats(expenses)
  }, [expenses])

  const importCSV = useCallback(async (file: File) => {
    setIsLoading(true)
    setError(null)

    try {
      const content = await file.text()
      const parsed = parseCSV(content)

      if (parsed.length === 0) {
        throw new Error("CSV 파일에서 데이터를 찾을 수 없습니다")
      }

      setExpenses(parsed)
    } catch (err) {
      setError(err instanceof Error ? err.message : "CSV 파싱 오류")
    } finally {
      setIsLoading(false)
    }
  }, [])

  const clearExpenses = useCallback(() => {
    setExpenses([])
    setError(null)
    // Also clear localStorage
    localStorage.removeItem(EXPENSE_STORAGE_KEY)
  }, [])

  return {
    expenses,
    analysis,
    spendingPatterns,
    exclusionStats,
    isLoading,
    error,
    importCSV,
    clearExpenses,
  }
}
