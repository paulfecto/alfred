"""API routes package."""

from fastapi import APIRouter

from .email import router as email_router
from .parse import router as parse_router
from .export import router as export_router

router = APIRouter()

router.include_router(email_router, prefix="/email", tags=["Email"])
router.include_router(parse_router, prefix="/parse", tags=["Parse"])
router.include_router(export_router, prefix="/export", tags=["Export"])

__all__ = ["router"]
