"""
Test fixtures for Expense Pipeline.
Sample data for unit and integration tests.
"""

from datetime import datetime
from typing import List, Optional

from expense_pipeline.models.expense import (
    Expense,
    ExpenseSource,
    ExclusionReason,
    BenefitCategory,
)


def sample_expense(
    source: str = "삼성카드",
    date: Optional[datetime] = None,
    type_: str = "출금",
    amount: int = 50000,
    description: str = "스타벅스 역삼점",
    include_in_calc: bool = True,
    exclusion_reason: Optional[str] = None,
    employee_card: bool = False,
    category: str = "cafe",
) -> Expense:
    """Create a sample expense for testing."""
    return Expense(
        source=source,
        date=date or datetime.now(),
        type=type_,
        amount=amount,
        balance=1000000,
        category=category,
        description=description,
        memo="",
        notes="",
        card_number="1234",
        merchant_id="",
        business_number="",
        include_in_calc=include_in_calc,
        exclusion_reason=exclusion_reason,
        employee_card=employee_card,
    )


def sample_expenses(count: int = 10, source: str = "삼성카드") -> List[Expense]:
    """Create multiple sample expenses for testing."""
    descriptions = [
        ("스타벅스 역삼점", "cafe"),
        ("이마트 서초점", "mart"),
        ("쿠팡", "shopping"),
        ("배달의민족", "delivery"),
        ("넷플릭스", "ott"),
        ("SK텔레콤", "telecom"),
        ("GS칼텍스", "gas"),
        ("도미노피자", "restaurant"),
        ("AWS", "saas"),
        ("지하철", "transport"),
    ]

    expenses = []
    for i in range(count):
        desc, category = descriptions[i % len(descriptions)]
        expenses.append(
            sample_expense(
                source=source,
                date=datetime(2024, 12, 1, 10, 0, 0),
                description=desc,
                amount=10000 + (i * 5000),
                category=category,
            )
        )
    return expenses


def sample_samsung_row() -> dict:
    """Sample row from Samsung Card Excel export."""
    return {
        "거래일시": "2024-12-01 10:30:00",
        "카드번호": "**** **** **** 1234",
        "이용금액": 25000,
        "가맹점명": "스타벅스 역삼역점",
        "가맹점번호": "123456789",
        "할부개월": "일시불",
        "결제상태": "정상",
    }


def sample_hyundai_row() -> dict:
    """Sample row from Hyundai Card Excel export."""
    return {
        "이용일자": "2024-12-01",
        "이용시각": "10:30",
        "카드번호": "1234-****-****-5678",
        "이용금액": 35000,
        "가맹점명": "이마트 서초점",
        "업종": "대형마트",
        "할부": "일시불",
    }


def sample_kakao_row() -> dict:
    """Sample row from Kakao Bank Excel export."""
    return {
        "거래일자": "2024-12-01",
        "거래시간": "10:30:00",
        "적요": "스타벅스 역삼점",
        "입금": 0,
        "출금": 15000,
        "잔액": 1000000,
        "거래구분": "체크카드",
        "거래점": "스타벅스",
    }


# Exclusion test cases
EXCLUSION_TEST_CASES = [
    # Internal transfers
    {
        "description": "폴에게 이체",
        "expected_exclude": True,
        "expected_reason": "internal_transfer",
    },
    {
        "description": "계좌이체",
        "expected_exclude": True,
        "expected_reason": "internal_transfer",
    },
    # Credit card payments
    {
        "description": "삼성카드 결제",
        "expected_exclude": True,
        "expected_reason": "credit_card_payment",
    },
    {
        "description": "현대카드 자동이체",
        "expected_exclude": True,
        "expected_reason": "credit_card_payment",
    },
    # Normal transactions
    {
        "description": "스타벅스 역삼점",
        "expected_exclude": False,
        "expected_reason": None,
    },
    {
        "description": "쿠팡",
        "expected_exclude": False,
        "expected_reason": None,
    },
]


# Category detection test cases
CATEGORY_TEST_CASES = [
    # Cafes
    {"description": "스타벅스", "expected_category": "cafe"},
    {"description": "투썸플레이스", "expected_category": "cafe"},
    {"description": "메가커피", "expected_category": "cafe"},
    # Marts
    {"description": "이마트", "expected_category": "mart"},
    {"description": "GS25", "expected_category": "mart"},
    {"description": "CU편의점", "expected_category": "mart"},
    # Delivery
    {"description": "배달의민족", "expected_category": "delivery"},
    {"description": "쿠팡이츠", "expected_category": "delivery"},
    {"description": "요기요", "expected_category": "delivery"},
    # OTT
    {"description": "넷플릭스", "expected_category": "ott"},
    {"description": "유튜브프리미엄", "expected_category": "ott"},
    {"description": "웨이브", "expected_category": "ott"},
    # Transport
    {"description": "지하철", "expected_category": "transport"},
    {"description": "KTX", "expected_category": "transport"},
    {"description": "버스", "expected_category": "transport"},
    # Gas
    {"description": "GS칼텍스", "expected_category": "gas"},
    {"description": "SK에너지", "expected_category": "gas"},
    {"description": "현대오일뱅크", "expected_category": "gas"},
]


# Employee card detection test cases
EMPLOYEE_CARD_TEST_CASES = [
    # Business account cards
    {"description": "PAUL(E)", "expected_employee": True},
    {"description": "김철수(E)", "expected_employee": True},
    # Personal cards
    {"description": "본인카드", "expected_employee": False},
    {"description": "스타벅스", "expected_employee": False},
]
