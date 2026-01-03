"""
Alfred - FastAPI Application
Main application with modular router architecture for personal finance management
"""

import asyncio
import logging
import time
from contextlib import asynccontextmanager
from datetime import datetime

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from starlette.middleware.base import BaseHTTPMiddleware

from config import settings
from models import ErrorResponse
from routers import (
    cards_router,
    rankings_router,
    recommendations_router,
    stats_router,
    websocket_router,
)
from services.data_store import DataStore
from services.recommendation import RecommendationEngine
from services.scraper import CardGorillaScraper
from utils.connection_manager import ConnectionManager

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format=settings.log_format,
)
logger = logging.getLogger(__name__)

# Initialize services (exported for routers to access)
data_store = DataStore()
scraper = CardGorillaScraper(timeout=settings.scraper_timeout)
recommendation_engine = RecommendationEngine()
scheduler = AsyncIOScheduler()
ws_manager = ConnectionManager()


# Security Headers Middleware
class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add security headers to all responses."""

    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        # Prevent MIME type sniffing
        response.headers["X-Content-Type-Options"] = "nosniff"
        # Prevent clickjacking
        response.headers["X-Frame-Options"] = "DENY"
        # XSS protection
        response.headers["X-XSS-Protection"] = "1; mode=block"
        # Control referrer information
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        # Prevent caching of sensitive data
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        return response


# Request Logging Middleware
class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Log all incoming requests with timing."""

    async def dispatch(self, request: Request, call_next):
        start_time = time.time()

        # Skip logging for health checks to reduce noise
        if request.url.path == "/health":
            return await call_next(request)

        # Process request
        response = await call_next(request)

        # Calculate duration
        duration_ms = (time.time() - start_time) * 1000

        # Log request details
        logger.info(
            f"{request.method} {request.url.path} - "
            f"Status: {response.status_code} - "
            f"Duration: {duration_ms:.2f}ms - "
            f"Client: {request.client.host if request.client else 'unknown'}"
        )

        return response


async def refresh_data():
    """Refresh card data from external sources"""
    logger.info("Starting data refresh...")
    try:
        cards = await scraper.scrape_all_cards()
        if cards:
            changes = await data_store.update_cards(cards)

            # Broadcast updates to WebSocket clients
            if any(changes.values()):
                await ws_manager.broadcast(
                    {
                        "type": "data_update",
                        "payload": {
                            "new_cards": len(changes["new_cards"]),
                            "updated_cards": len(changes["updated_cards"]),
                            "ranking_changes": changes["ranking_changes"],
                        },
                        "timestamp": datetime.now().isoformat(),
                    }
                )

            logger.info(f"Data refresh completed. {len(cards)} cards updated.")
        else:
            logger.warning("Data refresh returned no cards")
    except Exception as e:
        logger.error(f"Data refresh failed: {e}")


async def on_data_update(update_type: str, data: dict):
    """Callback for data store updates"""
    await ws_manager.broadcast(
        {
            "type": update_type,
            "payload": data,
            "timestamp": datetime.now().isoformat(),
        }
    )


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting Alfred API...")

    # Register data store callback
    data_store.register_update_callback(on_data_update)

    # Initial data load
    asyncio.create_task(refresh_data())

    # Start scheduler - daily refresh at configured hour
    scheduler.add_job(
        refresh_data,
        CronTrigger(hour=settings.refresh_hour, minute=0),
        id="refresh_data",
        replace_existing=True,
    )
    scheduler.start()
    logger.info(f"Scheduler started. Daily refresh at {settings.refresh_hour}:00")

    yield

    # Shutdown
    logger.info("Shutting down Alfred API...")
    scheduler.shutdown()
    await scraper.close()


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Alfred - Your Personal Finance Assistant API for tracking and comparing Korean credit/debit cards",
    lifespan=lifespan,
)

# Configure rate limiter
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Configure Middleware (order matters: first added = outermost)
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(SecurityHeadersMiddleware)

# Configure CORS - explicit methods and headers for security
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept", "Origin", "X-Requested-With"],
)


# Exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(_request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error=exc.detail,
            detail=str(exc),
        ).model_dump(mode="json"),
    )


@app.exception_handler(Exception)
async def general_exception_handler(_request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="Internal Server Error",
            detail=str(exc) if settings.debug else None,
        ).model_dump(mode="json"),
    )


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "stats": data_store.get_stats(),
    }


# Include routers
app.include_router(cards_router)
app.include_router(rankings_router)
app.include_router(recommendations_router)
app.include_router(stats_router)
app.include_router(websocket_router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
    )
