"""
Pytest configuration and shared fixtures.
Central configuration for all backend tests.
"""

import asyncio
import sys
from collections.abc import AsyncGenerator, Generator
from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient

# Add backend to path for imports
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

# ruff: noqa: E402 - Required path manipulation before imports
from models import BenefitCategory, Card, CardType
from services.data_store import DataStore
from tests.fixtures.card_fixtures import sample_card, sample_cards, sample_user_profile

# ==============================================================================
# Async Configuration
# ==============================================================================


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop]:
    """Create event loop for async tests."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


# ==============================================================================
# Data Store Fixtures
# ==============================================================================


@pytest.fixture
async def data_store() -> AsyncGenerator[DataStore]:
    """Create a fresh DataStore for each test."""
    store = DataStore()
    yield store
    await store.clear()


@pytest.fixture
async def populated_data_store(data_store: DataStore) -> DataStore:
    """DataStore pre-populated with sample cards."""
    cards = sample_cards(10)
    await data_store.update_cards(cards)
    return data_store


@pytest.fixture
async def data_store_with_categories(data_store: DataStore) -> DataStore:
    """DataStore with cards covering different categories."""
    from tests.fixtures.card_fixtures import sample_benefit

    cards = []
    categories = [
        BenefitCategory.SHOPPING,
        BenefitCategory.CAFE,
        BenefitCategory.RESTAURANT,
        BenefitCategory.GAS,
        BenefitCategory.OTT,
    ]

    for i, category in enumerate(categories):
        card = sample_card(
            id=f"cat_card_{i}",
            name=f"{category.value} 전문 카드",
            with_benefits=False,
        )
        card.benefits = [sample_benefit(f"b_{i}", f"{category.value} 할인", category, 10.0, 50000)]
        cards.append(card)

    await data_store.update_cards(cards)
    return data_store


# ==============================================================================
# API Client Fixtures
# ==============================================================================


@pytest.fixture
async def app():
    """Create test FastAPI application."""
    from main import app

    return app


@pytest.fixture
async def async_client(app) -> AsyncGenerator[AsyncClient]:
    """Create async HTTP client for API testing."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


# ==============================================================================
# Sample Data Fixtures
# ==============================================================================


@pytest.fixture
def card() -> Card:
    """Single sample card."""
    return sample_card()


@pytest.fixture
def cards() -> list[Card]:
    """List of sample cards."""
    return sample_cards(5)


@pytest.fixture
def credit_cards() -> list[Card]:
    """List of credit cards."""
    return sample_cards(5, CardType.CREDIT)


@pytest.fixture
def debit_cards() -> list[Card]:
    """List of debit cards."""
    return sample_cards(3, CardType.DEBIT)


@pytest.fixture
def user_profile():
    """Sample user profile for recommendations."""
    return sample_user_profile()


# ==============================================================================
# Mock Fixtures
# ==============================================================================


@pytest.fixture
def mock_scraper(mocker):
    """Mock the CardGorillaScraper for testing without network calls."""
    mock = mocker.patch("services.scraper.CardGorillaScraper")
    mock_instance = mock.return_value
    mock_instance.scrape_all_cards.return_value = sample_cards(10)
    mock_instance.scrape_card_detail.return_value = sample_card()
    return mock_instance


# ==============================================================================
# Performance Testing Fixtures
# ==============================================================================


@pytest.fixture
def large_data_store(data_store: DataStore) -> DataStore:
    """DataStore with large dataset for performance testing."""
    cards = sample_cards(100)
    asyncio.get_event_loop().run_until_complete(data_store.update_cards(cards))
    return data_store


# ==============================================================================
# Cleanup Fixtures
# ==============================================================================


@pytest.fixture(autouse=True)
async def cleanup():
    """Automatic cleanup after each test."""
    yield
    # Cleanup logic here if needed


# ==============================================================================
# Test Markers Configuration
# ==============================================================================


def pytest_configure(config):
    """Configure custom pytest markers."""
    config.addinivalue_line("markers", "slow: marks tests as slow")
    config.addinivalue_line("markers", "integration: marks integration tests")
    config.addinivalue_line("markers", "unit: marks unit tests")
    config.addinivalue_line("markers", "api: marks API endpoint tests")
    config.addinivalue_line("markers", "security: marks security-related tests")
    config.addinivalue_line("markers", "performance: marks performance tests")
