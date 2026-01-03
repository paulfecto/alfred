"""
Tests for the Samsung Card parser.
"""

import pytest
from pathlib import Path
from datetime import datetime
import tempfile
from openpyxl import Workbook

from expense_pipeline.services.parsers import (
    SamsungCardParser,
    FileValidationError,
    DecryptionError,
    ParseError,
)


class TestSamsungCardParser:
    """Tests for SamsungCardParser class."""

    def test_parser_attributes(self):
        """Test parser has correct attributes."""
        parser = SamsungCardParser()
        assert parser.SOURCE_NAME == "삼성카드"
        assert parser.REQUIRES_PASSWORD is False

    def test_parse_samsung_file(self, sample_samsung_file):
        """Test parsing a valid Samsung Card file."""
        parser = SamsungCardParser()
        transactions = parser.parse(sample_samsung_file)

        # Should have 3 transactions (2 normal + 1 cancelled)
        assert len(transactions) == 3

        # First transaction
        tx1 = transactions[0]
        assert tx1.source == "삼성카드"
        assert tx1.date == datetime(2025, 1, 15)
        assert tx1.amount == 5500
        assert tx1.description == "스타벅스 강남점"
        assert tx1.category == "cafe"  # Detected from 스타벅스
        assert tx1.include_in_calc is True
        assert tx1.card_number == "3456"  # Last 4 digits

        # Second transaction (shopping)
        tx2 = transactions[1]
        assert tx2.description == "쿠팡"
        assert tx2.amount == 35000
        assert tx2.category == "shopping"

        # Third transaction (cancelled)
        tx3 = transactions[2]
        assert tx3.include_in_calc is False
        assert tx3.exclusion_reason == "cancelled"

    def test_parse_file_not_found(self, nonexistent_file):
        """Test parsing a nonexistent file raises error."""
        parser = SamsungCardParser()
        with pytest.raises(FileValidationError):
            parser.parse(nonexistent_file)

    def test_parse_invalid_extension(self, invalid_extension_file):
        """Test parsing file with invalid extension raises error."""
        parser = SamsungCardParser()
        with pytest.raises(FileValidationError):
            parser.parse(invalid_extension_file)

    def test_parse_empty_file(self, temp_dir):
        """Test parsing an empty file."""
        # Create empty file
        empty_file = temp_dir / "empty.xlsx"
        empty_file.touch()

        parser = SamsungCardParser()
        with pytest.raises(FileValidationError):
            parser.parse(empty_file)

    def test_parse_missing_sheet(self, temp_dir):
        """Test parsing file without expected sheet uses fallback."""
        wb = Workbook()
        ws = wb.active
        ws.title = "OtherSheet"

        # Add header and data
        ws.cell(row=1, column=1, value="카드번호")
        ws.cell(row=1, column=3, value="승인일자")
        ws.cell(row=1, column=5, value="가맹점명")
        ws.cell(row=1, column=6, value="승인금액")
        ws.cell(row=1, column=10, value="취소여부")

        ws.cell(row=2, column=1, value="1234")
        ws.cell(row=2, column=3, value="2025.01.15")
        ws.cell(row=2, column=5, value="Test Merchant")
        ws.cell(row=2, column=6, value=1000)
        ws.cell(row=2, column=10, value="-")

        file_path = temp_dir / "no_expected_sheet.xlsx"
        wb.save(file_path)

        parser = SamsungCardParser()
        transactions = parser.parse(file_path)

        # Should still parse using fallback sheet
        assert len(transactions) == 1

    def test_parse_date_formats(self, temp_dir):
        """Test parsing various date formats."""
        wb = Workbook()
        ws = wb.create_sheet("■ 국내이용내역")

        # Header
        headers = ["카드번호", "본인", "승인일자", "시각", "가맹점명", "금액", "", "", "", "취소"]
        for col, h in enumerate(headers, 1):
            ws.cell(row=1, column=col, value=h)

        # Different date formats
        test_dates = [
            ("2025.01.15", datetime(2025, 1, 15)),
            ("2025-01-16", datetime(2025, 1, 16)),
            ("2025/01/17", datetime(2025, 1, 17)),
        ]

        for row_num, (date_str, _) in enumerate(test_dates, 2):
            ws.cell(row=row_num, column=1, value="1234")
            ws.cell(row=row_num, column=3, value=date_str)
            ws.cell(row=row_num, column=5, value="Test")
            ws.cell(row=row_num, column=6, value=1000)
            ws.cell(row=row_num, column=10, value="-")

        file_path = temp_dir / "date_formats.xlsx"
        wb.save(file_path)

        parser = SamsungCardParser()
        transactions = parser.parse(file_path)

        assert len(transactions) == 3
        for i, (_, expected_date) in enumerate(test_dates):
            assert transactions[i].date == expected_date

    def test_parse_amount_formats(self, temp_dir):
        """Test parsing various amount formats."""
        wb = Workbook()
        ws = wb.create_sheet("■ 국내이용내역")

        # Header
        for col, h in enumerate(["카드번호", "", "승인일자", "", "가맹점명", "금액", "", "", "", "취소"], 1):
            ws.cell(row=1, column=col, value=h)

        # Different amount formats
        amounts = [1000, 1500.0, "2,000", "3000원"]
        for row_num, amt in enumerate(amounts, 2):
            ws.cell(row=row_num, column=1, value="1234")
            ws.cell(row=row_num, column=3, value="2025.01.15")
            ws.cell(row=row_num, column=5, value="Test")
            ws.cell(row=row_num, column=6, value=amt)
            ws.cell(row=row_num, column=10, value="-")

        file_path = temp_dir / "amount_formats.xlsx"
        wb.save(file_path)

        parser = SamsungCardParser()
        transactions = parser.parse(file_path)

        assert len(transactions) == 4
        assert transactions[0].amount == 1000
        assert transactions[1].amount == 1500
        assert transactions[2].amount == 2000
        assert transactions[3].amount == 3000

    def test_parse_cancelled_statuses(self, temp_dir):
        """Test various cancellation status values."""
        wb = Workbook()
        ws = wb.create_sheet("■ 국내이용내역")

        for col, h in enumerate(["카드번호", "", "승인일자", "", "가맹점명", "금액", "", "", "", "취소"], 1):
            ws.cell(row=1, column=col, value=h)

        # Different cancel status values
        statuses = [
            ("-", False),      # Not cancelled
            ("", False),       # Empty = not cancelled
            ("N", False),      # Not cancelled
            ("No", False),     # Not cancelled
            ("Y", True),       # Cancelled
            ("취소", True),    # Cancelled
            ("Yes", True),     # Cancelled
        ]

        for row_num, (status, _) in enumerate(statuses, 2):
            ws.cell(row=row_num, column=1, value="1234")
            ws.cell(row=row_num, column=3, value="2025.01.15")
            ws.cell(row=row_num, column=5, value="Test")
            ws.cell(row=row_num, column=6, value=1000)
            ws.cell(row=row_num, column=10, value=status)

        file_path = temp_dir / "cancel_statuses.xlsx"
        wb.save(file_path)

        parser = SamsungCardParser()
        transactions = parser.parse(file_path)

        assert len(transactions) == 7
        for i, (_, is_cancelled) in enumerate(statuses):
            if is_cancelled:
                assert transactions[i].include_in_calc is False
                assert transactions[i].exclusion_reason == "cancelled"
            else:
                # May still be excluded for other reasons, but not cancelled
                if transactions[i].exclusion_reason:
                    assert transactions[i].exclusion_reason != "cancelled"

    def test_parse_skips_invalid_rows(self, temp_dir):
        """Test parser skips rows with invalid data."""
        wb = Workbook()
        ws = wb.create_sheet("■ 국내이용내역")

        for col, h in enumerate(["카드번호", "", "승인일자", "", "가맹점명", "금액", "", "", "", "취소"], 1):
            ws.cell(row=1, column=col, value=h)

        # Valid row
        ws.cell(row=2, column=1, value="1234")
        ws.cell(row=2, column=3, value="2025.01.15")
        ws.cell(row=2, column=5, value="Valid")
        ws.cell(row=2, column=6, value=1000)
        ws.cell(row=2, column=10, value="-")

        # Row with invalid date
        ws.cell(row=3, column=1, value="1234")
        ws.cell(row=3, column=3, value="invalid-date")
        ws.cell(row=3, column=5, value="Invalid Date")
        ws.cell(row=3, column=6, value=1000)
        ws.cell(row=3, column=10, value="-")

        # Row with no amount
        ws.cell(row=4, column=1, value="1234")
        ws.cell(row=4, column=3, value="2025.01.16")
        ws.cell(row=4, column=5, value="No Amount")
        ws.cell(row=4, column=6, value=None)
        ws.cell(row=4, column=10, value="-")

        # Another valid row
        ws.cell(row=5, column=1, value="1234")
        ws.cell(row=5, column=3, value="2025.01.17")
        ws.cell(row=5, column=5, value="Valid 2")
        ws.cell(row=5, column=6, value=2000)
        ws.cell(row=5, column=10, value="-")

        file_path = temp_dir / "mixed_validity.xlsx"
        wb.save(file_path)

        parser = SamsungCardParser()
        transactions = parser.parse(file_path)

        # Should only have 2 valid transactions
        assert len(transactions) == 2
        assert transactions[0].description == "Valid"
        assert transactions[1].description == "Valid 2"

    def test_get_stats(self, sample_samsung_file):
        """Test get_stats after parsing."""
        parser = SamsungCardParser()
        parser.parse(sample_samsung_file)
        stats = parser.get_stats()

        assert stats["source"] == "삼성카드"
        assert stats["total"] == 3
        assert stats["included"] == 2  # 2 normal transactions
        assert stats["excluded"] == 1  # 1 cancelled

    def test_parse_safe(self, sample_samsung_file):
        """Test parse_safe returns ParseResult."""
        parser = SamsungCardParser()
        result = parser.parse_safe(sample_samsung_file)

        assert result.success is True
        assert result.total_transactions == 3
        assert len(result.errors) == 0

    def test_parse_safe_handles_errors(self, nonexistent_file):
        """Test parse_safe handles errors gracefully."""
        parser = SamsungCardParser()
        result = parser.parse_safe(nonexistent_file)

        assert result.success is False
        assert len(result.errors) > 0


