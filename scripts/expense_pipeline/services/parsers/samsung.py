"""
Samsung Card parser.
Parses Samsung Card Excel export files.
"""

from datetime import datetime
from pathlib import Path
from typing import Optional, List

import openpyxl
from openpyxl import Workbook

from .base import BaseParser, ParseError, DecryptionError
from ...models.expense import Expense


class SamsungCardParser(BaseParser):
    """
    Parser for Samsung Card (삼성카드) Excel files.

    File format:
    - Sheet: "■ 국내이용내역"
    - Header in row 1
    - Data starts from row 2
    - Columns: 카드번호, 본인가족구분, 승인일자, 승인시각, 가맹점명,
               승인금액(원), 일시불할부구분, 할부개월, 승인번호, 취소여부
    """

    SOURCE_NAME = "삼성카드"
    REQUIRES_PASSWORD = False

    # Expected sheet names
    PRIMARY_SHEET_NAME = "■ 국내이용내역"
    SHEET_NAME_PATTERN = "이용내역"

    # Column indices (0-based)
    COL_CARD_NUMBER = 0
    COL_FAMILY_TYPE = 1
    COL_APPROVAL_DATE = 2
    COL_APPROVAL_TIME = 3
    COL_MERCHANT = 4
    COL_AMOUNT = 5
    COL_PAYMENT_TYPE = 6
    COL_INSTALLMENT = 7
    COL_APPROVAL_NUMBER = 8
    COL_CANCELLED = 9

    # Date formats to try
    DATE_FORMATS = ["%Y.%m.%d", "%Y-%m-%d", "%Y/%m/%d"]

    def _load_workbook(self, file_path: Path) -> Workbook:
        """Load workbook directly (Samsung files are not encrypted)."""
        try:
            return openpyxl.load_workbook(file_path, data_only=True)
        except Exception as e:
            raise DecryptionError(
                f"Failed to load Samsung Card file: {e}",
                source=self.SOURCE_NAME,
                file_path=file_path,
            )

    def _find_sheet(self, workbook: Workbook) -> str:
        """Find the correct sheet name in the workbook."""
        # Try primary sheet name first
        if self.PRIMARY_SHEET_NAME in workbook.sheetnames:
            return self.PRIMARY_SHEET_NAME

        # Fall back to pattern matching
        for name in workbook.sheetnames:
            if self.SHEET_NAME_PATTERN in name:
                self._logger.info(f"Using sheet '{name}' (pattern match)")
                return name

        # Last resort: use first sheet
        if workbook.sheetnames:
            self._logger.warning(
                f"Sheet '{self.PRIMARY_SHEET_NAME}' not found, using first sheet '{workbook.sheetnames[0]}'"
            )
            return workbook.sheetnames[0]

        raise ParseError(
            "Workbook has no sheets",
            source=self.SOURCE_NAME,
        )

    def _parse_date(self, date_value: str) -> Optional[datetime]:
        """Parse date from various formats."""
        if not date_value:
            return None

        for fmt in self.DATE_FORMATS:
            try:
                return datetime.strptime(date_value.strip(), fmt)
            except ValueError:
                continue

        return None

    def _parse_amount(self, amount_value) -> Optional[int]:
        """Parse amount from cell value."""
        if amount_value is None:
            return None

        if isinstance(amount_value, (int, float)):
            return int(amount_value)

        if isinstance(amount_value, str):
            try:
                # Remove commas and currency symbols
                cleaned = amount_value.replace(",", "").replace("원", "").strip()
                return int(cleaned) if cleaned else None
            except ValueError:
                return None

        return None

    def _is_cancelled(self, status: str) -> bool:
        """Check if transaction is cancelled based on status field."""
        if not status:
            return False
        status = status.strip().lower()
        return status not in ["-", "", "n", "no", "정상"]

    def parse(self, file_path: Path) -> List[Expense]:
        """
        Parse Samsung Card Excel file.

        Args:
            file_path: Path to the Excel file

        Returns:
            List of Expense objects

        Raises:
            FileValidationError: If file validation fails
            DecryptionError: If file loading fails
            ParseError: If parsing fails
        """
        self._transactions = []
        self.validate_file(file_path)

        wb = self._load_workbook(file_path)
        sheet_name = self._find_sheet(wb)
        ws = wb[sheet_name]

        rows_processed = 0
        rows_skipped = 0
        rows_failed = 0

        # Parse data rows (header in row 1, data from row 2)
        for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
            # Skip empty rows
            if not row or not row[self.COL_CARD_NUMBER]:
                rows_skipped += 1
                continue

            rows_processed += 1

            try:
                card_number = str(row[self.COL_CARD_NUMBER]) if row[self.COL_CARD_NUMBER] else ""
                approval_date = str(row[self.COL_APPROVAL_DATE]) if row[self.COL_APPROVAL_DATE] else ""
                merchant = str(row[self.COL_MERCHANT]) if row[self.COL_MERCHANT] else ""
                amount = self._parse_amount(row[self.COL_AMOUNT])
                cancelled_status = str(row[self.COL_CANCELLED]).strip() if len(row) > self.COL_CANCELLED and row[self.COL_CANCELLED] else ""

                # Parse date
                date = self._parse_date(approval_date)
                if not date:
                    self._log_row_error(row_num, ValueError(f"Invalid date: {approval_date}"), row)
                    rows_failed += 1
                    continue

                # Validate amount
                if amount is None or amount < 0:
                    self._log_row_error(row_num, ValueError(f"Invalid amount: {row[self.COL_AMOUNT]}"), row)
                    rows_failed += 1
                    continue

                # Check if cancelled
                is_cancelled = self._is_cancelled(cancelled_status)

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
            f"Samsung parser complete: {len(self._transactions)} transactions, "
            f"{rows_processed} processed, {rows_skipped} skipped, {rows_failed} failed"
        )

        return self._transactions
