"""
Kakao Bank parser.
Parses Kakao Bank Excel export files (password-protected).
"""

from datetime import datetime
from pathlib import Path
from typing import Optional, List

from openpyxl import Workbook

from .base import BaseParser, DecryptionError
from ...models.expense import Expense
from ...utils.excel import decrypt_excel


class KakaoBankParser(BaseParser):
    """
    Parser for Kakao Bank (카카오뱅크) Excel files.

    File format:
    - Password-protected Excel file
    - Sheet: 카카오뱅크 거래내역
    - Data starts from column B (index 1)
    - Header at row 11
    - Data starts from row 12
    - Columns (B-H): 거래일시, 구분, 거래금액, 거래 후 잔액, 거래구분, 내용, 메모
    """

    REQUIRES_PASSWORD = True

    # Header configuration
    HEADER_ROW = 11
    DATA_START_ROW = 12

    # Column indices (0-based, but data starts at column B which is index 1)
    COL_DATETIME = 1       # B: 거래일시
    COL_DIRECTION = 2      # C: 구분 (입금/출금)
    COL_AMOUNT = 3         # D: 거래금액
    COL_BALANCE = 4        # E: 거래 후 잔액
    COL_TX_TYPE = 5        # F: 거래구분
    COL_DESCRIPTION = 6    # G: 내용
    COL_MEMO = 7           # H: 메모

    # Datetime formats
    DATETIME_FORMATS = [
        "%Y.%m.%d %H:%M:%S",
        "%Y-%m-%d %H:%M:%S",
        "%Y/%m/%d %H:%M:%S",
        "%Y.%m.%d",
        "%Y-%m-%d",
    ]

    # Employee card indicator (for business accounts)
    EMPLOYEE_CARD_TX_TYPE = "체크카드결제"

    def __init__(
        self,
        password: Optional[str] = None,
        is_business: bool = False,
        source_name: Optional[str] = None,
    ):
        """
        Initialize Kakao Bank parser.

        Args:
            password: Password for decryption
            is_business: Whether this is a business account (marks check card as employee)
            source_name: Custom source name (defaults based on is_business)
        """
        super().__init__(password)
        self.is_business = is_business
        self.SOURCE_NAME = source_name or (
            "카카오뱅크(사업자통장)" if is_business else "카카오뱅크(개인통장)"
        )

    def _load_workbook(self, file_path: Path) -> Workbook:
        """Load and decrypt workbook."""
        try:
            return decrypt_excel(file_path, self.password)
        except Exception as e:
            raise DecryptionError(
                f"Failed to decrypt Kakao Bank file: {e}",
                source=self.SOURCE_NAME,
                file_path=file_path,
            )

    def _parse_datetime(self, dt_value) -> Optional[datetime]:
        """Parse datetime from various formats."""
        if dt_value is None:
            return None

        # Already a datetime
        if isinstance(dt_value, datetime):
            return dt_value

        if isinstance(dt_value, str):
            dt_str = dt_value.strip()
            for fmt in self.DATETIME_FORMATS:
                try:
                    return datetime.strptime(dt_str, fmt)
                except ValueError:
                    continue

        return None

    def _parse_amount(self, amount_value) -> Optional[int]:
        """Parse amount from cell value (handles commas and minus signs)."""
        if amount_value is None:
            return None

        if isinstance(amount_value, (int, float)):
            return abs(int(amount_value))

        if isinstance(amount_value, str):
            try:
                # Remove commas and get absolute value
                cleaned = amount_value.replace(",", "").replace("-", "").strip()
                return int(cleaned) if cleaned else None
            except ValueError:
                return None

        return None

    def _parse_balance(self, balance_value) -> Optional[int]:
        """Parse balance from cell value (can be negative)."""
        if balance_value is None:
            return None

        if isinstance(balance_value, (int, float)):
            return int(balance_value)

        if isinstance(balance_value, str):
            try:
                cleaned = balance_value.replace(",", "").strip()
                if not cleaned:
                    return None
                # Handle negative values
                is_negative = cleaned.startswith("-") or "-" in balance_value
                value = int(cleaned.replace("-", ""))
                return -value if is_negative else value
            except ValueError:
                return None

        return None

    def parse(self, file_path: Path) -> List[Expense]:
        """
        Parse Kakao Bank Excel file.

        Args:
            file_path: Path to the Excel file

        Returns:
            List of Expense objects

        Raises:
            FileValidationError: If file validation fails
            DecryptionError: If decryption fails
        """
        self._transactions = []
        self.validate_file(file_path)

        wb = self._load_workbook(file_path)
        ws = wb.active

        rows_processed = 0
        rows_skipped = 0
        rows_failed = 0

        for row_num, row in enumerate(ws.iter_rows(min_row=self.DATA_START_ROW, values_only=True), start=self.DATA_START_ROW):
            # Data is in column B (index 1)
            tx_datetime = row[self.COL_DATETIME] if len(row) > self.COL_DATETIME else None
            if not tx_datetime:
                rows_skipped += 1
                continue

            rows_processed += 1

            try:
                tx_direction = str(row[self.COL_DIRECTION]) if len(row) > self.COL_DIRECTION and row[self.COL_DIRECTION] else ""
                amount = self._parse_amount(row[self.COL_AMOUNT] if len(row) > self.COL_AMOUNT else None)
                balance = self._parse_balance(row[self.COL_BALANCE] if len(row) > self.COL_BALANCE else None)
                tx_type = str(row[self.COL_TX_TYPE]) if len(row) > self.COL_TX_TYPE and row[self.COL_TX_TYPE] else ""
                description = str(row[self.COL_DESCRIPTION]) if len(row) > self.COL_DESCRIPTION and row[self.COL_DESCRIPTION] else ""
                memo = str(row[self.COL_MEMO]) if len(row) > self.COL_MEMO and row[self.COL_MEMO] else ""

                # Parse datetime
                date = self._parse_datetime(tx_datetime)
                if not date:
                    self._log_row_error(row_num, ValueError(f"Invalid datetime: {tx_datetime}"), row)
                    rows_failed += 1
                    continue

                # Validate amount
                if amount is None:
                    self._log_row_error(row_num, ValueError(f"Invalid amount: {row[self.COL_AMOUNT] if len(row) > self.COL_AMOUNT else 'N/A'}"), row)
                    rows_failed += 1
                    continue

                # Determine transaction type
                is_income = tx_direction == "입금"
                type_str = "입금" if is_income else "출금"

                # For business account, mark check card transactions as employee card
                is_employee_card = self.is_business and tx_type == self.EMPLOYEE_CARD_TX_TYPE

                # Create expense
                expense = self._create_expense(
                    date=date,
                    amount=amount,
                    description=description,
                    tx_type=type_str,
                    balance=balance,
                    memo=memo,
                    notes=tx_type,  # Store transaction type in notes
                    is_employee_card=is_employee_card,
                )

                if expense:
                    self._transactions.append(expense)

            except Exception as e:
                self._log_row_error(row_num, e, row)
                rows_failed += 1
                continue

        employee_count = sum(1 for t in self._transactions if t.employee_card)
        self._logger.info(
            f"Kakao Bank parser complete: {len(self._transactions)} transactions "
            f"({employee_count} employee card), "
            f"{rows_processed} processed, {rows_skipped} skipped, {rows_failed} failed"
        )

        return self._transactions
