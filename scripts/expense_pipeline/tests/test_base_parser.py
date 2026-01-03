"""
Tests for the BaseParser class and exception classes.
"""

import pytest
from pathlib import Path
from datetime import datetime
from unittest.mock import MagicMock, patch

from expense_pipeline.services.parsers.base import (
    BaseParser,
    ParseResult,
    ParserError,
    FileValidationError,
    DecryptionError,
    ParseError,
)
from expense_pipeline.models.expense import Expense


class ConcreteParser(BaseParser):
    """Concrete implementation of BaseParser for testing."""

    SOURCE_NAME = "TestParser"
    REQUIRES_PASSWORD = False

    def parse(self, file_path: Path) -> list[Expense]:
        self.validate_file(file_path)
        wb = self._load_workbook(file_path)
        # Simple implementation for testing
        self._transactions = []
        return self._transactions

    def _load_workbook(self, file_path: Path):
        import openpyxl
        return openpyxl.load_workbook(file_path, data_only=True)


class PasswordRequiredParser(BaseParser):
    """Parser that requires password for testing."""

    SOURCE_NAME = "PasswordParser"
    REQUIRES_PASSWORD = True

    def parse(self, file_path: Path) -> list[Expense]:
        self.validate_file(file_path)
        return []

    def _load_workbook(self, file_path: Path):
        if not self.password:
            raise ValueError("Password required")
        import openpyxl
        return openpyxl.load_workbook(file_path, data_only=True)


class TestParserExceptions:
    """Tests for parser exception classes."""

    def test_parser_error_basic(self):
        """Test basic ParserError creation."""
        error = ParserError("Test error")
        assert str(error) == "Test error"
        assert error.source == ""
        assert error.file_path is None

    def test_parser_error_with_context(self):
        """Test ParserError with full context."""
        path = Path("/test/file.xlsx")
        error = ParserError("Test error", source="TestSource", file_path=path)
        assert error.source == "TestSource"
        assert error.file_path == path

    def test_file_validation_error(self):
        """Test FileValidationError is a ParserError."""
        error = FileValidationError("File not found")
        assert isinstance(error, ParserError)

    def test_decryption_error(self):
        """Test DecryptionError is a ParserError."""
        error = DecryptionError("Decryption failed")
        assert isinstance(error, ParserError)

    def test_parse_error_with_row_info(self):
        """Test ParseError with row information."""
        error = ParseError(
            "Invalid data",
            source="Test",
            row_number=10,
            row_data=("val1", "val2", "val3"),
        )
        assert error.row_number == 10
        assert error.row_data == ("val1", "val2", "val3")


class TestParseResult:
    """Tests for ParseResult dataclass."""

    def test_empty_result(self):
        """Test empty ParseResult."""
        result = ParseResult()
        assert result.success is True
        assert result.total_transactions == 0
        assert result.included_count == 0
        assert result.excluded_count == 0
        assert result.employee_card_count == 0

    def test_result_with_transactions(self):
        """Test ParseResult with transactions."""
        expenses = [
            Expense(
                source="Test",
                date=datetime(2025, 1, 1),
                type="출금",
                amount=1000,
                description="Test",
                include_in_calc=True,
            ),
            Expense(
                source="Test",
                date=datetime(2025, 1, 2),
                type="출금",
                amount=2000,
                description="Test2",
                include_in_calc=False,
                exclusion_reason="cancelled",
            ),
            Expense(
                source="Test",
                date=datetime(2025, 1, 3),
                type="출금",
                amount=3000,
                description="Test3",
                include_in_calc=True,
                employee_card=True,
            ),
        ]
        result = ParseResult(transactions=expenses)

        assert result.total_transactions == 3
        assert result.included_count == 2
        assert result.excluded_count == 1
        assert result.employee_card_count == 1

    def test_result_with_errors(self):
        """Test ParseResult with errors."""
        result = ParseResult(
            success=False,
            errors=["Error 1", "Error 2"],
            warnings=["Warning 1"],
            rows_processed=10,
            rows_skipped=2,
            rows_failed=3,
        )

        assert result.success is False
        assert len(result.errors) == 2
        assert len(result.warnings) == 1
        assert result.rows_processed == 10
        assert result.rows_skipped == 2
        assert result.rows_failed == 3


