"""
Unit tests for Pydantic models.
Tests model validation, serialization, and defaults.
"""

from datetime import datetime

import pytest
from pydantic import ValidationError

from models import (
    ApiResponse,
    Benefit,
    BenefitCategory,
    Card,
    CardListRequest,
    CardSummary,
    CardType,
    CompareRequest,
    ErrorResponse,
    RewardType,
    SpendingPattern,
    UserProfile,
    WebSocketMessage,
)


class TestCardType:
    """Tests for CardType enum."""

    def test_credit_value(self):
        assert CardType.CREDIT.value == "credit"

    def test_debit_value(self):
        assert CardType.DEBIT.value == "debit"

    def test_string_inheritance(self):
        assert isinstance(CardType.CREDIT, str)


class TestRewardType:
    """Tests for RewardType enum."""

    def test_all_values(self):
        expected = ["discount", "points", "mileage", "cashback", "mixed"]
        actual = [r.value for r in RewardType]
        assert actual == expected


class TestBenefitCategory:
    """Tests for BenefitCategory enum."""

    def test_category_count(self):
        # Verify all expected categories exist
        assert len(BenefitCategory) == 18

    def test_all_category_lowercase(self):
        for cat in BenefitCategory:
            assert cat.value.islower()


class TestBenefit:
    """Tests for Benefit model."""

    def test_create_minimal(self):
        benefit = Benefit(
            id="b1",
            name="테스트 혜택",
            category=BenefitCategory.SHOPPING,
        )
        assert benefit.id == "b1"
        assert benefit.name == "테스트 혜택"
        assert benefit.category == BenefitCategory.SHOPPING
        assert benefit.discount_rate is None
        assert benefit.merchants == []

    def test_create_full(self):
        benefit = Benefit(
            id="b2",
            name="쇼핑 할인",
            category=BenefitCategory.SHOPPING,
            discount_rate=5.0,
            discount_amount=1000,
            max_discount=50000,
            condition="월 30만원 이상 이용 시",
            merchants=["쿠팡", "11번가"],
        )
        assert benefit.discount_rate == 5.0
        assert benefit.max_discount == 50000
        assert len(benefit.merchants) == 2

    def test_missing_required_fields(self):
        with pytest.raises(ValidationError):
            Benefit(id="b1", name="테스트")  # missing category


class TestCard:
    """Tests for Card model."""

    def test_create_minimal(self):
        card = Card(
            id="c1",
            name="테스트 카드",
            issuer="신한카드",
            card_type=CardType.CREDIT,
        )
        assert card.id == "c1"
        assert card.annual_fee == 0
        assert card.benefits == []
        assert card.ranking_change == 0

    def test_create_full(self, card):
        """Test with fixture card."""
        assert card.id is not None
        assert card.name is not None
        assert card.issuer is not None
        assert card.card_type == CardType.CREDIT

    def test_default_timestamps(self):
        before = datetime.now()
        card = Card(
            id="c1",
            name="테스트 카드",
            issuer="신한카드",
            card_type=CardType.CREDIT,
        )
        after = datetime.now()
        assert before <= card.created_at <= after
        assert before <= card.updated_at <= after

    def test_json_serialization(self, card):
        json_data = card.model_dump(mode="json")
        assert isinstance(json_data["created_at"], str)
        assert isinstance(json_data["updated_at"], str)

    def test_benefits_list(self, card):
        assert isinstance(card.benefits, list)
        for benefit in card.benefits:
            assert isinstance(benefit, Benefit)


class TestCardSummary:
    """Tests for CardSummary model."""

    def test_create_from_card(self, card):
        summary = CardSummary(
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
        assert summary.id == card.id
        assert summary.name == card.name


class TestSpendingPattern:
    """Tests for SpendingPattern model."""

    def test_create_pattern(self):
        pattern = SpendingPattern(
            category=BenefitCategory.CAFE,
            amount=150000,
            frequency=30,
        )
        assert pattern.category == BenefitCategory.CAFE
        assert pattern.amount == 150000
        assert pattern.frequency == 30

    def test_default_frequency(self):
        pattern = SpendingPattern(
            category=BenefitCategory.SHOPPING,
            amount=500000,
        )
        assert pattern.frequency == 1


class TestUserProfile:
    """Tests for UserProfile model."""

    def test_create_empty(self):
        profile = UserProfile()
        assert profile.monthly_income is None
        assert profile.spending_patterns == []
        assert profile.preferred_issuers == []

    def test_create_full(self, user_profile):
        assert user_profile.monthly_income == 5000000
        assert len(user_profile.spending_patterns) == 4


class TestCardListRequest:
    """Tests for CardListRequest model."""

    def test_defaults(self):
        request = CardListRequest()
        assert request.limit == 20
        assert request.offset == 0
        assert request.sort_by == "ranking"
        assert request.sort_order == "asc"

    def test_limit_bounds(self):
        with pytest.raises(ValidationError):
            CardListRequest(limit=0)
        with pytest.raises(ValidationError):
            CardListRequest(limit=101)

    def test_offset_bounds(self):
        with pytest.raises(ValidationError):
            CardListRequest(offset=-1)


class TestCompareRequest:
    """Tests for CompareRequest model."""

    def test_min_cards(self):
        with pytest.raises(ValidationError):
            CompareRequest(card_ids=["c1"])  # needs at least 2

    def test_max_cards(self):
        with pytest.raises(ValidationError):
            CompareRequest(card_ids=["c1", "c2", "c3", "c4", "c5", "c6"])  # max 5

    def test_valid_request(self):
        request = CompareRequest(card_ids=["c1", "c2", "c3"])
        assert len(request.card_ids) == 3


class TestApiResponse:
    """Tests for ApiResponse model."""

    def test_default_success(self):
        response = ApiResponse()
        assert response.success is True
        assert response.message == "Success"

    def test_with_data(self):
        response = ApiResponse(data={"cards": []})
        assert response.data == {"cards": []}


class TestErrorResponse:
    """Tests for ErrorResponse model."""

    def test_create_error(self):
        error = ErrorResponse(error="Not Found", detail="Card not found")
        assert error.success is False
        assert error.error == "Not Found"
        assert error.detail == "Card not found"


class TestWebSocketMessage:
    """Tests for WebSocketMessage model."""

    def test_create_message(self):
        msg = WebSocketMessage(
            type="data_update",
            payload={"new_cards": 5},
        )
        assert msg.type == "data_update"
        assert msg.payload["new_cards"] == 5
        assert msg.timestamp is not None
