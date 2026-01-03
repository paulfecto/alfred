"""
Parse routes.
Endpoints for parsing expense files.
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from pathlib import Path

from ...services.parser_service import ParserService
from ...models.response import APIResponse, ParseResult, SourceStats
from ...models.expense import Expense
from ...config import settings, FileConfig

router = APIRouter()


@router.get("/providers", response_model=APIResponse[list[str]])
async def get_providers():
    """Get list of supported expense providers."""
    providers = ParserService.get_supported_providers()

    return APIResponse(
        success=True,
        message=f"Found {len(providers)} supported providers",
        data=providers,
    )


@router.post("/file/{provider}", response_model=APIResponse[ParseResult])
async def parse_file(
    provider: str,
    file_path: Optional[str] = None,
):
    """
    Parse a single expense file.

    Args:
        provider: Provider identifier (samsung, hyundai, kakao_personal, kakao_business)
        file_path: Optional custom file path (uses default if not provided)

    Returns:
        Parse result with transaction counts
    """
    service = ParserService()

    try:
        path = Path(file_path) if file_path else None
        transactions = service.parse_file(provider, path)

        # Calculate stats
        included = sum(1 for t in transactions if t.include_in_calc)
        employee = sum(1 for t in transactions if t.employee_card)

        file_paths = FileConfig.get_file_paths(settings.expense_dir)
        actual_path = path or file_paths.get(provider)

        result = ParseResult(
            source=provider,
            transactions_parsed=len(transactions),
            included_count=included,
            excluded_count=len(transactions) - included,
            employee_card_count=employee,
            file_path=str(actual_path),
        )

        return APIResponse(
            success=True,
            message=f"Parsed {len(transactions)} transactions from {provider}",
            data=result,
        )

    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Parse failed: {e}")


@router.post("/all", response_model=APIResponse[dict])
async def parse_all(
    providers: Optional[list[str]] = Query(None),
):
    """
    Parse all expense files.

    Args:
        providers: Optional list of providers to parse (defaults to all available)

    Returns:
        Parse results with statistics
    """
    service = ParserService()

    try:
        transactions = service.parse_all(providers)
        stats = service.get_stats()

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

        return APIResponse(
            success=True,
            message=f"Parsed {len(transactions)} total transactions",
            data={
                "total_transactions": stats["total"],
                "included_count": stats["included"],
                "excluded_count": stats["excluded"],
                "employee_card_count": stats["employee_card"],
                "sources": {k: v.model_dump() for k, v in source_stats.items()},
                "exclusion_reasons": stats["exclusion_reasons"],
            },
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Parse failed: {e}")


@router.get("/transactions", response_model=APIResponse[list[dict]])
async def get_transactions(
    provider: Optional[str] = None,
    include_excluded: bool = True,
    limit: int = Query(100, le=1000),
    offset: int = 0,
):
    """
    Get parsed transactions.

    Args:
        provider: Optional filter by provider
        include_excluded: Whether to include excluded transactions
        limit: Maximum number of transactions to return
        offset: Number of transactions to skip

    Returns:
        List of transactions
    """
    service = ParserService()

    try:
        providers = [provider] if provider else None
        transactions = service.parse_all(providers)

        # Filter excluded if requested
        if not include_excluded:
            transactions = [t for t in transactions if t.include_in_calc]

        # Apply pagination
        paginated = transactions[offset:offset + limit]

        return APIResponse(
            success=True,
            message=f"Returning {len(paginated)} of {len(transactions)} transactions",
            data=[t.model_dump() for t in paginated],
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get transactions: {e}")


@router.get("/files", response_model=APIResponse[dict])
async def get_file_status():
    """Get status of expense files."""
    file_paths = FileConfig.get_file_paths(settings.expense_dir)

    status = {}
    for provider, path in file_paths.items():
        status[provider] = {
            "path": str(path),
            "exists": path.exists(),
            "size": path.stat().st_size if path.exists() else 0,
        }

    return APIResponse(
        success=True,
        message="File status",
        data=status,
    )
