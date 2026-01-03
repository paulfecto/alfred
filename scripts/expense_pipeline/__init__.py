"""
Expense Pipeline - Parse expense files from Korean banks/cards.

Usage:
    # Run the API server
    uvicorn expense_pipeline.main:app --reload

    # Or run the CLI
    python -m expense_pipeline.cli --download --parse --export
"""

__version__ = "2.0.0"

from .config import settings
from .services import EmailService, ParserService, get_parser
from .models import Expense, ExpenseAnalysis

__all__ = [
    "settings",
    "EmailService",
    "ParserService",
    "get_parser",
    "Expense",
    "ExpenseAnalysis",
]
