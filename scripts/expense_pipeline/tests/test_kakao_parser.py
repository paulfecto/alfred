"""
Tests for the Kakao Bank parser.
"""

import pytest
from pathlib import Path
from datetime import datetime
import tempfile
from openpyxl import Workbook
from unittest.mock import patch, MagicMock

from expense_pipeline.services.parsers import (
    KakaoBankParser,
    FileValidationError,
    DecryptionError,
)


class TestKakaoBankParser:
    """Tests for KakaoBankParser class."""

    def test_parser_attributes_personal(self):
        """Test parser has correct attributes for personal account."""
        parser = KakaoBankParser(password="test123", is_business=False)
        assert parser.SOURCE_NAME == "카카오뱅크(개인통장)"
        assert parser.REQUIRES_PASSWORD is True
        assert parser.is_business is False

    def test_parser_attributes_business(self):
        """Test parser has correct attributes for business account."""
        parser = KakaoBankParser(password="test123", is_business=True)
        assert parser.SOURCE_NAME == "카카오뱅크(사업자통장)"
        assert parser.is_business is True

    def test_parser_custom_source_name(self):
        """Test parser with custom source name."""
        parser = KakaoBankParser(password="test123", source_name="Custom Name")
        assert parser.SOURCE_NAME == "Custom Name"

    def test_parse_without_password_fails_validation(self, sample_kakao_file):
        """Test parsing without password fails at validation."""
        parser = KakaoBankParser()  # No password
        with pytest.raises(FileValidationError) as exc_info:
            parser.parse(sample_kakao_file)
        assert "password required" in str(exc_info.value).lower()

    @patch('expense_pipeline.services.parsers.kakaobank.decrypt_excel')
    def test_parse_kakao_file(self, mock_decrypt, sample_kakao_file, sample_kakao_workbook):
        """Test parsing a valid Kakao Bank file."""
        mock_decrypt.return_value = sample_kakao_workbook

        parser = KakaoBankParser(password="880730", is_business=False)
        transactions = parser.parse(sample_kakao_file)

        # Should have 3 transactions
        assert len(transactions) == 3

        # First transaction (check card - expense)
        tx1 = transactions[0]
        assert tx1.source == "카카오뱅크(개인통장)"
        assert tx1.date == datetime(2025, 1, 15, 9, 30)
        assert tx1.amount == 50000
        assert tx1.description == "맥도날드"
        assert tx1.type == "출금"
        assert tx1.balance == 1000000
        assert tx1.category == "restaurant"

        # Second transaction (income)
        tx2 = transactions[1]
        assert tx2.type == "입금"
        assert tx2.amount == 100000
        assert tx2.description == "홍길동"

        # Third transaction (internal transfer - should be excluded)
        tx3 = transactions[2]
        assert tx3.description == "카카오뱅크"
        assert tx3.include_in_calc is False
        assert tx3.exclusion_reason == "internal_transfer"

    @patch('expense_pipeline.services.parsers.kakaobank.decrypt_excel')
    def test_parse_business_account_employee_card(self, mock_decrypt, temp_dir):
        """Test parsing business account marks check card transactions."""
        wb = Workbook()
        ws = wb.active

        for i in range(1, 11):
            ws.cell(row=i, column=1, value="")

        # Header at row 11
        headers = ["", "거래일시", "구분", "거래금액", "거래 후 잔액", "거래구분", "내용", "메모"]
        for col, h in enumerate(headers, 1):
            ws.cell(row=11, column=col, value=h)

        # Sample data
        sample_data = [
            ("", "2025.01.15 09:30:00", "출금", "-50,000", "1,000,000", "체크카드결제", "스타벅스", ""),
            ("", "2025.01.15 10:00:00", "출금", "-30,000", "970,000", "이체", "개인", ""),
        ]

        for row_num, data in enumerate(sample_data, 12):
            for col, value in enumerate(data, 1):
                ws.cell(row=row_num, column=col, value=value)

        mock_decrypt.return_value = wb

        file_path = temp_dir / "test.xlsx"
        wb.save(file_path)

        parser = KakaoBankParser(password="test123", is_business=True)
        transactions = parser.parse(file_path)

        assert len(transactions) == 2
        # Check card transaction should be marked as employee card
        assert transactions[0].employee_card is True
        # Regular transfer should not be
        assert transactions[1].employee_card is False

    @patch('expense_pipeline.services.parsers.kakaobank.decrypt_excel')
    def test_parse_personal_account_no_employee_card(self, mock_decrypt, temp_dir):
        """Test personal account doesn't mark employee cards."""
        wb = Workbook()
        ws = wb.active

        for i in range(1, 11):
            ws.cell(row=i, column=1, value="")

        headers = ["", "거래일시", "구분", "거래금액", "거래 후 잔액", "거래구분", "내용", "메모"]
        for col, h in enumerate(headers, 1):
            ws.cell(row=11, column=col, value=h)

        sample_data = [
            ("", "2025.01.15 09:30:00", "출금", "-50,000", "1,000,000", "체크카드결제", "스타벅스", ""),
        ]

        for row_num, data in enumerate(sample_data, 12):
            for col, value in enumerate(data, 1):
                ws.cell(row=row_num, column=col, value=value)

        mock_decrypt.return_value = wb

        file_path = temp_dir / "test.xlsx"
        wb.save(file_path)

        parser = KakaoBankParser(password="test123", is_business=False)
        transactions = parser.parse(file_path)

        # Personal account should not mark as employee card
        assert transactions[0].employee_card is False

    def test_parse_file_not_found(self, nonexistent_file):
        """Test parsing a nonexistent file raises error."""
        parser = KakaoBankParser(password="test123")
        with pytest.raises(FileValidationError):
            parser.parse(nonexistent_file)

    @patch('expense_pipeline.services.parsers.kakaobank.decrypt_excel')
    def test_parse_datetime_formats(self, mock_decrypt, temp_dir):
        """Test parsing various datetime formats."""
        wb = Workbook()
        ws = wb.active

        for i in range(1, 11):
            ws.cell(row=i, column=1, value="")

        headers = ["", "거래일시", "구분", "거래금액", "거래 후 잔액", "거래구분", "내용", "메모"]
        for col, h in enumerate(headers, 1):
            ws.cell(row=11, column=col, value=h)

        test_datetimes = [
            ("2025.01.15 09:30:00", datetime(2025, 1, 15, 9, 30)),
            ("2025-01-16 10:00:00", datetime(2025, 1, 16, 10, 0)),
            (datetime(2025, 1, 17, 11, 30), datetime(2025, 1, 17, 11, 30)),
            ("2025.01.18", datetime(2025, 1, 18)),
        ]

        for row_num, (dt_val, _) in enumerate(test_datetimes, 12):
            ws.cell(row=row_num, column=2, value=dt_val)
            ws.cell(row=row_num, column=3, value="출금")
            ws.cell(row=row_num, column=4, value=1000)
            ws.cell(row=row_num, column=5, value=100000)
            ws.cell(row=row_num, column=6, value="이체")
            ws.cell(row=row_num, column=7, value="Test")

        mock_decrypt.return_value = wb

        file_path = temp_dir / "test.xlsx"
        wb.save(file_path)

        parser = KakaoBankParser(password="test123")
        transactions = parser.parse(file_path)

        assert len(transactions) == 4
        for i, (_, expected_dt) in enumerate(test_datetimes):
            assert transactions[i].date == expected_dt

    @patch('expense_pipeline.services.parsers.kakaobank.decrypt_excel')
    def test_parse_amount_formats(self, mock_decrypt, temp_dir):
        """Test parsing various amount formats."""
        wb = Workbook()
        ws = wb.active

        for i in range(1, 11):
            ws.cell(row=i, column=1, value="")

        headers = ["", "거래일시", "구분", "거래금액", "거래 후 잔액", "거래구분", "내용", "메모"]
        for col, h in enumerate(headers, 1):
            ws.cell(row=11, column=col, value=h)

        amounts = [1000, "-2,000", "3,000", -5000]
        for row_num, amt in enumerate(amounts, 12):
            ws.cell(row=row_num, column=2, value="2025.01.15 10:00:00")
            ws.cell(row=row_num, column=3, value="출금")
            ws.cell(row=row_num, column=4, value=amt)
            ws.cell(row=row_num, column=5, value=100000)
            ws.cell(row=row_num, column=6, value="이체")
            ws.cell(row=row_num, column=7, value="Test")

        mock_decrypt.return_value = wb

        file_path = temp_dir / "test.xlsx"
        wb.save(file_path)

        parser = KakaoBankParser(password="test123")
        transactions = parser.parse(file_path)

        assert len(transactions) == 4
        assert transactions[0].amount == 1000
        assert transactions[1].amount == 2000
        assert transactions[2].amount == 3000
        assert transactions[3].amount == 5000

    @patch('expense_pipeline.services.parsers.kakaobank.decrypt_excel')
    def test_parse_balance(self, mock_decrypt, temp_dir):
        """Test parsing balance values."""
        wb = Workbook()
        ws = wb.active

        for i in range(1, 11):
            ws.cell(row=i, column=1, value="")

        headers = ["", "거래일시", "구분", "거래금액", "거래 후 잔액", "거래구분", "내용", "메모"]
        for col, h in enumerate(headers, 1):
            ws.cell(row=11, column=col, value=h)

        balances = [1000000, "1,500,000", "-500", None]
        for row_num, bal in enumerate(balances, 12):
            ws.cell(row=row_num, column=2, value="2025.01.15 10:00:00")
            ws.cell(row=row_num, column=3, value="출금")
            ws.cell(row=row_num, column=4, value=1000)
            ws.cell(row=row_num, column=5, value=bal)
            ws.cell(row=row_num, column=6, value="이체")
            ws.cell(row=row_num, column=7, value="Test")

        mock_decrypt.return_value = wb

        file_path = temp_dir / "test.xlsx"
        wb.save(file_path)

        parser = KakaoBankParser(password="test123")
        transactions = parser.parse(file_path)

        assert len(transactions) == 4
        assert transactions[0].balance == 1000000
        assert transactions[1].balance == 1500000
        assert transactions[2].balance == -500
        assert transactions[3].balance is None

    @patch('expense_pipeline.services.parsers.kakaobank.decrypt_excel')
    def test_parse_income_vs_expense(self, mock_decrypt, temp_dir):
        """Test parsing income vs expense transactions."""
        wb = Workbook()
        ws = wb.active

        for i in range(1, 11):
            ws.cell(row=i, column=1, value="")

        headers = ["", "거래일시", "구분", "거래금액", "거래 후 잔액", "거래구분", "내용", "메모"]
        for col, h in enumerate(headers, 1):
            ws.cell(row=11, column=col, value=h)

        directions = [("출금", "출금"), ("입금", "입금")]
        for row_num, (direction, _) in enumerate(directions, 12):
            ws.cell(row=row_num, column=2, value="2025.01.15 10:00:00")
            ws.cell(row=row_num, column=3, value=direction)
            ws.cell(row=row_num, column=4, value=1000)
            ws.cell(row=row_num, column=5, value=100000)
            ws.cell(row=row_num, column=6, value="이체")
            ws.cell(row=row_num, column=7, value="Test")

        mock_decrypt.return_value = wb

        file_path = temp_dir / "test.xlsx"
        wb.save(file_path)

        parser = KakaoBankParser(password="test123")
        transactions = parser.parse(file_path)

        assert len(transactions) == 2
        assert transactions[0].type == "출금"
        assert transactions[1].type == "입금"

    @patch('expense_pipeline.services.parsers.kakaobank.decrypt_excel')
    def test_decryption_error(self, mock_decrypt, sample_kakao_file):
        """Test handling of decryption errors."""
        mock_decrypt.side_effect = Exception("Wrong password")

        parser = KakaoBankParser(password="wrong_password")
        with pytest.raises(DecryptionError) as exc_info:
            parser.parse(sample_kakao_file)
        assert "decrypt" in str(exc_info.value).lower()

    @patch('expense_pipeline.services.parsers.kakaobank.decrypt_excel')
    def test_get_stats(self, mock_decrypt, sample_kakao_file, sample_kakao_workbook):
        """Test get_stats after parsing."""
        mock_decrypt.return_value = sample_kakao_workbook

        parser = KakaoBankParser(password="880730", is_business=True)
        parser.parse(sample_kakao_file)
        stats = parser.get_stats()

        assert "카카오뱅크" in stats["source"]
        assert stats["total"] == 3

    @patch('expense_pipeline.services.parsers.kakaobank.decrypt_excel')
    def test_parse_safe(self, mock_decrypt, sample_kakao_file, sample_kakao_workbook):
        """Test parse_safe returns ParseResult."""
        mock_decrypt.return_value = sample_kakao_workbook

        parser = KakaoBankParser(password="880730")
        result = parser.parse_safe(sample_kakao_file)

        assert result.success is True
        assert result.total_transactions == 3
        assert len(result.errors) == 0


