"""
Expense Pipeline - FastAPI Application
======================================

Main entry point for the expense processing API.

Run with:
    uvicorn expense_pipeline.main:app --reload --port 8002

Or:
    python -m expense_pipeline.main
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .api import router
from .models.response import APIResponse, HealthResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    print(f"🚀 Expense Pipeline API v{settings.api_version}")
    print(f"📁 Expense directory: {settings.expense_dir}")
    print(f"📧 Gmail: {settings.gmail_user}")
    yield
    # Shutdown
    print("👋 Shutting down...")


# Create FastAPI app
app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    description=settings.api_description,
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api/v1")


@app.get("/", response_model=APIResponse[dict])
async def root():
    """Root endpoint with API information."""
    return APIResponse(
        success=True,
        message="Expense Pipeline API",
        data={
            "version": settings.api_version,
            "docs": "/docs",
            "redoc": "/redoc",
            "endpoints": {
                "email": "/api/v1/email",
                "parse": "/api/v1/parse",
                "export": "/api/v1/export",
            },
        },
    )


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        version=settings.api_version,
        gmail_configured=bool(settings.gmail_app_password),
        expense_dir_exists=settings.expense_dir.exists(),
    )


# CLI entry point
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "expense_pipeline.main:app",
        host="0.0.0.0",
        port=8002,
        reload=True,
    )
