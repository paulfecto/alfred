"""
Test fixtures for Alfred.
Sample data for unit and integration tests.
"""

from datetime import datetime

from models import (
    Benefit,
    BenefitCategory,
    Card,
    CardSummary,
    CardType,
    RewardType,
    SpendingPattern,
    UserProfile,
)


def sample_benefit(
    id: str = "benefit_001",
    name: str = "쇼핑 할인",
    category: BenefitCategory = BenefitCategory.SHOPPING,
    discount_rate: float = 5.0,
    max_discount: int = 50000,
) -> Benefit:
    """Create a sample benefit for testing."""
    return Benefit(
        id=id,
        name=name,
        category=category,
        discount_rate=discount_rate,
        max_discount=max_discount,
        merchants=["쿠팡", "11번가", "G마켓"],
    )


def sample_card(
    id: str = "card_001",
    name: str = "테스트 카드",
    issuer: str = "신한카드",
    card_type: CardType = CardType.CREDIT,
    reward_type: RewardType = RewardType.CASHBACK,
    annual_fee: int = 15000,
    ranking: int = 1,
    with_benefits: bool = True,
) -> Card:
    """Create a sample card for testing."""
    benefits = []
    if with_benefits:
        benefits = [
            sample_benefit("b1", "쇼핑 할인", BenefitCategory.SHOPPING, 5.0, 50000),
            sample_benefit("b2", "카페 할인", BenefitCategory.CAFE, 10.0, 10000),
            sample_benefit("b3", "주유 할인", BenefitCategory.GAS, 7.0, 30000),
        ]

    return Card(
        id=id,
        name=name,
        issuer=issuer,
        image_url=f"https://example.com/cards/{id}.png",
        annual_fee=annual_fee,
        spending_requirement=300000,
        card_type=card_type,
        reward_type=reward_type,
        benefits=benefits,
        cashback_amount=25000,
        ranking=ranking,
        ranking_change=0,
        detail_url=f"https://cardgorilla.com/cards/{id}",
        score=1000,
        brand="Visa",
        event_title="신규 가입 이벤트",
        created_at=datetime.now(),
        updated_at=datetime.now(),
    )


def sample_cards(count: int = 5, card_type: CardType = CardType.CREDIT) -> list[Card]:
    """Create multiple sample cards for testing."""
    issuers = ["신한카드", "삼성카드", "현대카드", "KB국민카드", "하나카드"]
    reward_types = [
        RewardType.CASHBACK,
        RewardType.POINTS,
        RewardType.DISCOUNT,
        RewardType.MILEAGE,
        RewardType.MIXED,
    ]

    cards = []
    for i in range(count):
        cards.append(
            sample_card(
                id=f"card_{i:03d}",
                name=f"테스트 카드 {i + 1}",
                issuer=issuers[i % len(issuers)],
                card_type=card_type,
                reward_type=reward_types[i % len(reward_types)],
                annual_fee=10000 + (i * 5000),
                ranking=i + 1,
            )
        )
    return cards


def sample_card_summary(card: Card) -> CardSummary:
    """Create a CardSummary from a Card."""
    return CardSummary(
        id=card.id,
        name=card.name,
        issuer=card.issuer,
        image_url=card.image_url,
        annual_fee=card.annual_fee,
        card_type=card.card_type,
        reward_type=card.reward_type,
        ranking=card.ranking,
        ranking_change=card.ranking_change,
    )


def sample_user_profile(
    monthly_income: int = 5000000,
    max_annual_fee: int = 30000,
) -> UserProfile:
    """Create a sample user profile for recommendation testing."""
    return UserProfile(
        monthly_income=monthly_income,
        spending_patterns=[
            SpendingPattern(
                category=BenefitCategory.SHOPPING,
                amount=500000,
                frequency=10,
            ),
            SpendingPattern(
                category=BenefitCategory.CAFE,
                amount=150000,
                frequency=30,
            ),
            SpendingPattern(
                category=BenefitCategory.RESTAURANT,
                amount=300000,
                frequency=15,
            ),
            SpendingPattern(
                category=BenefitCategory.GAS,
                amount=200000,
                frequency=4,
            ),
        ],
        preferred_card_type=CardType.CREDIT,
        max_annual_fee=max_annual_fee,
        preferred_issuers=["신한카드", "삼성카드"],
    )


# Pre-built fixtures for common test scenarios
FIXTURES = {
    "empty_card": sample_card(with_benefits=False),
    "premium_card": sample_card(
        id="premium_001",
        name="프리미엄 카드",
        annual_fee=100000,
        ranking=1,
    ),
    "budget_card": sample_card(
        id="budget_001",
        name="알뜰 카드",
        annual_fee=0,
        ranking=10,
    ),
    "debit_card": sample_card(
        id="debit_001",
        name="체크카드",
        card_type=CardType.DEBIT,
        annual_fee=0,
    ),
}
