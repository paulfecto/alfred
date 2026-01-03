"""
API response models.
Standardized response structures for all endpoints.
"""

from datetime import datetime
from typing import Generic, TypeVar, Optional, Any
from pydantic import BaseModel, Field

T = TypeVar("T")


class APIResponse(BaseModel, Generic[T]):
    """Standard API response wrapper."""

    success: bool = Field(..., description="Whether the operation succeeded")
    message: str = Field(..., description="Human-readable message")
    data: Optional[T] = Field(None, description="Response payload")
    timestamp: datetime = Field(default_factory=datetime.now, description="Response timestamp")
    errors: Optional[list[str]] = Field(None, description="List of errors if any")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class DownloadedFile(BaseModel):
    """Information about a downloaded file."""

    source: str = Field(..., description="Source identifier (e.g., 'hyundai')")
    filename: str = Field(..., description="Saved filename")
    email_subject: str = Field(..., description="Original email subject")
    email_date: datetime = Field(..., description="Email date")
    file_size: int = Field(..., description="File size in bytes")


class DownloadResult(BaseModel):
    """Result of email download operation."""

    files_downloaded: int = Field(..., description="Number of files downloaded")
    files: list[DownloadedFile] = Field(default_factory=list, description="Downloaded file details")
    skipped: list[str] = Field(default_factory=list, description="Sources not found in email")


class SourceStats(BaseModel):
    """Statistics for a single source."""

    total: int = Field(..., description="Total transactions")
    included: int = Field(..., description="Included in calculation")
    excluded: int = Field(..., description="Excluded from calculation")
    employee_card: int = Field(default=0, description="Employee card transactions")
    amount_total: int = Field(default=0, description="Total amount")


class ParseResult(BaseModel):
    """Result of parsing operation."""

    source: str = Field(..., description="Source name")
    transactions_parsed: int = Field(..., description="Number of transactions parsed")
    included_count: int = Field(..., description="Transactions included in calculation")
    excluded_count: int = Field(..., description="Transactions excluded")
    employee_card_count: int = Field(default=0, description="Employee card transactions")
    file_path: str = Field(..., description="Parsed file path")


class ExportResult(BaseModel):
    """Result of CSV export operation."""

    file_path: str = Field(..., description="Exported CSV file path")
    total_transactions: int = Field(..., description="Total transactions exported")
    included_count: int = Field(..., description="Transactions included in calculation")
    excluded_count: int = Field(..., description="Transactions excluded")
    employee_card_count: int = Field(..., description="Employee card transactions")
    sources: dict[str, SourceStats] = Field(default_factory=dict, description="Breakdown by source")
    exclusion_reasons: dict[str, int] = Field(default_factory=dict, description="Exclusion reasons breakdown")


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = Field(default="healthy", description="Service status")
    version: str = Field(..., description="API version")
    gmail_configured: bool = Field(..., description="Whether Gmail credentials are configured")
    expense_dir_exists: bool = Field(..., description="Whether expense directory exists")