class TestSamsungParserHelperMethods:
    """Tests for Samsung parser helper methods."""

    def test_find_sheet_primary(self, temp_dir):
        """Test _find_sheet finds primary sheet."""
        wb = Workbook()
        wb.create_sheet("■ 국내이용내역")

        parser = SamsungCardParser()
        sheet_name = parser._find_sheet(wb)
        assert sheet_name == "■ 국내이용내역"

    def test_find_sheet_pattern_match(self, temp_dir):
        """Test _find_sheet finds sheet by pattern."""
        wb = Workbook()
        wb.create_sheet("카드 이용내역")

        parser = SamsungCardParser()
        sheet_name = parser._find_sheet(wb)
        assert sheet_name == "카드 이용내역"

    def test_find_sheet_fallback(self, temp_dir):
        """Test _find_sheet falls back to first sheet."""
        wb = Workbook()
        ws = wb.active
        ws.title = "RandomSheet"

        parser = SamsungCardParser()
        sheet_name = parser._find_sheet(wb)
        assert sheet_name == "RandomSheet"

    def test_parse_date_valid(self):
        """Test _parse_date with valid dates."""
        parser = SamsungCardParser()

        assert parser._parse_date("2025.01.15") == datetime(2025, 1, 15)
        assert parser._parse_date("2025-01-15") == datetime(2025, 1, 15)
        assert parser._parse_date("2025/01/15") == datetime(2025, 1, 15)

    def test_parse_date_invalid(self):
        """Test _parse_date with invalid dates."""
        parser = SamsungCardParser()

        assert parser._parse_date("invalid") is None
        assert parser._parse_date("") is None
        assert parser._parse_date(None) is None

    def test_parse_amount_valid(self):
        """Test _parse_amount with valid amounts."""
        parser = SamsungCardParser()

        assert parser._parse_amount(1000) == 1000
        assert parser._parse_amount(1500.5) == 1500
        assert parser._parse_amount("2,000") == 2000
        assert parser._parse_amount("3000원") == 3000

    def test_parse_amount_invalid(self):
        """Test _parse_amount with invalid amounts."""
        parser = SamsungCardParser()

        assert parser._parse_amount(None) is None
        assert parser._parse_amount("invalid") is None
        assert parser._parse_amount("") is None

    def test_is_cancelled(self):
        """Test _is_cancelled status detection."""
        parser = SamsungCardParser()

        # Not cancelled
        assert parser._is_cancelled("-") is False
        assert parser._is_cancelled("") is False
        assert parser._is_cancelled("N") is False
        assert parser._is_cancelled("No") is False
        assert parser._is_cancelled("정상") is False

        # Cancelled
        assert parser._is_cancelled("Y") is True
        assert parser._is_cancelled("취소") is True
        assert parser._is_cancelled("Cancelled") is True
