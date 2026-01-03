"""
Tests for the Hyundai Card parser.
"""

import pytest
from pathlib import Path
from datetime import datetime
import tempfile
from openpyxl import Workbook
from unittest.mock import patch, MagicMock

from expense_pipeline.services.parsers import (
    HyundaiCardParser,
    FileValidationError,
    DecryptionError,
)


class TestHyundaiCardParser:
    """Tests for HyundaiCardParser class."""

    def test_parser_attributes(self):
        """Test parser has correct attributes."""
        parser = HyundaiCardParser(password="test123")
        assert parser.SOURCE_NAME == "현대카드"
        assert parser.REQUIRES_PASSWORD is True

    def test_parse_without_password_fails_validation(self, sample_hyundai_file):
        """Test parsing without password fails at validation."""
        parser = HyundaiCardParser()  # No password
        with pytest.raises(FileValidationError) as exc_info:
            parser.parse(sample_hyundai_file)
        assert "password required" in str(exc_info.value).lower()

    @patch('expense_pipeline.services.parsers.hyundai.decrypt_excel')
    def test_parse_hyundai_file(self, mock_decrypt, sample_hyundai_file, sample_hyundai_workbook):
        """Test parsing a valid Hyundai Card file."""
        # Mock the decrypt function to return the unencrypted workbook
        mock_decrypt.return_value = sample_hyundai_workbook

        parser = HyundaiCardParser(password="880730")
        transactions = parser.parse(sample_hyundai_file)

        # Should have 3 transactions
        assert len(transactions) == 3

        # First transaction (cafe)
        tx1 = transactions[0]
        assert tx1.source == "현대카드"
        assert tx1.date == datetime(2025, 1, 15, 14, 30)
        assert tx1.amount == 6000
        assert tx1.description == "커피빈 역삼점"
        assert tx1.category == "cafe"
        assert tx1.include_in_calc is True

        # Second transaction (mart)
        tx2 = transactions[1]
        assert tx2.description == "GS25 편의점"
        assert tx2.amount == 3500
        assert tx2.category == "mart"

        # Third transaction (cancelled)
        tx3 = transactions[2]
        assert tx3.include_in_calc is False
        assert tx3.exclusion_reason == "cancelled"

    def test_parse_file_not_found(self, nonexistent_file):
        """Test parsing a nonexistent file raises error."""
        parser = HyundaiCardParser(password="test123")
        with pytest.raises(FileValidationError):
            parser.parse(nonexistent_file)

    @patch('expense_pipeline.services.parsers.hyundai.decrypt_excel')
    def test_parse_date_formats(self, mock_decrypt, temp_dir):
        """Test parsing various date formats."""
        wb = Workbook()
        ws = wb.active

        # Info rows
        for i in range(1, 9):
            ws.cell(row=i, column=1, value="")

        # Header at row 9
        headers = ["이용일", "카드번호", "가맹점명", "이용 금액", "부가세", "관계", "할부", "상태"]
        for col, h in enumerate(headers, 1):
            ws.cell(row=9, column=col, value=h)

        # Test dates
        test_dates = [
            (datetime(2025, 1, 15), datetime(2025, 1, 15)),
            ("2025-01-16", datetime(2025, 1, 16)),
            ("2025.01.17", datetime(2025, 1, 17)),
            ("2025/01/18", datetime(2025, 1, 18)),
        ]

        for row_num, (date_val, _) in enumerate(test_dates, 10):
            ws.cell(row=row_num, column=1, value=date_val)
            ws.cell(row=row_num, column=2, value="1234")
            ws.cell(row=row_num, column=3, value="Test")
            ws.cell(row=row_num, column=4, value=1000)
            ws.cell(row=row_num, column=8, value="정상")

        mock_decrypt.return_value = wb

        file_path = temp_dir / "test.xlsx"
        wb.save(file_path)

        parser = HyundaiCardParser(password="test123")
        transactions = parser.parse(file_path)

        assert len(transactions) == 4
        for i, (_, expected_date) in enumerate(test_dates):
            assert transactions[i].date == expected_date

    @patch('expense_pipeline.services.parsers.hyundai.decrypt_excel')
    def test_parse_amount_formats(self, mock_decrypt, temp_dir):
        """Test parsing various amount formats."""
        wb = Workbook()
        ws = wb.active

        for i in range(1, 9):
            ws.cell(row=i, column=1, value="")

        headers = ["이용일", "카드번호", "가맹점명", "이용 금액", "부가세", "관계", "할부", "상태"]
        for col, h in enumerate(headers, 1):
            ws.cell(row=9, column=col, value=h)

        amounts = [1000, 1500.5, "2,000", "3000원", "-5000"]
        for row_num, amt in enumerate(amounts, 10):
            ws.cell(row=row_num, column=1, value=datetime(2025, 1, 15))
            ws.cell(row=row_num, column=2, value="1234")
            ws.cell(row=row_num, column=3, value="Test")
            ws.cell(row=row_num, column=4, value=amt)
            ws.cell(row=row_num, column=8, value="정상")

        mock_decrypt.return_value = wb

        file_path = temp_dir / "test.xlsx"
        wb.save(file_path)

        parser = HyundaiCardParser(password="test123")
        transactions = parser.parse(file_path)

        assert len(transactions) == 5
        assert transactions[0].amount == 1000
        assert transactions[1].amount == 1500
        assert transactions[2].amount == 2000
        assert transactions[3].amount == 3000
        assert transactions[4].amount == 5000  # Absolute value

    @patch('expense_pipeline.services.parsers.hyundai.decrypt_excel')
    def test_parse_cancelled_statuses(self, mock_decrypt, temp_dir):
        """Test various cancellation status values."""
        wb = Workbook()
        ws = wb.active

        for i in range(1, 9):
            ws.cell(row=i, column=1, value="")

        headers = ["이용일", "카드번호", "가맹점명", "이용 금액", "부가세", "관계", "할부", "상태"]
        for col, h in enumerate(headers, 1):
            ws.cell(row=9, column=col, value=h)

        statuses = [
            ("정상", False),
            ("", False),
            ("취소", True),
            ("CANCEL", True),
            ("취소됨", True),
        ]

        for row_num, (status, _) in enumerate(statuses, 10):
            ws.cell(row=row_num, column=1, value=datetime(2025, 1, 15))
            ws.cell(row=row_num, column=2, value="1234")
            ws.cell(row=row_num, column=3, value="Test")
            ws.cell(row=row_num, column=4, value=1000)
            ws.cell(row=row_num, column=8, value=status)

        mock_decrypt.return_value = wb

        file_path = temp_dir / "test.xlsx"
        wb.save(file_path)

        parser = HyundaiCardParser(password="test123")
        transactions = parser.parse(file_path)

        assert len(transactions) == 5
        for i, (_, is_cancelled) in enumerate(statuses):
            if is_cancelled:
                assert transactions[i].include_in_calc is False
                assert transactions[i].exclusion_reason == "cancelled"

    @patch('expense_pipeline.services.parsers.hyundai.decrypt_excel')
    def test_decryption_error(self, mock_decrypt, sample_hyundai_file):
        """Test handling of decryption errors."""
        mock_decrypt.side_effect = Exception("Wrong password")

        parser = HyundaiCardParser(password="wrong_password")
        with pytest.raises(DecryptionError) as exc_info:
            parser.parse(sample_hyundai_file)
        assert "decrypt" in str(exc_info.value).lower()

    @patch('expense_pipeline.services.parsers.hyundai.decrypt_excel')
    def test_get_stats(self, mock_decrypt, sample_hyundai_file, sample_hyundai_workbook):
        """Test get_stats after parsing."""
        mock_decrypt.return_value = sample_hyundai_workbook

        parser = HyundaiCardParser(password="880730")
        parser.parse(sample_hyundai_file)
        stats = parser.get_stats()

        assert stats["source"] == "현대카드"
        assert stats["total"] == 3
        assert stats["excluded"] == 1  # 1 cancelled

    @patch('expense_pipeline.services.parsers.hyundai.decrypt_excel')
    def test_parse_safe(self, mock_decrypt, sample_hyundai_file, sample_hyundai_workbook):
        """Test parse_safe returns ParseResult."""
        mock_decrypt.return_value = sample_hyundai_workbook

        parser = HyundaiCardParser(password="880730")
        result = parser.parse_safe(sample_hyundai_file)

        assert result.success is True
        assert result.total_transactions == 3
        assert len(result.errors) == 0


