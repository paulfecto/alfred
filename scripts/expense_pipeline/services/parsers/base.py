"""
Base parser class for expense file parsing.
All provider-specific parsers inherit from this.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
from datetime import datetime
import logging

from openpyxl import Workbook

from ...models.expense import Expense
from ...utils.category import detect_category
from ...utils.exclusion import should_exclude


# Configure module logger
logger = logging.getLogger(__name__)


class ParserError(Exception):
    """Base exception for parser errors."""

    def __init__(self, message: str, source: str = "", file_path: Optional[Path] = None):
        self.message = message
        self.source = source
        self.file_path = file_path
        super().__init__(self.message)


class FileValidationError(ParserError):
    """Raised when file validation fails."""
    pass


class DecryptionError(ParserError):
    """Raised when file decryption fails."""
    pass


class ParseError(ParserError):
    """Raised when parsing fails."""

    def __init__(
        self,
        message: str,
        source: str = "",
        file_path: Optional[Path] = None,
        row_number: Optional[int] = None,
        row_data: Optional[tuple] = None,
    ):
        super().__init__(message, source, file_path)
        self.row_number = row_number
        self.row_data = row_data


@dataclass
class ParseResult:
    """Result of parsing operation with statistics."""

    transactions: list[Expense] = field(default_factory=list)
    success: bool = True
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    rows_processed: int = 0
    rows_skipped: int = 0
    rows_failed: int = 0

    @property
    def total_transactions(self) -> int:
        return len(self.transactions)

    @property
    def included_count(self) -> int:
        return sum(1 for t in self.transactions if t.include_in_calc)

    @property
    def excluded_count(self) -> int:
        return self.total_transactions - self.included_count

    @property
    def employee_card_count(self) -> int:
        return sum(1 for t in self.transactions if t.employee_card)


class BaseParser(ABC):
    """Abstract base class for expense file parsers."""

    # Override in subclasses
    SOURCE_NAME: str = "Unknown"
    REQUIRES_PASSWORD: bool = False

    # Expected file extensions
    SUPPORTED_EXTENSIONS: tuple[str, ...] = (".xlsx", ".xls")

    def __init__(self, password: Optional[str] = None):
        """
        Initialize parser.

        Args:
            password: Optional password for encrypted files
        """
        self.password = password
        self._transactions: list[Expense] = []
        self._parse_result: Optional[ParseResult] = None
        self._logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")

    @property
    def transactions(self) -> list[Expense]:
        """Get parsed transactions."""
        return self._transactions

    @property
    def parse_result(self) -> Optional[ParseResult]:
        """Get the detailed parse result."""
        return self._parse_result

    def validate_file(self, file_path: Path) -> None:
        """
        Validate file before parsing.

        Args:
            file_path: Path to the expense file

        Raises:
            FileValidationError: If validation fails
        """
        if not file_path.exists():
            raise FileValidationError(
                f"File not found: {file_path}",
                source=self.SOURCE_NAME,
                file_path=file_path,
            )

        if not file_path.is_file():
            raise FileValidationError(
                f"Not a file: {file_path}",
                source=self.SOURCE_NAME,
                file_path=file_path,
            )

        if file_path.suffix.lower() not in self.SUPPORTED_EXTENSIONS:
            raise FileValidationError(
                f"Unsupported file extension: {file_path.suffix}. "
                f"Supported: {', '.join(self.SUPPORTED_EXTENSIONS)}",
                source=self.SOURCE_NAME,
                file_path=file_path,
            )

        if file_path.stat().st_size == 0:
            raise FileValidationError(
                f"File is empty: {file_path}",
                source=self.SOURCE_NAME,
                file_path=file_path,
            )

        # Check password requirement
        if self.REQUIRES_PASSWORD and not self.password:
            raise FileValidationError(
                f"Password required for {self.SOURCE_NAME} files",
                source=self.SOURCE_NAME,
                file_path=file_path,
            )

    @abstractmethod
    def parse(self, file_path: Path) -> list[Expense]:
        """
        Parse expense file and return list of transactions.

        Args:
            file_path: Path to the expense file

        Returns:
            List of Expense objects

        Raises:
            FileValidationError: If file validation fails
            DecryptionError: If file decryption fails
            ParseError: If parsing fails
        """
        pass

    def parse_safe(self, file_path: Path) -> ParseResult:
        """
        Parse expense file with comprehensive error handling.

        Returns ParseResult instead of raising exceptions for row-level errors.

        Args:
            file_path: Path to the expense file

        Returns:
            ParseResult with transactions and error details
        """
        result = ParseResult()

        try:
            self.validate_file(file_path)
            transactions = self.parse(file_path)
            result.transactions = transactions
            result.rows_processed = len(transactions)
            self._logger.info(
                f"Successfully parsed {len(transactions)} transactions from {file_path.name}"
            )
        except ParserError as e:
            result.success = False
            result.errors.append(str(e))
            self._logger.error(f"Parser error: {e}")
        except Exception as e:
            result.success = False
            result.errors.append(f"Unexpected error: {e}")
            self._logger.exception(f"Unexpected error parsing {file_path}")

        self._parse_result = result
        return result

    @abstractmethod
    def _load_workbook(self, file_path: Path) -> Workbook:
        """
        Load Excel workbook (with decryption if needed).

        Args:
            file_path: Path to the Excel file

        Returns:
            openpyxl Workbook object

        Raises:
            DecryptionError: If decryption fails
        """
        pass

    def _create_expense(
        self,
        date: datetime,
        amount: int,
        description: str,
        tx_type: str = "출금",
        balance: Optional[int] = None,
        memo: str = "",
        notes: str = "",
        card_number: str = "",
        is_employee_card: bool = False,
        is_cancelled: bool = False,
    ) -> Optional[Expense]:
        """
        Create an Expense object with common logic.

        Args:
            date: Transaction date
            amount: Transaction amount
            description: Merchant/transaction description
            tx_type: Transaction type (입금/출금)
            balance: Balance after transaction
            memo: User memo
            notes: Additional notes
            card_number: Card number (last 4 digits)
            is_employee_card: Whether this is an employee card transaction
            is_cancelled: Whether transaction was cancelled

        Returns:
            Expense object or None if should be skipped
        """
        # Determine category
        category = detect_category(description, memo, notes)

        # Determine exclusion
        if is_cancelled:
            include_in_calc = False
            exclusion_reason = "cancelled"
        else:
            exclude, reason = should_exclude(description, memo, tx_type, notes)
            include_in_calc = not exclude
            exclusion_reason = reason

        return Expense(
            source=self.SOURCE_NAME,
            date=date,
            type=tx_type,
            amount=abs(amount),
            balance=balance,
            category=category,
            description=description,
            memo=memo,
            notes=notes,
            card_number=card_number,
            merchant_id="",
            business_number="",
            include_in_calc=include_in_calc,
            exclusion_reason=exclusion_reason,
            employee_card=is_employee_card,
        )

    def _log_row_error(
        self,
        row_number: int,
        error: Exception,
        row_data: Optional[tuple] = None,
    ) -> None:
        """Log a row-level parsing error."""
        self._logger.warning(
            f"Row {row_number} parse error: {error}. Data: {row_data[:3] if row_data else 'N/A'}..."
        )

    def get_stats(self) -> dict:
        """Get parsing statistics."""
        included = sum(1 for t in self._transactions if t.include_in_calc)
        employee = sum(1 for t in self._transactions if t.employee_card)

        stats = {
            "source": self.SOURCE_NAME,
            "total": len(self._transactions),
            "included": included,
            "excluded": len(self._transactions) - included,
            "employee_card": employee,
        }

        if self._parse_result:
            stats.update({
                "rows_processed": self._parse_result.rows_processed,
                "rows_skipped": self._parse_result.rows_skipped,
                "rows_failed": self._parse_result.rows_failed,
                "errors": self._parse_result.errors,
                "warnings": self._parse_result.warnings,
            })

        return stats

    def get_source_name(self) -> str:
        """Get the source name for this parser."""
        return self.SOURCE_NAME