class TestBaseParser:
    """Tests for BaseParser class."""

    def test_initialization_without_password(self):
        """Test parser initialization without password."""
        parser = ConcreteParser()
        assert parser.password is None
        assert parser.SOURCE_NAME == "TestParser"
        assert parser.transactions == []

    def test_initialization_with_password(self):
        """Test parser initialization with password."""
        parser = ConcreteParser(password="secret")
        assert parser.password == "secret"

    def test_validate_file_not_found(self, nonexistent_file):
        """Test validation fails for nonexistent file."""
        parser = ConcreteParser()
        with pytest.raises(FileValidationError) as exc_info:
            parser.validate_file(nonexistent_file)
        assert "not found" in str(exc_info.value).lower()

    def test_validate_file_invalid_extension(self, invalid_extension_file):
        """Test validation fails for invalid extension."""
        parser = ConcreteParser()
        with pytest.raises(FileValidationError) as exc_info:
            parser.validate_file(invalid_extension_file)
        assert "extension" in str(exc_info.value).lower()

    def test_validate_file_password_required(self, sample_samsung_file):
        """Test validation fails when password required but not provided."""
        parser = PasswordRequiredParser()
        with pytest.raises(FileValidationError) as exc_info:
            parser.validate_file(sample_samsung_file)
        assert "password required" in str(exc_info.value).lower()

    def test_validate_file_password_provided(self, sample_samsung_file):
        """Test validation passes when password is provided."""
        parser = PasswordRequiredParser(password="test123")
        # Should not raise
        parser.validate_file(sample_samsung_file)

    def test_parse_safe_success(self, sample_samsung_file):
        """Test parse_safe returns ParseResult on success."""
        parser = ConcreteParser()
        result = parser.parse_safe(sample_samsung_file)

        assert isinstance(result, ParseResult)
        assert result.success is True
        assert len(result.errors) == 0

    def test_parse_safe_file_not_found(self, nonexistent_file):
        """Test parse_safe handles file not found gracefully."""
        parser = ConcreteParser()
        result = parser.parse_safe(nonexistent_file)

        assert result.success is False
        assert len(result.errors) > 0
        assert "not found" in result.errors[0].lower()

    def test_create_expense(self):
        """Test _create_expense creates valid Expense objects."""
        parser = ConcreteParser()
        expense = parser._create_expense(
            date=datetime(2025, 1, 15, 10, 30),
            amount=5000,
            description="Test Merchant",
            tx_type="출금",
            balance=100000,
            memo="Test memo",
            notes="Test notes",
            card_number="1234",
        )

        assert expense is not None
        assert expense.source == "TestParser"
        assert expense.date == datetime(2025, 1, 15, 10, 30)
        assert expense.amount == 5000
        assert expense.description == "Test Merchant"
        assert expense.type == "출금"
        assert expense.balance == 100000
        assert expense.memo == "Test memo"
        assert expense.notes == "Test notes"
        assert expense.card_number == "1234"

    def test_create_expense_cancelled(self):
        """Test _create_expense handles cancelled transactions."""
        parser = ConcreteParser()
        expense = parser._create_expense(
            date=datetime(2025, 1, 15),
            amount=5000,
            description="Test",
            is_cancelled=True,
        )

        assert expense.include_in_calc is False
        assert expense.exclusion_reason == "cancelled"

    def test_create_expense_with_exclusion(self):
        """Test _create_expense applies exclusion rules."""
        parser = ConcreteParser()
        # 이체 should trigger internal_transfer exclusion
        expense = parser._create_expense(
            date=datetime(2025, 1, 15),
            amount=5000,
            description="계좌이체",
        )

        assert expense.include_in_calc is False
        assert expense.exclusion_reason == "internal_transfer"

    def test_create_expense_employee_card(self):
        """Test _create_expense sets employee card flag."""
        parser = ConcreteParser()
        expense = parser._create_expense(
            date=datetime(2025, 1, 15),
            amount=5000,
            description="Test",
            is_employee_card=True,
        )

        assert expense.employee_card is True

    def test_get_stats_empty(self):
        """Test get_stats with no transactions."""
        parser = ConcreteParser()
        stats = parser.get_stats()

        assert stats["source"] == "TestParser"
        assert stats["total"] == 0
        assert stats["included"] == 0
        assert stats["excluded"] == 0
        assert stats["employee_card"] == 0

    def test_get_stats_with_transactions(self):
        """Test get_stats with transactions."""
        parser = ConcreteParser()
        parser._transactions = [
            Expense(
                source="Test",
                date=datetime(2025, 1, 1),
                type="출금",
                amount=1000,
                description="Test",
                include_in_calc=True,
            ),
            Expense(
                source="Test",
                date=datetime(2025, 1, 2),
                type="출금",
                amount=2000,
                description="Test2",
                include_in_calc=False,
            ),
        ]
        stats = parser.get_stats()

        assert stats["total"] == 2
        assert stats["included"] == 1
        assert stats["excluded"] == 1

    def test_get_source_name(self):
        """Test get_source_name returns correct name."""
        parser = ConcreteParser()
        assert parser.get_source_name() == "TestParser"

    def test_log_row_error(self, caplog):
        """Test _log_row_error logs warnings."""
        import logging
        caplog.set_level(logging.WARNING)

        parser = ConcreteParser()
        parser._log_row_error(
            row_number=5,
            error=ValueError("Test error"),
            row_data=("a", "b", "c", "d"),
        )

        assert "Row 5" in caplog.text
        assert "Test error" in caplog.text
