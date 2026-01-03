/**
 * Alfred - TypeScript Type Definitions
 * Matching backend Pydantic models
 */

// Enums
export type CardType = "credit" | "debit"

export type RewardType = "discount" | "points" | "mileage" | "cashback" | "mixed"

export type BenefitCategory =
  | "all"
  | "shopping"     // 쇼핑
  | "mart"         // 마트/편의점
  | "cafe"         // 카페/베이커리
  | "restaurant"   // 외식
  | "delivery"     // 배달앱
  | "ott"          // OTT/스트리밍
  | "saas"         // SaaS/개발도구
  | "telecom"      // 통신
  | "transport"    // 대중교통
  | "gas"          // 주유
  | "travel"       // 여행
  | "medical"      // 의료
  | "education"    // 교육
  | "utility"      // 공과금
  | "insurance"    // 보험
  | "fitness"      // 헬스/운동
  | "government"   // 정부/세금

// Category label mapping for Korean UI
export const CATEGORY_LABELS: Record<BenefitCategory, string> = {
  all: "기타",  // Uncategorized spending
  shopping: "쇼핑",
  mart: "마트/편의점",
  cafe: "카페/베이커리",
  restaurant: "외식",
  delivery: "배달앱",
  ott: "OTT/스트리밍",
  saas: "SaaS/개발도구",
  telecom: "통신",
  transport: "대중교통",
  gas: "주유",
  travel: "여행",
  medical: "의료",
  education: "교육",
  utility: "공과금",
  insurance: "보험",
  fitness: "헬스/운동",
  government: "정부/세금",
}

// Card type labels
export const CARD_TYPE_LABELS: Record<CardType, string> = {
  credit: "신용카드",
  debit: "체크카드",
}

// Reward type labels
export const REWARD_TYPE_LABELS: Record<RewardType, string> = {
  discount: "할인",
  points: "포인트",
  mileage: "마일리지",
  cashback: "캐시백",
  mixed: "복합",
}

// Model interfaces
export interface Benefit {
  id: string
  name: string
  category: BenefitCategory
  discount_rate?: number
  discount_amount?: number
  max_discount?: number
  condition?: string
  merchants: string[]
}

export interface Card {
  id: string
  name: string
  issuer: string
  image_url?: string
  annual_fee: number
  annual_fee_foreign?: number
  spending_requirement: number
  card_type: CardType
  reward_type: RewardType
  benefits: Benefit[]
  cashback_amount?: number
  ranking?: number
  ranking_change: number
  previous_ranking?: number
  detail_url?: string
  created_at: string
  updated_at: string
}

export interface CardSummary {
  id: string
  name: string
  issuer: string
  image_url?: string
  annual_fee: number
  card_type: CardType
  reward_type: RewardType
  ranking?: number
  ranking_change: number
}

export interface SpendingPattern {
  category: BenefitCategory
  amount: number
  frequency: number
}

export interface UserProfile {
  monthly_income?: number
  spending_patterns: SpendingPattern[]
  preferred_card_type?: CardType
  max_annual_fee?: number
  preferred_issuers: string[]
}

export interface CardRecommendation {
  card: CardSummary
  score: number
  estimated_monthly_benefit: number
  matching_categories: BenefitCategory[]
  recommendation_reason: string
}

export interface CardComparison {
  cards: Card[]
  comparison_matrix: Record<string, unknown>
  winner_by_category: Record<string, string>
  overall_recommendation?: string
}

export interface RankingData {
  card_type: CardType
  period: string
  updated_at: string
  rankings: CardSummary[]
}

export interface CategoryRanking {
  category: BenefitCategory
  cards: CardSummary[]
  updated_at: string
}

// Request types
export interface CardListRequest {
  card_type?: CardType
  reward_type?: RewardType
  issuer?: string
  max_annual_fee?: number
  benefit_category?: BenefitCategory
  limit?: number
  offset?: number
  sort_by?: "ranking" | "annual_fee" | "name"
  sort_order?: "asc" | "desc"
}

export interface CompareRequest {
  card_ids: string[]
}

export interface RecommendRequest {
  user_profile: UserProfile
  limit?: number
}

// Response types
export interface ApiResponse<T = unknown> {
  success: boolean
  message: string
  data?: T
  timestamp: string
}

export interface ErrorResponse {
  success: false
  error: string
  detail?: string
  timestamp: string
}

export interface WebSocketMessage {
  type: "update" | "ranking_change" | "new_card"
  payload: Record<string, unknown>
  timestamp: string
}

// Expense types for CSV import
export type ExpenseSource = "삼성카드" | "현대카드" | "카카오뱅크(개인통장)" | "카카오뱅크(사업자통장)" | string

