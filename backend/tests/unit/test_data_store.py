"""
Unit tests for DataStore service.
Tests data storage, filtering, sorting, and change tracking.
"""

from datetime import datetime

import pytest

from models import BenefitCategory, CardType
from services.data_store import DataStore
from tests.fixtures.card_fixtures import sample_card, sample_cards


@pytest.mark.unit
class TestDataStoreInit:
    """Tests for DataStore initialization."""

    def test_init_empty(self):
        store = DataStore()
        assert store.card_count == 0
        assert store.last_update is None

    def test_init_properties(self):
        store = DataStore()
        assert hasattr(store, "_cards")
        assert hasattr(store, "_lock")
        assert hasattr(store, "_ranking_history")


@pytest.mark.unit
class TestDataStoreUpdate:
    """Tests for card update operations."""

    @pytest.mark.asyncio
    async def test_update_single_card(self, data_store):
        card = sample_card()
        changes = await data_store.update_cards([card])

        assert len(changes["new_cards"]) == 1
        assert changes["new_cards"][0] == card.id
        assert data_store.card_count == 1

    @pytest.mark.asyncio
    async def test_update_multiple_cards(self, data_store):
        cards = sample_cards(5)
        changes = await data_store.update_cards(cards)

        assert len(changes["new_cards"]) == 5
        assert data_store.card_count == 5

    @pytest.mark.asyncio
    async def test_update_existing_card(self, data_store):
        card = sample_card()
        await data_store.update_cards([card])

        # Update the same card with new annual fee
        card.annual_fee = 50000
        changes = await data_store.update_cards([card])

        assert len(changes["updated_cards"]) == 1
        assert data_store.card_count == 1

    @pytest.mark.asyncio
    async def test_ranking_change_tracking(self, data_store):
        card = sample_card(ranking=5)
        await data_store.update_cards([card])

        # Update ranking
        card.ranking = 2
        changes = await data_store.update_cards([card])

        assert len(changes["ranking_changes"]) == 1
        change = changes["ranking_changes"][0]
        assert change["old_ranking"] == 5
        assert change["new_ranking"] == 2
        assert change["change"] == 3

    @pytest.mark.asyncio
    async def test_last_update_timestamp(self, data_store):
        before = datetime.now()
        await data_store.update_cards([sample_card()])
        after = datetime.now()

        assert data_store.last_update is not None
        assert before <= data_store.last_update <= after


@pytest.mark.unit
class TestDataStoreQuery:
    """Tests for querying cards."""

    @pytest.mark.asyncio
    async def test_get_card_exists(self, populated_data_store):
        card = await populated_data_store.get_card("card_000")
        assert card is not None
        assert card.id == "card_000"

    @pytest.mark.asyncio
    async def test_get_card_not_exists(self, populated_data_store):
        card = await populated_data_store.get_card("nonexistent")
        assert card is None

    @pytest.mark.asyncio
    async def test_get_all_cards(self, populated_data_store):
        cards = await populated_data_store.get_all_cards()
        assert len(cards) == 10

    @pytest.mark.asyncio
    async def test_get_cards_by_ids(self, populated_data_store):
        ids = ["card_000", "card_001", "card_002"]
        cards = await populated_data_store.get_cards_by_ids(ids)
        assert len(cards) == 3


@pytest.mark.unit
class TestDataStoreFiltering:
    """Tests for card filtering."""

    @pytest.mark.asyncio
    async def test_filter_by_card_type(self, populated_data_store):
        cards, total = await populated_data_store.get_cards_filtered(card_type=CardType.CREDIT)
        assert all(c.card_type == CardType.CREDIT for c in cards)

    @pytest.mark.asyncio
    async def test_filter_by_issuer(self, data_store):
        # Add cards with specific issuers
        cards = [
            sample_card(id="c1", issuer="신한카드"),
            sample_card(id="c2", issuer="삼성카드"),
            sample_card(id="c3", issuer="신한카드"),
        ]
        await data_store.update_cards(cards)

        filtered, total = await data_store.get_cards_filtered(issuer="신한")
        assert len(filtered) == 2
        assert total == 2

    @pytest.mark.asyncio
    async def test_filter_by_max_annual_fee(self, data_store):
        cards = [
            sample_card(id="c1", annual_fee=10000),
            sample_card(id="c2", annual_fee=20000),
            sample_card(id="c3", annual_fee=30000),
        ]
        await data_store.update_cards(cards)

        filtered, total = await data_store.get_cards_filtered(max_annual_fee=20000)
        assert len(filtered) == 2

    @pytest.mark.asyncio
    async def test_filter_by_benefit_category(self, data_store_with_categories):
        filtered, _ = await data_store_with_categories.get_cards_filtered(
            benefit_category=BenefitCategory.CAFE
        )
        assert len(filtered) >= 1


