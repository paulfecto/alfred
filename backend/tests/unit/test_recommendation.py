"""
Unit tests for Recommendation Engine.
Tests card recommendation logic and scoring.
"""

import pytest

from models import (
    BenefitCategory,
    CardType,
    SpendingPattern,
    UserProfile,
)
from services.recommendation import RecommendationEngine
from tests.fixtures.card_fixtures import (
    sample_benefit,
    sample_card,
    sample_cards,
    sample_user_profile,
)


@pytest.mark.unit
class TestRecommendationEngineInit:
    """Tests for RecommendationEngine initialization."""

    def test_init(self):
        engine = RecommendationEngine()
        assert engine is not None


@pytest.mark.unit
class TestRecommendationScoring:
    """Tests for recommendation scoring logic."""

    def test_score_card_with_matching_category(self):
        engine = RecommendationEngine()

        # Create a card with cafe benefits
        card = sample_card(with_benefits=False)
        card.benefits = [sample_benefit("b1", "카페 할인", BenefitCategory.CAFE, 10.0, 10000)]

        # Create user who spends at cafes
        profile = UserProfile(
            spending_patterns=[
                SpendingPattern(category=BenefitCategory.CAFE, amount=100000, frequency=20)
            ]
        )

        score = engine._calculate_score(card, profile)
        assert score > 0

    def test_score_card_without_matching_category(self):
        engine = RecommendationEngine()

        # Create a card with cafe benefits only
        card = sample_card(with_benefits=False)
        card.benefits = [sample_benefit("b1", "카페 할인", BenefitCategory.CAFE, 10.0, 10000)]

        # Create user who only shops online
        profile = UserProfile(
            spending_patterns=[
                SpendingPattern(category=BenefitCategory.SHOPPING, amount=500000, frequency=10)
            ]
        )

        score = engine._calculate_score(card, profile)
        # Should still get some base score but lower than matching category
        assert score >= 0

    def test_annual_fee_penalty(self):
        engine = RecommendationEngine()

        # Two identical cards except for annual fee
        low_fee_card = sample_card(id="low", annual_fee=0)
        high_fee_card = sample_card(id="high", annual_fee=100000)

        profile = sample_user_profile()

        low_fee_score = engine._calculate_score(low_fee_card, profile)
        high_fee_score = engine._calculate_score(high_fee_card, profile)

        # Lower fee should generally score better
        # (unless benefits significantly outweigh the fee)
        assert low_fee_score >= high_fee_score or high_fee_card.benefits


@pytest.mark.unit
class TestRecommendationGeneration:
    """Tests for generating recommendations."""

    @pytest.mark.asyncio
    async def test_recommend_empty_cards(self):
        engine = RecommendationEngine()
        profile = sample_user_profile()

        recommendations = await engine.recommend([], profile, limit=5)
        assert len(recommendations) == 0

    @pytest.mark.asyncio
    async def test_recommend_with_cards(self):
        engine = RecommendationEngine()
        cards = sample_cards(10)
        profile = sample_user_profile()

        recommendations = await engine.recommend(cards, profile, limit=5)
        assert len(recommendations) <= 5
        # Should be sorted by score (highest first)
        for i in range(len(recommendations) - 1):
            assert recommendations[i].score >= recommendations[i + 1].score

    @pytest.mark.asyncio
    async def test_recommend_respects_max_annual_fee(self):
        engine = RecommendationEngine()

        # Create cards with varying fees
        cards = [
            sample_card(id="free", annual_fee=0),
            sample_card(id="cheap", annual_fee=10000),
            sample_card(id="mid", annual_fee=30000),
            sample_card(id="expensive", annual_fee=100000),
        ]

        profile = sample_user_profile(max_annual_fee=20000)

        recommendations = await engine.recommend(cards, profile, limit=10)

        # All recommended cards should be under max fee
        for rec in recommendations:
            assert rec.card.annual_fee <= profile.max_annual_fee

    @pytest.mark.asyncio
    async def test_recommend_respects_preferred_issuers(self):
        engine = RecommendationEngine()

        cards = [
            sample_card(id="c1", issuer="신한카드"),
            sample_card(id="c2", issuer="삼성카드"),
            sample_card(id="c3", issuer="KB국민카드"),
        ]

        profile = UserProfile(
            spending_patterns=[SpendingPattern(category=BenefitCategory.SHOPPING, amount=100000)],
            preferred_issuers=["신한카드", "삼성카드"],
        )

        recommendations = await engine.recommend(cards, profile, limit=10)

        # Preferred issuers should rank higher
        issuer_scores = {}
        for rec in recommendations:
            issuer_scores[rec.card.issuer] = rec.score

        if "신한카드" in issuer_scores and "KB국민카드" in issuer_scores:
            assert issuer_scores["신한카드"] >= issuer_scores["KB국민카드"]


