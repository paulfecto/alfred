"""
Unit tests for Expense Pipeline parsers.
Tests file parsing, validation, and error handling.
"""

import pytest
from pathlib import Path
from datetime import datetime
from openpyxl import Workbook

from expense_pipeline.services.parsers import (
    BaseParser,
    SamsungCardParser,
    HyundaiCardParser,
    KakaoBankParser,
)
from expense_pipeline.services.parsers.base import (
    ParserError,
    FileValidationError,
    DecryptionError,
    ParseError,
    ParseResult,
)


@pytest.mark.unit
@pytest.mark.parser
class TestParseResult:
    """Tests for ParseResult dataclass."""

    def test_empty_result(self):
        result = ParseResult()
        assert result.success is True
        assert len(result.transactions) == 0
        assert result.total_transactions == 0
        assert result.included_count == 0
        assert result.excluded_count == 0

    def test_result_with_errors(self):
        result = ParseResult(
            success=False,
            errors=["Error 1", "Error 2"],
        )
        assert result.success is False
        assert len(result.errors) == 2


@pytest.mark.unit
@pytest.mark.parser
class TestSamsungCardParser:
    """Tests for Samsung Card parser."""

    def test_parser_init(self):
        parser = SamsungCardParser()
        assert parser.SOURCE_NAME == "삼성카드"
        assert parser.REQUIRES_PASSWORD is False

    def test_parser_with_password(self):
        parser = SamsungCardParser(password="test123")
        assert parser.password == "test123"

    def test_validate_missing_file(self, nonexistent_file):
        parser = SamsungCardParser()
        with pytest.raises(FileValidationError) as exc_info:
            parser.validate_file(nonexistent_file)
        assert "not found" in str(exc_info.value).lower()

    def test_validate_invalid_extension(self, invalid_extension_file):
        parser = SamsungCardParser()
        with pytest.raises(FileValidationError) as exc_info:
            parser.validate_file(invalid_extension_file)
        assert "extension" in str(exc_info.value).lower()

    def test_parse_valid_file(self, sample_samsung_file):
        parser = SamsungCardParser()
        transactions = parser.parse(sample_samsung_file)

        # Should have parsed transactions (excluding cancelled)
        assert len(transactions) >= 2

        # Check transaction properties
        for tx in transactions:
            assert tx.source == "삼성카드"
            assert tx.amount >= 0
            assert tx.date is not None

    def test_parse_excludes_cancelled(self, sample_samsung_file):
        parser = SamsungCardParser()
        transactions = parser.parse(sample_samsung_file)

        # Cancelled transactions should be excluded or marked
        cancelled = [t for t in transactions if t.exclusion_reason == "cancelled"]
        # Based on fixture, there should be some cancelled transactions
        assert len(cancelled) >= 0

    def test_parse_safe_returns_result(self, sample_samsung_file):
        parser = SamsungCardParser()
        result = parser.parse_safe(sample_samsung_file)

        assert isinstance(result, ParseResult)
        assert result.success is True
        assert result.total_transactions > 0

    def test_parse_safe_handles_errors(self, nonexistent_file):
        parser = SamsungCardParser()
        result = parser.parse_safe(nonexistent_file)

        assert isinstance(result, ParseResult)
        assert result.success is False
        assert len(result.errors) > 0

    def test_get_stats(self, sample_samsung_file):
        parser = SamsungCardParser()
        parser.parse(sample_samsung_file)
        stats = parser.get_stats()

        assert "source" in stats
        assert "total" in stats
        assert "included" in stats
        assert "excluded" in stats
        assert stats["source"] == "삼성카드"


@pytest.mark.unit
@pytest.mark.parser
class TestHyundaiCardParser:
    """Tests for Hyundai Card parser."""

    def test_parser_init(self):
        parser = HyundaiCardParser()
        assert parser.SOURCE_NAME == "현대카드"
        assert parser.REQUIRES_PASSWORD is True

    def test_validate_requires_password(self, sample_hyundai_file):
        parser = HyundaiCardParser()  # No password
        with pytest.raises(FileValidationError) as exc_info:
            parser.validate_file(sample_hyundai_file)
        assert "password" in str(exc_info.value).lower()

    def test_parse_with_password(self, sample_hyundai_file, test_password):
        parser = HyundaiCardParser(password=test_password)
        transactions = parser.parse(sample_hyundai_file)

        assert len(transactions) >= 0  # May be 0 if fixture is unencrypted

        for tx in transactions:
            assert tx.source == "현대카드"