// Exclusion reason types for filtered transactions
export type ExclusionReason =
  | "internal_transfer"
  | "credit_card_payment"
  | "loan_repayment"
  | "atm_withdrawal"
  | "cancelled"
  | "verification"
  | "loan_proceeds"

export interface Expense {
  id: string
  source: ExpenseSource
  date: Date
  type: "입금" | "출금"
  amount: number
  balance?: number
  category: string
  description: string
  memo?: string
  notes?: string
  card_number?: string
  merchant_id?: string
  business_number?: string
  // CSV marking columns for calculation inclusion
  include_in_calc: boolean
  exclusion_reason?: ExclusionReason
}

export interface ExpenseAnalysis {
  total_spending: number
  total_income: number
  net: number
  current_balance?: number  // Actual balance from latest transaction
  by_category: Record<BenefitCategory, number>
  by_source: Record<string, number>
  by_merchant: { name: string; amount: number; count: number }[]
  date_range: { start: Date; end: Date }
  transaction_count: number
  card_spending_total: number  // Total from card transactions for category percentages
}

// Merchant to category mapping (legacy - prefer keyword-based detection)
export const MERCHANT_CATEGORY_MAP: Record<string, BenefitCategory> = {
  // Shopping
  "쿠팡": "shopping",
  "다이소": "shopping",
  "무신사": "shopping",
  "11번가": "shopping",
  "G마켓": "shopping",
  "옥션": "shopping",
  // Convenience/Mart
  "GS25": "mart",
  "CU": "mart",
  "세븐일레븐": "mart",
  "이마트": "mart",
  "하나로마트": "mart",
  "홈플러스": "mart",
  "롯데마트": "mart",
  // Cafe
  "스타벅스": "cafe",
  "투썸": "cafe",
  "뚜레쥬르": "cafe",
  "메가커피": "cafe",
  "이디야": "cafe",
  "할리스": "cafe",
  // Restaurant
  "맘스터치": "restaurant",
  "맥도날드": "restaurant",
  "버거킹": "restaurant",
  "롯데리아": "restaurant",
  "KFC": "restaurant",
  // Delivery
  "요기요": "delivery",
  "배달의민족": "delivery",
  "우아한형제들": "delivery",
  "쿠팡이츠": "delivery",
  // OTT/Streaming
  "넷플릭스": "ott",
  "Netflix": "ott",
  "Disney": "ott",
  "Spotify": "ott",
  "YouTube": "ott",
  "Apple": "ott",
  "SCRIBD": "ott",
  "왓챠": "ott",
  "웨이브": "ott",
  // SaaS/Developer Tools
  "Claude": "saas",
  "ChatGPT": "saas",
  "OPENAI": "saas",
  "Cursor": "saas",
  "Perplexity": "saas",
  "VERCEL": "saas",
  "NGROK": "saas",
  "GitHub": "saas",
  "Manus": "saas",
  "Notion": "saas",
  "Figma": "saas",
  // Telecom
  "KT": "telecom",
  "SKT": "telecom",
  "LG유플": "telecom",
  // Transport
  "카카오모빌리티": "transport",
  "택시": "transport",
  "공항": "transport",
  "지하철": "transport",
  "버스": "transport",
  // Gas
  "주유소": "gas",
  "GS칼텍스": "gas",
  "SK에너지": "gas",
  "S-OIL": "gas",
  "현대오일": "gas",
  // Travel
  "항공": "travel",
  "BOOKING": "travel",
  "호텔": "travel",
  "에어비앤비": "travel",
  "Airbnb": "travel",
  // Utility
  "한국전력": "utility",
  "가스비": "utility",
  "관리비": "utility",
  "수도": "utility",
  // Insurance
  "삼성화재": "insurance",
  "현대해상": "insurance",
  "DB손해보험": "insurance",
  "한화손해": "insurance",
  "보험": "insurance",
  // Fitness
  "CrossFit": "fitness",
  "크로스핏": "fitness",
  "헬스장": "fitness",
  "피트니스": "fitness",
  "gym": "fitness",
  // Government
  "국세청": "government",
  "세금": "government",
  "정부24": "government",
  "민원24": "government",
}

// Pagination types
export interface PaginatedResponse<T> {
  items: T[]
  total: number
  limit: number
  offset: number
  has_more: boolean
}

// Dashboard Statistics
export interface DashboardStats {
  total_cards: number
  credit_cards: number
  debit_cards: number
  issuers: number
  last_updated: string
}

// Category distribution
export interface CategoryDistribution {
  category: string
  count: number
}

// Issuer distribution
export interface IssuerDistribution {
  issuer: string
  count: number
}

// WebSocket message type (extended)
export type WebSocketMessageType =
  | "connected"
  | "data_update"
  | "ranking_change"
  | "new_card"
  | "heartbeat"
  | "ping"
  | "pong"
  | "update"
