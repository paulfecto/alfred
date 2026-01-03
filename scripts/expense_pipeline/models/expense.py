"""
Expense domain models.
Defines core data structures for expense tracking.
"""

from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class ExpenseSource(str, Enum):
    """Supported expense data sources."""
    SAMSUNG = "삼성카드"
    HYUNDAI = "현대카드"
    KAKAO_PERSONAL = "카카오뱅크(개인통장)"
    KAKAO_BUSINESS = "카카오뱅크(사업자통장)"


class ExclusionReason(str, Enum):
    """Reasons for excluding transactions from spending calculations."""
    INTERNAL_TRANSFER = "internal_transfer"
    CREDIT_CARD_PAYMENT = "credit_card_payment"
    LOAN_REPAYMENT = "loan_repayment"
    ATM_WITHDRAWAL = "atm_withdrawal"
    CANCELLED = "cancelled"
    VERIFICATION = "verification"
    LOAN_PROCEEDS = "loan_proceeds"


class BenefitCategory(str, Enum):
    """Spending categories for benefit matching."""
    ALL = "all"
    SHOPPING = "shopping"
    MART = "mart"
    CAFE = "cafe"
    RESTAURANT = "restaurant"
    DELIVERY = "delivery"
    OTT = "ott"
    SAAS = "saas"
    TELECOM = "telecom"
    TRANSPORT = "transport"
    GAS = "gas"
    TRAVEL = "travel"
    UTILITY = "utility"
    INSURANCE = "insurance"
    FITNESS = "fitness"
    GOVERNMENT = "government"
    MEDICAL = "medical"
    EDUCATION = "education"


class Expense(BaseModel):
    """Individual expense transaction."""

    source: str = Field(..., description="Data source (card/bank name)")
    date: datetime = Field(..., description="Transaction date and time")
    type: str = Field(..., description="Transaction type (입금/출금)")
    amount: int = Field(..., ge=0, description="Transaction amount in KRW")
    balance: Optional[int] = Field(None, description="Balance after transaction")
    category: str = Field(default="all", description="Spending category")
    description: str = Field(..., description="Merchant or transaction description")
    memo: str = Field(default="", description="User memo")
    notes: str = Field(default="", description="Additional notes (e.g., tx type)")
    card_number: str = Field(default="", description="Last 4 digits of card")
    merchant_id: str = Field(default="", description="Merchant identifier")
    business_number: str = Field(default="", description="Business registration number")
    include_in_calc: bool = Field(default=True, description="Include in spending calculation")
    exclusion_reason: Optional[str] = Field(None, description="Reason for exclusion")
    employee_card: bool = Field(default=False, description="Used by employee (business account)")

    class Config:
        json_encoders = {
            datetime: lambda v: v.strftime("%Y-%m-%d %H:%M:%S")
        }


class ExpenseAnalysis(BaseModel):
    """Analysis summary of expenses."""

    total_spending: int = Field(default=0, description="Total spending amount")
    total_income: int = Field(default=0, description="Total income amount")
    net: int = Field(default=0, description="Net amount (income - spending)")
    by_category: dict[str, int] = Field(default_factory=dict, description="Spending by category")
    by_source: dict[str, int] = Field(default_factory=dict, description="Spending by source")
    transaction_count: int = Field(default=0, description="Total transaction count")
    included_count: int = Field(default=0, description="Transactions included in calculation")
    excluded_count: int = Field(default=0, description="Transactions excluded from calculation")
    employee_card_count: int = Field(default=0, description="Employee card transactions")
    exclusion_breakdown: dict[str, int] = Field(default_factory=dict, description="Exclusion reasons breakdown")
    source_breakdown: dict[str, dict] = Field(default_factory=dict, description="Breakdown by source")
