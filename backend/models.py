"""
Alfred - Data Models
Pydantic models for card data, benefits, and recommendations
"""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class CardType(str, Enum):
    """Card type enumeration"""

    CREDIT = "credit"
    DEBIT = "debit"


class RewardType(str, Enum):
    """Reward type enumeration"""

    DISCOUNT = "discount"
    POINTS = "points"
    MILEAGE = "mileage"
    CASHBACK = "cashback"
    MIXED = "mixed"


class BenefitCategory(str, Enum):
    """Benefit category enumeration matching Card Gorilla categories"""

    ALL = "all"
    SHOPPING = "shopping"  # 쇼핑
    MART = "mart"  # 마트/편의점
    CAFE = "cafe"  # 카페/베이커리
    RESTAURANT = "restaurant"  # 외식
    DELIVERY = "delivery"  # 배달앱
    OTT = "ott"  # OTT/스트리밍
    SAAS = "saas"  # SaaS/개발도구
    TELECOM = "telecom"  # 통신
    TRANSPORT = "transport"  # 대중교통
    GAS = "gas"  # 주유
    TRAVEL = "travel"  # 여행
    MEDICAL = "medical"  # 의료
    EDUCATION = "education"  # 교육
    UTILITY = "utility"  # 공과금
    INSURANCE = "insurance"  # 보험
    FITNESS = "fitness"  # 헬스/운동
    GOVERNMENT = "government"  # 정부/세금


class Benefit(BaseModel):
    """Individual benefit model"""

    id: str = Field(..., description="Unique benefit identifier")
    name: str = Field(..., description="Benefit name in Korean")
    category: BenefitCategory = Field(..., description="Benefit category")
    discount_rate: float | None = Field(None, description="Discount rate as percentage")
    discount_amount: int | None = Field(None, description="Fixed discount amount in KRW")
    max_discount: int | None = Field(None, description="Maximum monthly discount in KRW")
    condition: str | None = Field(None, description="Benefit condition description")
    merchants: list[str] = Field(default_factory=list, description="Applicable merchants")


class Card(BaseModel):
    """Credit/Debit card model"""

    id: str = Field(..., description="Unique card identifier from Card Gorilla")
    name: str = Field(..., description="Card name in Korean")
    issuer: str = Field(..., description="Card issuer (bank/company)")
    image_url: str | None = Field(None, description="Card image URL")
    annual_fee: int = Field(0, description="Annual fee in KRW")
    annual_fee_foreign: int | None = Field(None, description="Foreign brand annual fee")
    spending_requirement: int = Field(0, description="Monthly spending requirement in KRW")
    card_type: CardType = Field(..., description="Credit or Debit card")
    reward_type: RewardType = Field(RewardType.MIXED, description="Primary reward type")
    benefits: list[Benefit] = Field(default_factory=list, description="List of card benefits")
    cashback_amount: int | None = Field(None, description="Estimated monthly cashback")
    ranking: int | None = Field(None, description="Current ranking position")
    ranking_change: int = Field(0, description="Ranking change from previous period")
    previous_ranking: int | None = Field(None, description="Previous ranking position")
    detail_url: str | None = Field(None, description="Card detail page URL")
    score: int = Field(0, description="Popularity score from Card Gorilla")
    brand: str = Field("", description="Card brand (Visa, Mastercard, etc)")
    event_title: str = Field("", description="Current promotion/event title")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}


class CardSummary(BaseModel):
    """Lightweight card summary for listings"""

    id: str
    name: str
    issuer: str
    image_url: str | None
    annual_fee: int
    card_type: CardType
    reward_type: RewardType
    ranking: int | None
    ranking_change: int


class SpendingPattern(BaseModel):
    """User spending pattern for recommendations"""

    category: BenefitCategory = Field(..., description="Spending category")
    amount: int = Field(..., description="Monthly spending amount in KRW")
    frequency: int = Field(1, description="Monthly transaction frequency")


class UserProfile(BaseModel):
    """User profile for card recommendations"""

    monthly_income: int | None = Field(None, description="Monthly income in KRW")
    spending_patterns: list[SpendingPattern] = Field(
        default_factory=list, description="User's spending patterns by category"
    )
    preferred_card_type: CardType | None = Field(None, description="Preferred card type")
    max_annual_fee: int | None = Field(None, description="Maximum acceptable annual fee")
    preferred_issuers: list[str] = Field(default_factory=list, description="Preferred card issuers")


class CardRecommendation(BaseModel):
    """Card recommendation with score and reasoning"""

    card: CardSummary = Field(..., description="Recommended card")
    score: float = Field(..., description="Recommendation score (0-100)")
    estimated_monthly_benefit: int = Field(0, description="Estimated monthly benefit in KRW")
    matching_categories: list[BenefitCategory] = Field(
        default_factory=list, description="Categories matching user's spending"
    )
    recommendation_reason: str = Field(..., description="Reason for recommendation in Korean")


class CardComparison(BaseModel):
    """Card comparison result"""

    cards: list[Card] = Field(..., description="Cards being compared")
    comparison_matrix: dict = Field(default_factory=dict, description="Comparison data by category")
    winner_by_category: dict[str, str] = Field(
        default_factory=dict, description="Best card ID for each category"
    )
    overall_recommendation: str | None = Field(None, description="Overall recommended card ID")


class RankingData(BaseModel):
    """Ranking data with historical context"""

    card_type: CardType
    period: str = Field(..., description="Ranking period (weekly/monthly)")
    updated_at: datetime
    rankings: list[CardSummary]


class CategoryRanking(BaseModel):
    """Rankings by benefit category"""

    category: BenefitCategory
    cards: list[CardSummary]
    updated_at: datetime


# Request/Response Models


class CardListRequest(BaseModel):
    """Request model for card listing with filters"""

    card_type: CardType | None = None
    reward_type: RewardType | None = None
    issuer: str | None = None
    max_annual_fee: int | None = None
    benefit_category: BenefitCategory | None = None
    limit: int = Field(20, ge=1, le=100)
    offset: int = Field(0, ge=0)
    sort_by: str = Field("ranking", description="Sort field: ranking, annual_fee, name")
    sort_order: str = Field("asc", description="Sort order: asc, desc")


class CompareRequest(BaseModel):
    """Request model for card comparison"""

    card_ids: list[str] = Field(..., min_length=2, max_length=5, description="Card IDs to compare")


class RecommendRequest(BaseModel):
    """Request model for card recommendations"""

    user_profile: UserProfile
    limit: int = Field(5, ge=1, le=20)


class ApiResponse(BaseModel):
    """Standard API response wrapper"""

    success: bool = True
    message: str = "Success"
    data: dict | None = None
    timestamp: datetime = Field(default_factory=datetime.now)


class ErrorResponse(BaseModel):
    """Error response model"""

    success: bool = False
    error: str
    detail: str | None = None
    timestamp: datetime = Field(default_factory=datetime.now)


class WebSocketMessage(BaseModel):
    """WebSocket message model"""

    type: str = Field(..., description="Message type: update, ranking_change, new_card")
    payload: dict = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.now)
