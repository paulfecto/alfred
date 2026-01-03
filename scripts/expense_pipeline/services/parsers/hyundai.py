"""
Hyundai Card parser.
Parses Hyundai Card Excel export files (password-protected).
"""

from datetime import datetime
from pathlib import Path
from typing import Optional, List

from openpyxl import Workbook

from .base import BaseParser, DecryptionError
from ...models.expense import Expense
from ...utils.excel import decrypt_excel


class HyundaiCardParser(BaseParser):
    """
    Parser for Hyundai Card (현대카드) Excel files.

    File format:
    - Password-protected Excel file
    - Sheet: Sheet0 (active sheet)
    - Header at row 9
    - Data starts from row 10
    - Columns: 이용일, 카드번호, 가맹점명, 이용 금액, 부가세, 관계, 할부, 상태
    """

    SOURCE_NAME = "현대카드"
    REQUIRES_PASSWORD = True

    # Header configuration
    HEADER_ROW = 9
    DATA_START_ROW = 10

    # Column indices (0-based)
    COL_USAGE_DATE = 0
    COL_CARD_NUMBER = 1
    COL_MERCHANT = 2
    COL_AMOUNT = 3
    COL_VAT = 4
    COL_RELATION = 5
    COL_INSTALLMENT = 6
    COL_STATUS = 7

    # Date formats to try
    DATE_FORMATS = ["%Y-%m-%d", "%Y.%m.%d", "%Y/%m/%d"]

    # Cancellation indicators
    CANCEL_KEYWORDS = ["취소", "cancel", "void"]

    def _load_workbook(self, file_path: Path) -> Workbook:
        """Load and decrypt workbook."""
        try:
            return decrypt_excel(file_path, self.password)
        except Exception as e:
            raise DecryptionError(
                f"Failed to decrypt Hyundai Card file: {e}",
                source=self.SOURCE_NAME,
                file_path=file_path,
            )

    def _parse_date(self, date_value) -> Optional[datetime]:
        """Parse date from various formats."""
        if date_value is None:
            return None

        # Already a datetime
        if isinstance(date_value, datetime):
            return date_value

        if isinstance(date_value, str):
            # Take only the date part (before any space for time)
            date_str = date_value.split()[0].strip()
            for fmt in self.DATE_FORMATS:
                try:
                    return datetime.strptime(date_str, fmt)
                except ValueError:
                    continue

        return None

    def _parse_amount(self, amount_value) -> Optional[int]:
        """Parse amount from cell value."""
        if amount_value is None:
            return None

        if isinstance(amount_value, (int, float)):
            return abs(int(amount_value))

        if isinstance(amount_value, str):
            try:
                # Remove commas, currency symbols, and minus signs
                cleaned = amount_value.replace(",", "").replace("원", "").replace("-", "").strip()
                return int(cleaned) if cleaned else None
            except ValueError:
                return None

        return None

    def _is_cancelled(self, status: str) -> bool:
        """Check if transaction is cancelled based on status field."""
        if not status:
            return False
        status_lower = status.lower().strip()
        return any(keyword in status_lower for keyword in self.CANCEL_KEYWORDS)

    def parse(self, file_path: Path) -> List[Expense]:
        """
        Parse Hyundai Card Excel file.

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
            # Skip empty rows
            if not row or not row[self.COL_USAGE_DATE]:
                rows_skipped += 1
                continue

            rows_processed += 1

            try:
                usage_date = row[self.COL_USAGE_DATE]
                card_number = str(row[self.COL_CARD_NUMBER]) if row[self.COL_CARD_NUMBER] else ""
                merchant = str(row[self.COL_MERCHANT]) if row[self.COL_MERCHANT] else ""
                amount = self._parse_amount(row[self.COL_AMOUNT])
                status = str(row[self.COL_STATUS]) if len(row) > self.COL_STATUS and row[self.COL_STATUS] else ""

                # Parse date
                date = self._parse_date(usage_date)
                if not date:
                    self._log_row_error(row_num, ValueError(f"Invalid date: {usage_date}"), row)
                    rows_failed += 1
                    continue

                # Validate amount
                if amount is None:
                    self._log_row_error(row_num, ValueError(f"Invalid amount: {row[self.COL_AMOUNT]}"), row)
                    rows_failed += 1
                    continue

                # Check if cancelled
                is_cancelled = self._is_cancelled(status)

                # Create expense
                expense = self._create_expense(
                    date=date,
                    amount=amount,
                    description=merchant,
                    tx_type="출금",
                    card_number=card_number[-4:] if len(card_number) >= 4 else card_number,
                    is_cancelled=is_cancelled,
                )

                if expense:
                    self._transactions.append(expense)

            except Exception as e:
                self._log_row_error(row_num, e, row)
                rows_failed += 1
                continue

        self._logger.info(
            f"Hyundai parser complete: {len(self._transactions)} transactions, "
            f"{rows_processed} processed, {rows_skipped} skipped, {rows_failed} failed"
        )

        return self._transactions