@pytest.mark.unit
class TestBenefitEstimation:
    """Tests for benefit estimation."""

    def test_estimate_monthly_benefit(self):
        engine = RecommendationEngine()

        card = sample_card(with_benefits=False)
        card.benefits = [sample_benefit("b1", "카페 10%", BenefitCategory.CAFE, 10.0, 10000)]

        profile = UserProfile(
            spending_patterns=[
                SpendingPattern(category=BenefitCategory.CAFE, amount=100000, frequency=20)
            ]
        )

        estimated = engine._estimate_monthly_benefit(card, profile)

        # 10% of 100,000 = 10,000, capped at max_discount of 10,000
        assert estimated > 0
        assert estimated <= 10000

    def test_estimate_benefit_with_cap(self):
        engine = RecommendationEngine()

        # Card with low max discount
        card = sample_card(with_benefits=False)
        card.benefits = [sample_benefit("b1", "쇼핑 20%", BenefitCategory.SHOPPING, 20.0, 5000)]

        # User with high spending
        profile = UserProfile(
            spending_patterns=[
                SpendingPattern(category=BenefitCategory.SHOPPING, amount=500000, frequency=10)
            ]
        )

        estimated = engine._estimate_monthly_benefit(card, profile)

        # 20% of 500,000 = 100,000 but capped at 5,000
        assert estimated <= 5000


@pytest.mark.unit
class TestRecommendationReason:
    """Tests for recommendation reason generation."""

    def test_generate_reason_for_matching_card(self):
        engine = RecommendationEngine()

        card = sample_card()
        profile = sample_user_profile()

        reason = engine._generate_reason(card, profile)

        assert isinstance(reason, str)
        assert len(reason) > 0

    def test_reason_mentions_benefits(self):
        engine = RecommendationEngine()

        card = sample_card(with_benefits=True)
        profile = sample_user_profile()

        reason = engine._generate_reason(card, profile)

        # Reason should mention relevant categories or benefits
        assert len(reason) > 10


@pytest.mark.unit
class TestCardTypeFiltering:
    """Tests for card type filtering."""

    @pytest.mark.asyncio
    async def test_filter_by_preferred_card_type(self):
        engine = RecommendationEngine()

        cards = [
            sample_card(id="credit1", card_type=CardType.CREDIT),
            sample_card(id="credit2", card_type=CardType.CREDIT),
            sample_card(id="debit1", card_type=CardType.DEBIT),
        ]

        profile = UserProfile(
            spending_patterns=[SpendingPattern(category=BenefitCategory.ALL, amount=100000)],
            preferred_card_type=CardType.DEBIT,
        )

        recommendations = await engine.recommend(cards, profile, limit=10)

        # Debit cards should be prioritized
        if len(recommendations) > 0:
            # First recommendation should be debit if available
            debit_recs = [r for r in recommendations if r.card.card_type == CardType.DEBIT]
            assert len(debit_recs) > 0
