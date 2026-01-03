"""
Alfred - API Routers
Modular FastAPI router modules
"""

from .cards import router as cards_router
from .rankings import router as rankings_router
from .recommendations import router as recommendations_router
from .stats import router as stats_router
from .websocket import router as websocket_router

__all__ = [
    "cards_router",
    "rankings_router",
    "recommendations_router",
    "stats_router",
    "websocket_router",
]
