"""
Export routes.
Endpoints for exporting expense data to CSV.
"""

import csv
from io import StringIO
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse
from typing import Optional
from pathlib import Path

from ...services.parser_service import ParserService
from ...services.email_service import EmailService
from ...models.response import APIResponse, ExportResult, SourceStats
from ...config import settings

router = APIRouter()

# Default output filename
OUTPUT_FILENAME = "2025_expenses.csv"

# CSV fieldnames
CSV_FIELDNAMES = [
    "source", "date", "type", "amount", "balance", "category",
    "description", "memo", "notes", "card_number", "merchant_id",
    "business_number", "include_in_calc", "exclusion_reason", "employee_card"
]


def transactions_to_csv(transactions: list, output: StringIO):
    """Write transactions to CSV."""
    writer = csv.DictWriter(output, fieldnames=CSV_FIELDNAMES)
    writer.writeheader()

    for tx in transactions:
        row = {
            "source": tx.source,
            "date": tx.date.strftime("%Y-%m-%d %H:%M:%S"),
            "type": tx.type,
            "amount": tx.amount,
            "balance": tx.balance if tx.balance is not None else "",
            "category": tx.category,
            "description": tx.description,
            "memo": tx.memo,
            "notes": tx.notes,
            "card_number": tx.card_number,
            "merchant_id": tx.merchant_id,
            "business_number": tx.business_number,
            "include_in_calc": "TRUE" if tx.include_in_calc else "FALSE",
            "exclusion_reason": tx.exclusion_reason or "",
            "employee_card": "TRUE" if tx.employee_card else "FALSE",
        }
        writer.writerow(row)


@router.post("/csv", response_model=APIResponse[ExportResult])
async def export_to_csv(
    providers: Optional[list[str]] = Query(None),
    download_first: bool = False,
    output_filename: Optional[str] = None,
):
    """
    Export expenses to CSV file.

    Args:
        providers: Optional list of providers to include
        download_first: Whether to download latest files from email first
        output_filename: Custom output filename

    Returns:
        Export result with file path and statistics
    """
    try:
        # Download from email if requested
        if download_first:
            if not settings.gmail_app_password:
                raise HTTPException(
                    status_code=503,
                    detail="Gmail credentials not configured"
                )

            with EmailService() as email_service:
                email_service.download_expense_files()

        # Parse all files
        parser_service = ParserService()
        transactions = parser_service.parse_all(providers)

        if not transactions:
            raise HTTPException(
                status_code=404,
                detail="No transactions found to export"
            )

        # Export to CSV
        output_path = settings.expense_dir / (output_filename or OUTPUT_FILENAME)

        with open(output_path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_FIELDNAMES)
            writer.writeheader()

            for tx in transactions:
                row = {
                    "source": tx.source,
                    "date": tx.date.strftime("%Y-%m-%d %H:%M:%S"),
                    "type": tx.type,
                    "amount": tx.amount,
                    "balance": tx.balance if tx.balance is not None else "",
                    "category": tx.category,
                    "description": tx.description,
                    "memo": tx.memo,
                    "notes": tx.notes,
                    "card_number": tx.card_number,
                    "merchant_id": tx.merchant_id,
                    "business_number": tx.business_number,
                    "include_in_calc": "TRUE" if tx.include_in_calc else "FALSE",
                    "exclusion_reason": tx.exclusion_reason or "",
                    "employee_card": "TRUE" if tx.employee_card else "FALSE",
                }
                writer.writerow(row)

        # Get stats
        stats = parser_service.get_stats()

        # Convert source stats
        source_stats = {
            source: SourceStats(
                total=data["total"],
                included=data["included"],
                excluded=data["total"] - data["included"],
                employee_card=data["employee"],
                amount_total=data["amount"],
            )
            for source, data in stats["by_source"].items()
        }

        result = ExportResult(
            file_path=str(output_path),
            total_transactions=stats["total"],
            included_count=stats["included"],
            excluded_count=stats["excluded"],
            employee_card_count=stats["employee_card"],
            sources={k: v for k, v in source_stats.items()},
            exclusion_reasons=stats["exclusion_reasons"],
        )

        return APIResponse(
            success=True,
            message=f"Exported {len(transactions)} transactions to {output_path.name}",
            data=result,
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Export failed: {e}")


@router.get("/download")
async def download_csv(
    providers: Optional[list[str]] = Query(None),
):
    """
    Download expenses as CSV file (streaming response).

    Args:
        providers: Optional list of providers to include

    Returns:
        CSV file as streaming download
    """
    try:
        parser_service = ParserService()
        transactions = parser_service.parse_all(providers)

        if not transactions:
            raise HTTPException(
                status_code=404,
                detail="No transactions found"
            )

        # Create CSV in memory
        output = StringIO()
        transactions_to_csv(transactions, output)

        # Reset position
        output.seek(0)

        # Return as streaming response
        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename={OUTPUT_FILENAME}"
            },
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Download failed: {e}")


@router.post("/pipeline", response_model=APIResponse[ExportResult])
async def run_full_pipeline(
    output_filename: Optional[str] = None,
):
    """
    Run full pipeline: download from email -> parse all -> export to CSV.

    This is the main endpoint for automated expense processing.

    Args:
        output_filename: Custom output filename

    Returns:
        Export result with complete statistics
    """
    if not settings.gmail_app_password:
        raise HTTPException(
            status_code=503,
            detail="Gmail credentials not configured. Set GMAIL_APP_PASSWORD in .env"
        )

    try:
        # Step 1: Download from email
        with EmailService() as email_service:
            downloaded = email_service.download_expense_files()

        # Step 2: Parse all files
        parser_service = ParserService()
        transactions = parser_service.parse_all()

        if not transactions:
            raise HTTPException(
                status_code=404,
                detail="No transactions found after downloading and parsing"
            )

        # Step 3: Export to CSV
        output_path = settings.expense_dir / (output_filename or OUTPUT_FILENAME)

        with open(output_path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_FIELDNAMES)
            writer.writeheader()

            for tx in transactions:
                row = {
                    "source": tx.source,
                    "date": tx.date.strftime("%Y-%m-%d %H:%M:%S"),
                    "type": tx.type,
                    "amount": tx.amount,
                    "balance": tx.balance if tx.balance is not None else "",
                    "category": tx.category,
                    "description": tx.description,
                    "memo": tx.memo,
                    "notes": tx.notes,
                    "card_number": tx.card_number,
                    "merchant_id": tx.merchant_id,
                    "business_number": tx.business_number,
                    "include_in_calc": "TRUE" if tx.include_in_calc else "FALSE",
                    "exclusion_reason": tx.exclusion_reason or "",
                    "employee_card": "TRUE" if tx.employee_card else "FALSE",
                }
                writer.writerow(row)

        # Get stats
        stats = parser_service.get_stats()

        source_stats = {
            source: SourceStats(
                total=data["total"],
                included=data["included"],
                excluded=data["total"] - data["included"],
                employee_card=data["employee"],
                amount_total=data["amount"],
            )
            for source, data in stats["by_source"].items()
        }

        result = ExportResult(
            file_path=str(output_path),
            total_transactions=stats["total"],
            included_count=stats["included"],
            excluded_count=stats["excluded"],
            employee_card_count=stats["employee_card"],
            sources={k: v for k, v in source_stats.items()},
            exclusion_reasons=stats["exclusion_reasons"],
        )

        return APIResponse(
            success=True,
            message=f"Pipeline complete: {len(downloaded)} files downloaded, {len(transactions)} transactions exported",
            data=result,
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Pipeline failed: {e}")