class TestKakaoParserHelperMethods:
    """Tests for Kakao parser helper methods."""

    def test_parse_datetime_datetime(self):
        """Test _parse_datetime with datetime object."""
        parser = KakaoBankParser(password="test")
        dt = datetime(2025, 1, 15, 10, 30, 45)
        assert parser._parse_datetime(dt) == dt

    def test_parse_datetime_strings(self):
        """Test _parse_datetime with string datetimes."""
        parser = KakaoBankParser(password="test")

        assert parser._parse_datetime("2025.01.15 09:30:00") == datetime(2025, 1, 15, 9, 30)
        assert parser._parse_datetime("2025-01-15 10:00:00") == datetime(2025, 1, 15, 10, 0)
        assert parser._parse_datetime("2025.01.15") == datetime(2025, 1, 15)

    def test_parse_datetime_invalid(self):
        """Test _parse_datetime with invalid datetimes."""
        parser = KakaoBankParser(password="test")

        assert parser._parse_datetime("invalid") is None
        assert parser._parse_datetime("") is None
        assert parser._parse_datetime(None) is None

    def test_parse_amount_valid(self):
        """Test _parse_amount with valid amounts."""
        parser = KakaoBankParser(password="test")

        assert parser._parse_amount(1000) == 1000
        assert parser._parse_amount(-1500) == 1500  # Absolute value
        assert parser._parse_amount("2,000") == 2000
        assert parser._parse_amount("-3,000") == 3000

    def test_parse_amount_invalid(self):
        """Test _parse_amount with invalid amounts."""
        parser = KakaoBankParser(password="test")

        assert parser._parse_amount(None) is None
        assert parser._parse_amount("invalid") is None
        assert parser._parse_amount("") is None

    def test_parse_balance_valid(self):
        """Test _parse_balance with valid balances."""
        parser = KakaoBankParser(password="test")

        assert parser._parse_balance(1000000) == 1000000
        assert parser._parse_balance(-500) == -500
        assert parser._parse_balance("1,500,000") == 1500000
        assert parser._parse_balance("-1,000") == -1000

    def test_parse_balance_invalid(self):
        """Test _parse_balance with invalid balances."""
        parser = KakaoBankParser(password="test")

        assert parser._parse_balance(None) is None
        assert parser._parse_balance("invalid") is None
        assert parser._parse_balance("") is None
