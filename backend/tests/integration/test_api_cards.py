"""
Integration tests for Cards API endpoints.
Tests the /api/cards endpoints with real HTTP requests.
"""

import pytest
from httpx import AsyncClient


@pytest.mark.integration
@pytest.mark.api
class TestCardsEndpoints:
    """Integration tests for /api/cards endpoints."""

    @pytest.mark.asyncio
    async def test_get_cards_empty(self, async_client: AsyncClient):
        """Test getting cards when no data exists."""
        response = await async_client.get("/api/cards")
        assert response.status_code == 200

        data = response.json()
        assert data["success"] is True
        assert "data" in data
        assert "cards" in data["data"]

    @pytest.mark.asyncio
    async def test_get_cards_with_limit(self, async_client: AsyncClient):
        """Test cards endpoint with limit parameter."""
        response = await async_client.get("/api/cards", params={"limit": 5})
        assert response.status_code == 200

        data = response.json()
        assert len(data["data"]["cards"]) <= 5

    @pytest.mark.asyncio
    async def test_get_cards_with_offset(self, async_client: AsyncClient):
        """Test cards endpoint with offset parameter."""
        response = await async_client.get("/api/cards", params={"limit": 5, "offset": 5})
        assert response.status_code == 200

        data = response.json()
        assert data["data"]["offset"] == 5

    @pytest.mark.asyncio
    async def test_get_cards_filter_by_type(self, async_client: AsyncClient):
        """Test filtering cards by type."""
        response = await async_client.get("/api/cards", params={"card_type": "credit"})
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_cards_filter_by_issuer(self, async_client: AsyncClient):
        """Test filtering cards by issuer."""
        response = await async_client.get("/api/cards", params={"issuer": "신한"})
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_cards_sort_by_ranking(self, async_client: AsyncClient):
        """Test sorting cards by ranking."""
        response = await async_client.get(
            "/api/cards", params={"sort_by": "ranking", "sort_order": "asc"}
        )
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_cards_sort_by_annual_fee(self, async_client: AsyncClient):
        """Test sorting cards by annual fee."""
        response = await async_client.get(
            "/api/cards", params={"sort_by": "annual_fee", "sort_order": "desc"}
        )
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_cards_invalid_limit(self, async_client: AsyncClient):
        """Test cards endpoint with invalid limit."""
        response = await async_client.get("/api/cards", params={"limit": 200})
        assert response.status_code == 422  # Validation error

    @pytest.mark.asyncio
    async def test_get_cards_negative_offset(self, async_client: AsyncClient):
        """Test cards endpoint with negative offset."""
        response = await async_client.get("/api/cards", params={"offset": -1})
        assert response.status_code == 422  # Validation error


@pytest.mark.integration
@pytest.mark.api
class TestTopCardsEndpoint:
    """Integration tests for /api/cards/top endpoint."""

    @pytest.mark.asyncio
    async def test_get_top_cards(self, async_client: AsyncClient):
        """Test getting top cards."""
        response = await async_client.get("/api/cards/top")
        assert response.status_code == 200

        data = response.json()
        assert data["success"] is True
        assert "cards" in data["data"]

    @pytest.mark.asyncio
    async def test_get_top_cards_with_limit(self, async_client: AsyncClient):
        """Test getting top cards with limit."""
        response = await async_client.get("/api/cards/top", params={"limit": 5})
        assert response.status_code == 200

        data = response.json()
        assert len(data["data"]["cards"]) <= 5

    @pytest.mark.asyncio
    async def test_get_top_cards_by_type(self, async_client: AsyncClient):
        """Test getting top cards filtered by type."""
        response = await async_client.get("/api/cards/top", params={"card_type": "credit"})
        assert response.status_code == 200


@pytest.mark.integration
@pytest.mark.api
class TestSearchEndpoint:
    """Integration tests for /api/cards/search endpoint."""

    @pytest.mark.asyncio
    async def test_search_cards(self, async_client: AsyncClient):
        """Test searching cards."""
        response = await async_client.get("/api/cards/search", params={"q": "테스트"})
        assert response.status_code == 200

        data = response.json()
        assert data["success"] is True
        assert "cards" in data["data"]
        assert data["data"]["query"] == "테스트"

    @pytest.mark.asyncio
    async def test_search_cards_empty_query(self, async_client: AsyncClient):
        """Test searching with empty query."""
        response = await async_client.get("/api/cards/search", params={"q": ""})
        assert response.status_code == 422  # Validation error

    @pytest.mark.asyncio
    async def test_search_cards_with_limit(self, async_client: AsyncClient):
        """Test searching with limit."""
        response = await async_client.get("/api/cards/search", params={"q": "카드", "limit": 3})
        assert response.status_code == 200


@pytest.mark.integration
@pytest.mark.api
class TestCardDetailEndpoint:
    """Integration tests for /api/cards/{card_id} endpoint."""

    @pytest.mark.asyncio
    async def test_get_card_not_found(self, async_client: AsyncClient):
        """Test getting non-existent card."""
        response = await async_client.get("/api/cards/nonexistent_card_id")
        assert response.status_code == 404


@pytest.mark.integration
@pytest.mark.api
class TestBenefitsEndpoint:
    """Integration tests for /api/benefits endpoint."""

    @pytest.mark.asyncio
    async def test_get_benefit_categories(self, async_client: AsyncClient):
        """Test getting benefit categories."""
        response = await async_client.get("/api/benefits")
        assert response.status_code == 200

        data = response.json()
        assert data["success"] is True
        assert "categories" in data["data"]

        categories = data["data"]["categories"]
        assert len(categories) == 18

        # Verify structure
        for cat in categories:
            assert "code" in cat
            assert "name_ko" in cat
            assert "name_en" in cat


@pytest.mark.integration
@pytest.mark.api
class TestIssuersEndpoint:
    """Integration tests for /api/issuers endpoint."""

    @pytest.mark.asyncio
    async def test_get_issuers(self, async_client: AsyncClient):
        """Test getting issuers."""
        response = await async_client.get("/api/issuers")
        assert response.status_code == 200

        data = response.json()
        assert data["success"] is True
        assert "issuers" in data["data"]
        assert isinstance(data["data"]["issuers"], list)


@pytest.mark.integration
@pytest.mark.api
class TestHealthEndpoint:
    """Integration tests for /health endpoint."""

    @pytest.mark.asyncio
    async def test_health_check(self, async_client: AsyncClient):
        """Test health check endpoint."""
        response = await async_client.get("/health")
        assert response.status_code == 200

        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "stats" in data


@pytest.mark.integration
@pytest.mark.api
class TestResponseFormat:
    """Tests for consistent API response format."""

    @pytest.mark.asyncio
    async def test_success_response_format(self, async_client: AsyncClient):
        """Verify successful responses follow the standard format."""
        response = await async_client.get("/api/cards")
        data = response.json()

        assert "success" in data
        assert "data" in data
        assert "timestamp" in data

    @pytest.mark.asyncio
    async def test_error_response_format(self, async_client: AsyncClient):
        """Verify error responses follow the standard format."""
        response = await async_client.get("/api/cards/nonexistent")
        data = response.json()

        assert "success" in data or "error" in data
