"""
Unit tests for Expense Pipeline models.
Tests model validation, serialization, and defaults.
"""

import pytest
from datetime import datetime
from pydantic import ValidationError

from expense_pipeline.models.expense import (
    Expense,
    ExpenseAnalysis,
    ExpenseSource,
    ExclusionReason,
    BenefitCategory,
)


@pytest.mark.unit
class TestExpenseSource:
    """Tests for ExpenseSource enum."""

    def test_samsung_value(self):
        assert ExpenseSource.SAMSUNG.value == "삼성카드"

    def test_hyundai_value(self):
        assert ExpenseSource.HYUNDAI.value == "현대카드"

    def test_kakao_personal_value(self):
        assert ExpenseSource.KAKAO_PERSONAL.value == "카카오뱅크(개인통장)"

    def test_kakao_business_value(self):
        assert ExpenseSource.KAKAO_BUSINESS.value == "카카오뱅크(사업자통장)"


@pytest.mark.unit
class TestExclusionReason:
    """Tests for ExclusionReason enum."""

    def test_all_reasons_exist(self):
        expected_reasons = [
            "internal_transfer",
            "credit_card_payment",
            "loan_repayment",
            "atm_withdrawal",
            "cancelled",
            "verification",
            "loan_proceeds",
        ]
        actual = [r.value for r in ExclusionReason]
        for reason in expected_reasons:
            assert reason in actual


@pytest.mark.unit
class TestBenefitCategory:
    """Tests for BenefitCategory enum."""

    def test_category_count(self):
        assert len(BenefitCategory) == 18

    def test_all_category_lowercase(self):
        for cat in BenefitCategory:
            assert cat.value.islower()

    def test_common_categories_exist(self):
        categories = [c.value for c in BenefitCategory]
        assert "shopping" in categories
        assert "cafe" in categories
        assert "restaurant" in categories
        assert "transport" in categories


@pytest.mark.unit
class TestExpense:
    """Tests for Expense model."""

    def test_create_minimal(self):
        expense = Expense(
            source="삼성카드",
            date=datetime.now(),
            type="출금",
            amount=10000,
            description="테스트 거래",
        )
        assert expense.source == "삼성카드"
        assert expense.amount == 10000
        assert expense.include_in_calc is True
        assert expense.employee_card is False

    def test_create_full(self, expense):
        assert expense.source is not None
        assert expense.date is not None
        assert expense.amount >= 0
        assert expense.description is not None

    def test_amount_must_be_non_negative(self):
        with pytest.raises(ValidationError):
            Expense(
                source="삼성카드",
                date=datetime.now(),
                type="출금",
                amount=-10000,  # Invalid negative
                description="테스트",
            )

    def test_default_values(self):
        expense = Expense(
            source="삼성카드",
            date=datetime.now(),
            type="출금",
            amount=10000,
            description="테스트",
        )
        assert expense.category == "all"
        assert expense.memo == ""
        assert expense.notes == ""
        assert expense.card_number == ""
        assert expense.include_in_calc is True
        assert expense.exclusion_reason is None

    def test_exclusion_fields(self):
        expense = Expense(
            source="삼성카드",
            date=datetime.now(),
            type="출금",
            amount=10000,
            description="계좌이체",
            include_in_calc=False,
            exclusion_reason="internal_transfer",
        )
        assert expense.include_in_calc is False
        assert expense.exclusion_reason == "internal_transfer"

    def test_employee_card_field(self):
        expense = Expense(
            source="카카오뱅크(사업자통장)",
            date=datetime.now(),
            type="출금",
            amount=50000,
            description="직원 법인카드",
            employee_card=True,
        )
        assert expense.employee_card is True

    def test_json_serialization(self, expense):
        json_data = expense.model_dump(mode="json")
        assert isinstance(json_data["date"], str)
        assert isinstance(json_data["amount"], int)
        assert isinstance(json_data["include_in_calc"], bool)


@pytest.mark.unit
class TestExpenseAnalysis:
    """Tests for ExpenseAnalysis model."""

    def test_create_empty(self):
        analysis = ExpenseAnalysis()
        assert analysis.total_spending == 0
        assert analysis.total_income == 0
        assert analysis.net == 0
        assert analysis.by_category == {}
        assert analysis.by_source == {}
        assert analysis.transaction_count == 0

    def test_create_with_data(self):
        analysis = ExpenseAnalysis(
            total_spending=1000000,
            total_income=2000000,
            net=1000000,
            transaction_count=50,
            included_count=45,
            excluded_count=5,
            by_category={"cafe": 100000, "shopping": 200000},
            by_source={"삼성카드": 500000, "현대카드": 500000},
        )
        assert analysis.total_spending == 1000000
        assert analysis.transaction_count == 50
        assert analysis.included_count == 45

    def test_exclusion_breakdown(self):
        analysis = ExpenseAnalysis(
            excluded_count=5,
            exclusion_breakdown={
                "internal_transfer": 3,
                "credit_card_payment": 2,
            },
        )
        assert sum(analysis.exclusion_breakdown.values()) == 5

    def test_source_breakdown(self):
        analysis = ExpenseAnalysis(
            source_breakdown={
                "삼성카드": {
                    "total": 100,
                    "included": 90,
                    "excluded": 10,
                    "amount": 5000000,
                },
            },
        )
        assert analysis.source_breakdown["삼성카드"]["total"] == 100