class TestHyundaiParserHelperMethods:
    """Tests for Hyundai parser helper methods."""

    def test_parse_date_datetime(self):
        """Test _parse_date with datetime object."""
        parser = HyundaiCardParser(password="test")
        dt = datetime(2025, 1, 15, 10, 30)
        assert parser._parse_date(dt) == dt

    def test_parse_date_strings(self):
        """Test _parse_date with string dates."""
        parser = HyundaiCardParser(password="test")

        assert parser._parse_date("2025-01-15") == datetime(2025, 1, 15)
        assert parser._parse_date("2025.01.15") == datetime(2025, 1, 15)
        assert parser._parse_date("2025/01/15") == datetime(2025, 1, 15)
        assert parser._parse_date("2025-01-15 10:30") == datetime(2025, 1, 15)

    def test_parse_date_invalid(self):
        """Test _parse_date with invalid dates."""
        parser = HyundaiCardParser(password="test")

        assert parser._parse_date("invalid") is None
        assert parser._parse_date("") is None
        assert parser._parse_date(None) is None

    def test_parse_amount_valid(self):
        """Test _parse_amount with valid amounts."""
        parser = HyundaiCardParser(password="test")

        assert parser._parse_amount(1000) == 1000
        assert parser._parse_amount(-1500) == 1500  # Absolute value
        assert parser._parse_amount(1500.5) == 1500
        assert parser._parse_amount("2,000") == 2000
        assert parser._parse_amount("3000원") == 3000
        assert parser._parse_amount("-5,000원") == 5000

    def test_parse_amount_invalid(self):
        """Test _parse_amount with invalid amounts."""
        parser = HyundaiCardParser(password="test")

        assert parser._parse_amount(None) is None
        assert parser._parse_amount("invalid") is None
        assert parser._parse_amount("") is None

    def test_is_cancelled(self):
        """Test _is_cancelled status detection."""
        parser = HyundaiCardParser(password="test")

        # Not cancelled
        assert parser._is_cancelled("정상") is False
        assert parser._is_cancelled("") is False
        assert parser._is_cancelled(None) is False

        # Cancelled
        assert parser._is_cancelled("취소") is True
        assert parser._is_cancelled("CANCEL") is True
        assert parser._is_cancelled("void") is True
        assert parser._is_cancelled("취소됨") is True
