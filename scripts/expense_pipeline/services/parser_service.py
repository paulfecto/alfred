"""
Parser service.
Factory and orchestration for expense file parsers.
"""

from pathlib import Path
from typing import Optional, Type

from .parsers import BaseParser, SamsungCardParser, HyundaiCardParser, KakaoBankParser
from ..models.expense import Expense
from ..config import settings, FileConfig


# Parser registry
PARSER_REGISTRY: dict[str, Type[BaseParser]] = {
    "samsung": SamsungCardParser,
    "hyundai": HyundaiCardParser,
    "kakao_personal": KakaoBankParser,
    "kakao_business": KakaoBankParser,
}


def get_parser(
    provider: str,
    password: Optional[str] = None,
) -> BaseParser:
    """
    Get parser instance for a specific provider.

    Args:
        provider: Provider identifier (samsung, hyundai, kakao_personal, kakao_business)
        password: Optional password for encrypted files

    Returns:
        Parser instance

    Raises:
        ValueError: If provider is not supported
    """
    provider = provider.lower()

    if provider not in PARSER_REGISTRY:
        raise ValueError(
            f"Unsupported provider: {provider}. "
            f"Supported: {', '.join(PARSER_REGISTRY.keys())}"
        )

    parser_class = PARSER_REGISTRY[provider]

    # Special handling for Kakao Bank
    if provider == "kakao_personal":
        return parser_class(password=password, is_business=False)
    elif provider == "kakao_business":
        return parser_class(password=password, is_business=True)
    else:
        return parser_class(password=password)


class ParserService:
    """Service for parsing expense files."""

    def __init__(self, password: Optional[str] = None):
        """
        Initialize parser service.

        Args:
            password: Default password for encrypted files
        """
        self.password = password or settings.excel_password
        self._all_transactions: list[Expense] = []

    @property
    def transactions(self) -> list[Expense]:
        """Get all parsed transactions."""
        return self._all_transactions

    def parse_file(
        self,
        provider: str,
        file_path: Optional[Path] = None,
    ) -> list[Expense]:
        """
        Parse a single expense file.

        Args:
            provider: Provider identifier
            file_path: Optional custom file path (uses default if not provided)

        Returns:
            List of parsed Expense objects
        """
        if file_path is None:
            file_paths = FileConfig.get_file_paths(settings.expense_dir)
            file_path = file_paths.get(provider)

            if not file_path:
                raise ValueError(f"No default file path for provider: {provider}")

        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        parser = get_parser(provider, self.password)
        transactions = parser.parse(file_path)

        return transactions

    def parse_all(
        self,
        providers: Optional[list[str]] = None,
    ) -> list[Expense]:
        """
        Parse all expense files.

        Args:
            providers: Optional list of providers to parse (defaults to all)

        Returns:
            List of all parsed Expense objects, sorted by date
        """
        if providers is None:
            providers = list(PARSER_REGISTRY.keys())

        self._all_transactions = []
        file_paths = FileConfig.get_file_paths(settings.expense_dir)

        for provider in providers:
            file_path = file_paths.get(provider)

            if not file_path or not file_path.exists():
                continue

            try:
                transactions = self.parse_file(provider, file_path)
                self._all_transactions.extend(transactions)
            except Exception as e:
                # Log error but continue with other files
                print(f"Warning: Failed to parse {provider}: {e}")
                continue

        # Sort by date
        self._all_transactions.sort(key=lambda x: x.date)

        return self._all_transactions

    def get_stats(self) -> dict:
        """Get parsing statistics."""
        included = sum(1 for t in self._all_transactions if t.include_in_calc)
        employee = sum(1 for t in self._all_transactions if t.employee_card)

        # By source
        sources = {}
        for tx in self._all_transactions:
            if tx.source not in sources:
                sources[tx.source] = {"total": 0, "included": 0, "employee": 0, "amount": 0}
            sources[tx.source]["total"] += 1
            if tx.include_in_calc:
                sources[tx.source]["included"] += 1
                sources[tx.source]["amount"] += tx.amount
            if tx.employee_card:
                sources[tx.source]["employee"] += 1

        # By exclusion reason
        exclusion_reasons = {}
        for tx in self._all_transactions:
            if tx.exclusion_reason:
                reason = tx.exclusion_reason
                exclusion_reasons[reason] = exclusion_reasons.get(reason, 0) + 1

        return {
            "total": len(self._all_transactions),
            "included": included,
            "excluded": len(self._all_transactions) - included,
            "employee_card": employee,
            "by_source": sources,
            "exclusion_reasons": exclusion_reasons,
        }

    @staticmethod
    def get_supported_providers() -> list[str]:
        """Get list of supported providers."""
        return list(PARSER_REGISTRY.keys())