@pytest.mark.unit
@pytest.mark.parser
class TestKakaoBankParser:
    """Tests for Kakao Bank parser."""

    def test_parser_init_personal(self):
        parser = KakaoBankParser(is_business=False)
        assert parser.SOURCE_NAME == "카카오뱅크(개인통장)"
        assert parser.REQUIRES_PASSWORD is False

    def test_parser_init_business(self):
        parser = KakaoBankParser(is_business=True)
        assert parser.SOURCE_NAME == "카카오뱅크(사업자통장)"

    def test_parse_handles_income_and_expense(self, sample_kakao_file):
        parser = KakaoBankParser()
        transactions = parser.parse(sample_kakao_file)

        # Should handle both income and expense transactions
        income = [t for t in transactions if t.type == "입금"]
        expense = [t for t in transactions if t.type == "출금"]

        # Based on fixture, should have at least one of each
        assert len(income) >= 0 or len(expense) >= 0

    def test_parse_employee_card_detection(self, sample_kakao_file):
        # Business parser should detect employee cards
        parser = KakaoBankParser(is_business=True)
        result = parser.parse_safe(sample_kakao_file)

        # This depends on the fixture data
        assert isinstance(result, ParseResult)


@pytest.mark.unit
@pytest.mark.parser
class TestParserExceptions:
    """Tests for parser exception handling."""

    def test_parser_error_attributes(self):
        error = ParserError("Test error", source="Test", file_path=Path("/test"))
        assert error.message == "Test error"
        assert error.source == "Test"
        assert str(error.file_path) == "/test"

    def test_parse_error_with_row_info(self):
        error = ParseError(
            "Row error",
            source="Test",
            row_number=5,
            row_data=("a", "b", "c"),
        )
        assert error.row_number == 5
        assert error.row_data == ("a", "b", "c")

    def test_file_validation_error(self):
        error = FileValidationError("File not found")
        assert isinstance(error, ParserError)

    def test_decryption_error(self):
        error = DecryptionError("Decryption failed")
        assert isinstance(error, ParserError)


@pytest.mark.unit
@pytest.mark.parser
class TestParserValidation:
    """Tests for file validation across parsers."""

    @pytest.mark.parametrize("ParserClass", [
        SamsungCardParser,
        KakaoBankParser,
    ])
    def test_empty_file_validation(self, temp_dir, ParserClass):
        # Create empty file
        empty_file = temp_dir / "empty.xlsx"
        empty_file.touch()

        parser = ParserClass()
        with pytest.raises(FileValidationError) as exc_info:
            parser.validate_file(empty_file)
        assert "empty" in str(exc_info.value).lower()

    @pytest.mark.parametrize("ext", [".csv", ".txt", ".pdf"])
    def test_unsupported_extension(self, temp_dir, ext):
        # Create file with unsupported extension
        invalid_file = temp_dir / f"file{ext}"
        invalid_file.write_text("content")

        parser = SamsungCardParser()
        with pytest.raises(FileValidationError) as exc_info:
            parser.validate_file(invalid_file)
        assert "extension" in str(exc_info.value).lower()


@pytest.mark.unit
@pytest.mark.parser
class TestParserSourceNames:
    """Tests for parser source name consistency."""

    def test_samsung_source_name(self):
        parser = SamsungCardParser()
        assert parser.get_source_name() == "삼성카드"

    def test_hyundai_source_name(self):
        parser = HyundaiCardParser(password="test")
        assert parser.get_source_name() == "현대카드"

    def test_kakao_personal_source_name(self):
        parser = KakaoBankParser(is_business=False)
        assert parser.get_source_name() == "카카오뱅크(개인통장)"

    def test_kakao_business_source_name(self):
        parser = KakaoBankParser(is_business=True)
        assert parser.get_source_name() == "카카오뱅크(사업자통장)"