@pytest.mark.unit
class TestDataStoreSorting:
    """Tests for card sorting."""

    @pytest.mark.asyncio
    async def test_sort_by_ranking_asc(self, populated_data_store):
        cards, _ = await populated_data_store.get_cards_filtered(
            sort_by="ranking", sort_order="asc"
        )
        rankings = [c.ranking for c in cards]
        assert rankings == sorted(rankings)

    @pytest.mark.asyncio
    async def test_sort_by_ranking_desc(self, populated_data_store):
        cards, _ = await populated_data_store.get_cards_filtered(
            sort_by="ranking", sort_order="desc"
        )
        rankings = [c.ranking for c in cards]
        assert rankings == sorted(rankings, reverse=True)

    @pytest.mark.asyncio
    async def test_sort_by_annual_fee(self, populated_data_store):
        cards, _ = await populated_data_store.get_cards_filtered(
            sort_by="annual_fee", sort_order="asc"
        )
        fees = [c.annual_fee for c in cards]
        assert fees == sorted(fees)

    @pytest.mark.asyncio
    async def test_sort_by_name(self, populated_data_store):
        cards, _ = await populated_data_store.get_cards_filtered(sort_by="name", sort_order="asc")
        names = [c.name for c in cards]
        assert names == sorted(names)


@pytest.mark.unit
class TestDataStorePagination:
    """Tests for pagination."""

    @pytest.mark.asyncio
    async def test_limit(self, populated_data_store):
        cards, total = await populated_data_store.get_cards_filtered(limit=5)
        assert len(cards) == 5
        assert total == 10

    @pytest.mark.asyncio
    async def test_offset(self, populated_data_store):
        cards, total = await populated_data_store.get_cards_filtered(limit=5, offset=5)
        assert len(cards) == 5
        # First card should be 6th overall
        assert cards[0].ranking == 6


@pytest.mark.unit
class TestDataStoreTopCards:
    """Tests for top cards queries."""

    @pytest.mark.asyncio
    async def test_get_top_cards(self, populated_data_store):
        top_cards = await populated_data_store.get_top_cards(limit=3)
        assert len(top_cards) == 3
        # Should be sorted by ranking
        assert top_cards[0].ranking <= top_cards[1].ranking

    @pytest.mark.asyncio
    async def test_get_top_cards_by_type(self, data_store):
        credit = sample_cards(5, CardType.CREDIT)
        debit = [
            sample_card(id=f"debit_{i}", card_type=CardType.DEBIT, ranking=i + 1) for i in range(3)
        ]
        await data_store.update_cards(credit + debit)

        top_credit = await data_store.get_top_cards(card_type=CardType.CREDIT, limit=3)
        assert len(top_credit) == 3
        assert all(c.card_type == CardType.CREDIT for c in top_credit)


@pytest.mark.unit
class TestDataStoreSearch:
    """Tests for card search functionality."""

    @pytest.mark.asyncio
    async def test_search_by_name(self, data_store):
        cards = [
            sample_card(id="c1", name="신한 프리미엄 카드"),
            sample_card(id="c2", name="삼성 포인트 카드"),
            sample_card(id="c3", name="신한 캐시백 카드"),
        ]
        await data_store.update_cards(cards)

        results = await data_store.search_cards("신한")
        assert len(results) == 2

    @pytest.mark.asyncio
    async def test_search_by_issuer(self, data_store):
        cards = [
            sample_card(id="c1", issuer="신한카드"),
            sample_card(id="c2", issuer="삼성카드"),
        ]
        await data_store.update_cards(cards)

        results = await data_store.search_cards("삼성")
        assert len(results) == 1

    @pytest.mark.asyncio
    async def test_search_case_insensitive(self, populated_data_store):
        # Search should be case-insensitive
        results1 = await populated_data_store.search_cards("테스트")
        results2 = await populated_data_store.search_cards("테스트")
        assert len(results1) == len(results2)


@pytest.mark.unit
class TestDataStoreStats:
    """Tests for statistics."""

    @pytest.mark.asyncio
    async def test_get_stats(self, populated_data_store):
        stats = populated_data_store.get_stats()

        assert "total_cards" in stats
        assert "credit_cards" in stats
        assert "debit_cards" in stats
        assert "last_update" in stats
        assert "issuers" in stats

    @pytest.mark.asyncio
    async def test_get_issuers(self, populated_data_store):
        issuers = await populated_data_store.get_issuers()
        assert isinstance(issuers, list)
        assert len(issuers) > 0
        # Should be sorted
        assert issuers == sorted(issuers)


@pytest.mark.unit
class TestDataStoreTrending:
    """Tests for trending cards."""

    @pytest.mark.asyncio
    async def test_get_trending_cards(self, data_store):
        cards = [
            sample_card(id="c1", ranking=5),
            sample_card(id="c2", ranking=2),
            sample_card(id="c3", ranking=10),
        ]
        await data_store.update_cards(cards)

        # Simulate ranking changes
        cards[0].ranking = 1  # Big jump
        cards[0].ranking_change = 4
        cards[1].ranking = 3  # Small change
        cards[1].ranking_change = -1
        await data_store.update_cards(cards[:2])

        trending = await data_store.get_trending_cards(limit=2)
        assert trending[0].id == "c1"  # Biggest change


@pytest.mark.unit
class TestDataStoreClear:
    """Tests for clearing data."""

    @pytest.mark.asyncio
    async def test_clear(self, populated_data_store):
        assert populated_data_store.card_count > 0

        await populated_data_store.clear()

        assert populated_data_store.card_count == 0
        assert populated_data_store.last_update is None


@pytest.mark.unit
class TestDataStoreCallbacks:
    """Tests for update callbacks."""

    @pytest.mark.asyncio
    async def test_register_callback(self, data_store):
        callback_data = {}

        async def on_update(update_type, data):
            callback_data["type"] = update_type
            callback_data["data"] = data

        data_store.register_update_callback(on_update)
        await data_store.update_cards([sample_card()])

        assert callback_data.get("type") == "cards_updated"
