"""
Alfred - Stats Router
Statistics and metrics endpoints
"""

import logging
from datetime import datetime

from fastapi import APIRouter, Header, HTTPException

from config import settings
from dependencies import get_data_store, get_scheduler, get_ws_manager

router = APIRouter(prefix="/api", tags=["stats"])
logger = logging.getLogger(__name__)


def verify_admin_key(x_api_key: str | None = Header(None, alias="X-API-Key")):
    """Verify admin API key for protected endpoints"""
    if not settings.admin_api_key:
        # If no admin key configured, allow access (dev mode)
        return True
    if not x_api_key or x_api_key != settings.admin_api_key:
        raise HTTPException(
            status_code=401, detail="Invalid or missing API key. Provide X-API-Key header."
        )
    return True


@router.get("/stats")
async def get_stats():
    """Get API statistics"""
    data_store = get_data_store()
    ws_manager = get_ws_manager()
    scheduler = get_scheduler()

    return {
        "success": True,
        "data": {
            **data_store.get_stats(),
            "websocket_connections": ws_manager.connection_count,
            "scheduler_running": scheduler.running,
        },
        "timestamp": datetime.now().isoformat(),
    }


@router.get("/stats/dashboard")
async def get_dashboard_stats():
    """Get dashboard statistics"""
    data_store = get_data_store()
    stats = data_store.get_stats()

    return {
        "success": True,
        "data": {
            "total_cards": stats.get("total_cards", 0),
            "credit_cards": stats.get("credit_cards", 0),
            "debit_cards": stats.get("debit_cards", 0),
            "issuers": stats.get("issuers", 0),
            "last_updated": data_store.last_update.isoformat() if data_store.last_update else None,
        },
        "timestamp": datetime.now().isoformat(),
    }


@router.get("/stats/categories")
async def get_category_stats():
    """Get category distribution statistics"""
    data_store = get_data_store()
    category_counts = await data_store.get_category_distribution()

    return {
        "success": True,
        "data": category_counts,
        "timestamp": datetime.now().isoformat(),
    }


@router.get("/stats/issuers")
async def get_issuer_stats():
    """Get issuer distribution statistics"""
    data_store = get_data_store()
    issuer_counts = await data_store.get_issuer_distribution()

    return {
        "success": True,
        "data": issuer_counts,
        "timestamp": datetime.now().isoformat(),
    }


@router.post("/refresh")
async def trigger_refresh(x_api_key: str | None = Header(None, alias="X-API-Key")):
    """
    Trigger a manual data refresh.

    Protected endpoint - requires X-API-Key header when ADMIN_API_KEY is configured.
    """
    from dependencies import get_refresh_data

    data_store = get_data_store()

    # Verify admin access
    verify_admin_key(x_api_key)

    try:
        await get_refresh_data()
        return {
            "success": True,
            "message": "Data refresh triggered",
            "data": data_store.get_stats(),
            "timestamp": datetime.now().isoformat(),
        }
    except Exception as e:
        logger.error(f"Manual refresh failed: {e}")
        raise HTTPException(status_code=500, detail=f"Refresh failed: {str(e)}") from e
