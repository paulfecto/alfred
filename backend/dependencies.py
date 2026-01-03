"""
Alfred - Dependency Injection
Centralized dependency providers for FastAPI routers
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from services.data_store import DataStore
    from services.recommendation import RecommendationEngine
    from services.scraper import CardGorillaScraper
    from utils.connection_manager import ConnectionManager


def get_data_store() -> DataStore:
    """Get the data store instance - injected at runtime"""
    from main import data_store

    return data_store


def get_scraper() -> CardGorillaScraper:
    """Get the scraper instance - injected at runtime"""
    from main import scraper

    return scraper


def get_recommendation_engine() -> RecommendationEngine:
    """Get the recommendation engine instance - injected at runtime"""
    from main import recommendation_engine

    return recommendation_engine


def get_ws_manager() -> ConnectionManager:
    """Get the WebSocket manager instance - injected at runtime"""
    from main import ws_manager

    return ws_manager


def get_scheduler():
    """Get the scheduler instance - injected at runtime"""
    from main import scheduler

    return scheduler


async def get_refresh_data():
    """Get the refresh_data function and execute it"""
    from main import refresh_data

    await refresh_data()
