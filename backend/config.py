"""
Alfred - Configuration
Application settings and environment configuration
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""

    # Application
    app_name: str = "Alfred API"
    app_version: str = "1.0.0"
    debug: bool = False

    # Server
    host: str = "0.0.0.0"
    port: int = 8000

    # CORS - explicit origins only (no wildcards for security)
    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:3000",
        "http://localhost:8001",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8001",
        # Add production domain here when deploying
    ]

    # Scraper
    scraper_timeout: int = 30
    scraper_retry_count: int = 3
    scraper_retry_delay: float = 1.0

    # Scheduler
    refresh_interval_hours: int = 24  # Daily refresh (Card Gorilla updates weekly)
    refresh_hour: int = 6  # Run at 6 AM (when rankings typically update)
    initial_refresh_delay_seconds: int = 10

    # Rate Limiting
    rate_limit_per_minute: int = 60

    # Admin Security
    admin_api_key: str | None = None  # Required for protected endpoints

    # Logging
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    # WebSocket
    ws_heartbeat_interval: int = 30

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


def get_settings() -> Settings:
    """Get application settings"""
    return Settings()


# Convenience instance
settings = get_settings()
