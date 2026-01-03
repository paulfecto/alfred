"""
Email routes.
Endpoints for downloading expense files from email.
"""

from fastapi import APIRouter, HTTPException
from typing import Optional

from ...services.email_service import EmailService
from ...models.response import APIResponse, DownloadResult, DownloadedFile
from ...config import settings

router = APIRouter()


@router.get("/sources", response_model=APIResponse[list[str]])
async def get_email_sources():
    """Get list of expense sources that can be downloaded from email."""
    service = EmailService()
    sources = service.get_available_sources()

    return APIResponse(
        success=True,
        message=f"Found {len(sources)} email sources",
        data=sources,
    )


@router.post("/download", response_model=APIResponse[DownloadResult])
async def download_from_email(
    sources: Optional[list[str]] = None,
    search_limit: int = 100,
):
    """
    Download expense files from Gmail.

    Args:
        sources: Optional list of sources to download (downloads all if not specified)
        search_limit: Number of recent emails to search (default: 100)

    Returns:
        Download result with list of downloaded files
    """
    if not settings.gmail_app_password:
        raise HTTPException(
            status_code=503,
            detail="Gmail credentials not configured. Set GMAIL_APP_PASSWORD in .env"
        )

    try:
        with EmailService() as service:
            downloaded = service.download_expense_files(search_limit=search_limit)

            # Filter by requested sources if specified
            if sources:
                downloaded = [d for d in downloaded if d.source in sources]

            # Convert to response model
            files = [
                DownloadedFile(
                    source=d.source,
                    filename=d.filename,
                    email_subject=d.email_subject,
                    email_date=d.email_date,
                    file_size=d.file_size,
                )
                for d in downloaded
            ]

            # Determine skipped sources
            available_sources = service.get_available_sources()
            downloaded_sources = {d.source for d in downloaded}
            skipped = [s for s in available_sources if s not in downloaded_sources]

            result = DownloadResult(
                files_downloaded=len(files),
                files=files,
                skipped=skipped,
            )

            return APIResponse(
                success=True,
                message=f"Downloaded {len(files)} files from email",
                data=result,
            )

    except ConnectionError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Download failed: {e}")


@router.get("/status", response_model=APIResponse[dict])
async def get_email_status():
    """Check email configuration status."""
    configured = bool(settings.gmail_app_password)

    return APIResponse(
        success=True,
        message="Email configuration status",
        data={
            "configured": configured,
            "email": settings.gmail_user if configured else None,
            "available_sources": EmailService().get_available_sources() if configured else [],
        },
    )
