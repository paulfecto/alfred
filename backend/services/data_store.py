"""
Alfred - In-Memory Data Store
Thread-safe data storage with change tracking for WebSocket notifications
"""

import asyncio
import logging
from datetime import datetime

from models import (
    BenefitCategory,
    Card,
    CardSummary,
    CardType,
    RewardType,
)

logger = logging.getLogger(__name__)


class DataStore:
    """Thread-safe in-memory data store for card data"""

    def __init__(self):
        self._cards: dict[str, Card] = {}
        self._lock = asyncio.Lock()
        self._last_update: datetime | None = None
        self._update_callbacks: list = []
        self._ranking_history: dict[str, list[tuple[datetime, int]]] = {}

    @property
    def last_update(self) -> datetime | None:
        """Get last update timestamp"""
        return self._last_update

    @property
    def card_count(self) -> int:
        """Get total number of cards"""
        return len(self._cards)

    def register_update_callback(self, callback):
        """Register callback for data updates"""
        self._update_callbacks.append(callback)

    async def _notify_update(self, update_type: str, data: dict):
        """Notify all registered callbacks of data update"""
        for callback in self._update_callbacks:
            try:
                await callback(update_type, data)
            except Exception as e:
                logger.error(f"Error in update callback: {e}")

    async def update_cards(self, cards: list[Card]) -> dict:
        """Update card data and return change summary"""
        async with self._lock:
            changes = {
                "new_cards": [],
                "updated_cards": [],
                "ranking_changes": [],
            }

            for card in cards:
                old_card = self._cards.get(card.id)

                if old_card is None:
                    # New card
                    changes["new_cards"].append(card.id)
                    logger.info(f"New card added: {card.name} ({card.id})")
                else:
                    # Check for ranking change
                    if old_card.ranking != card.ranking:
                        change = (old_card.ranking or 0) - (card.ranking or 0)
                        card.ranking_change = change
                        card.previous_ranking = old_card.ranking

                        # Track ranking history
                        if card.id not in self._ranking_history:
                            self._ranking_history[card.id] = []
                        self._ranking_history[card.id].append((datetime.now(), card.ranking))
                        # Keep only last 30 entries
                        self._ranking_history[card.id] = self._ranking_history[card.id][-30:]

                        changes["ranking_changes"].append(
                            {
                                "card_id": card.id,
                                "card_name": card.name,
                                "old_ranking": old_card.ranking,
                                "new_ranking": card.ranking,
                                "change": change,
                            }
                        )

                    # Check for other updates
                    if old_card.annual_fee != card.annual_fee or old_card.benefits != card.benefits:
                        changes["updated_cards"].append(card.id)

                # Store updated card
                card.updated_at = datetime.now()
                self._cards[card.id] = card

            self._last_update = datetime.now()

            # Notify callbacks if there are changes
            if any(changes.values()):
                await self._notify_update("cards_updated", changes)

            logger.info(
                f"Data store updated: {len(changes['new_cards'])} new, "
                f"{len(changes['updated_cards'])} updated, "
                f"{len(changes['ranking_changes'])} ranking changes"
            )

            return changes

    async def get_card(self, card_id: str) -> Card | None:
        """Get a single card by ID"""
        return self._cards.get(card_id)

    async def get_all_cards(self) -> list[Card]:
        """Get all cards"""
        return list(self._cards.values())

    async def get_cards_filtered(
        self,
        card_type: CardType | None = None,
        reward_type: RewardType | None = None,
        issuer: str | None = None,
        max_annual_fee: int | None = None,
        benefit_category: BenefitCategory | None = None,
        limit: int = 20,
        offset: int = 0,
        sort_by: str = "ranking",
        sort_order: str = "asc",
    ) -> tuple[list[Card], int]:
        """Get filtered and sorted cards with total count"""

        cards = list(self._cards.values())

        # Apply filters
        if card_type:
            cards = [c for c in cards if c.card_type == card_type]

        if reward_type:
            cards = [c for c in cards if c.reward_type == reward_type]

        if issuer:
            cards = [c for c in cards if issuer.lower() in c.issuer.lower()]

        if max_annual_fee is not None:
            cards = [c for c in cards if c.annual_fee <= max_annual_fee]

        if benefit_category and benefit_category != BenefitCategory.ALL:
            cards = [c for c in cards if any(b.category == benefit_category for b in c.benefits)]

        total = len(cards)

        # Sort
        reverse = sort_order.lower() == "desc"

        if sort_by == "ranking":
            cards.sort(key=lambda c: c.ranking or 999, reverse=reverse)
        elif sort_by == "annual_fee":
            cards.sort(key=lambda c: c.annual_fee, reverse=reverse)
        elif sort_by == "name":
            cards.sort(key=lambda c: c.name, reverse=reverse)
        elif sort_by == "ranking_change":
            cards.sort(key=lambda c: c.ranking_change, reverse=not reverse)

        # Paginate
        cards = cards[offset : offset + limit]

        return cards, total

    async def get_top_cards(
        self,
        card_type: CardType | None = None,
        limit: int = 10,
    ) -> list[Card]:
        """Get top ranked cards"""
        cards = list(self._cards.values())

        if card_type:
            cards = [c for c in cards if c.card_type == card_type]

        # Sort by ranking
        cards.sort(key=lambda c: c.ranking or 999)

        return cards[:limit]

    async def get_cards_by_category(
        self,
        category: BenefitCategory,
        limit: int = 10,
    ) -> list[Card]:
        """Get top cards for a specific benefit category"""
        cards = list(self._cards.values())

        if category != BenefitCategory.ALL:
            # Filter by category and sort by relevance (benefit discount rate)
            def category_score(card: Card) -> float:
                category_benefits = [b for b in card.benefits if b.category == category]
                if not category_benefits:
                    return 0
                return max(b.discount_rate or 0 for b in category_benefits)

            cards = [c for c in cards if category_score(c) > 0]
            cards.sort(key=category_score, reverse=True)
        else:
            cards.sort(key=lambda c: c.ranking or 999)

        return cards[:limit]

    async def get_ranking_history(self, card_id: str) -> list[tuple[datetime, int]]:
        """Get ranking history for a card"""
        return self._ranking_history.get(card_id, [])

    async def get_cards_by_ids(self, card_ids: list[str]) -> list[Card]:
        """Get multiple cards by IDs"""
        return [self._cards[cid] for cid in card_ids if cid in self._cards]

    async def get_summary_list(self, cards: list[Card]) -> list[CardSummary]:
        """Convert cards to summary format"""
        return [
            CardSummary(
                id=card.id,
                name=card.name,
                issuer=card.issuer,
                image_url=card.image_url,
                annual_fee=card.annual_fee,
                card_type=card.card_type,
                reward_type=card.reward_type,
                ranking=card.ranking,
                ranking_change=card.ranking_change,
            )
            for card in cards
        ]

    async def get_issuers(self) -> list[str]:
        """Get list of unique issuers"""
        issuers = set()
        for card in self._cards.values():
            if card.issuer:
                issuers.add(card.issuer)
        return sorted(issuers)

    async def clear(self):
        """Clear all data"""
        async with self._lock:
            self._cards.clear()
            self._ranking_history.clear()
            self._last_update = None
            logger.info("Data store cleared")

    def get_stats(self) -> dict:
        """Get data store statistics"""
        cards = list(self._cards.values())

        credit_cards = [c for c in cards if c.card_type == CardType.CREDIT]
        debit_cards = [c for c in cards if c.card_type == CardType.DEBIT]

        return {
            "total_cards": len(cards),
            "credit_cards": len(credit_cards),
            "debit_cards": len(debit_cards),
            "last_update": self._last_update.isoformat() if self._last_update else None,
            "issuers": len({c.issuer for c in cards if c.issuer}),
            "cards_with_benefits": sum(1 for c in cards if c.benefits),
        }

    async def get_category_distribution(self) -> list[dict]:
        """Get distribution of cards by benefit category"""
        category_counts = {}

        for card in self._cards.values():
            for benefit in card.benefits:
                cat = benefit.category.value
                category_counts[cat] = category_counts.get(cat, 0) + 1

        return [
            {"category": cat, "count": count}
            for cat, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True)
        ]

    async def get_issuer_distribution(self) -> list[dict]:
        """Get distribution of cards by issuer"""
        issuer_counts = {}

        for card in self._cards.values():
            if card.issuer:
                issuer_counts[card.issuer] = issuer_counts.get(card.issuer, 0) + 1

        return [
            {"issuer": issuer, "count": count}
            for issuer, count in sorted(issuer_counts.items(), key=lambda x: x[1], reverse=True)
        ]

    async def get_trending_cards(self, limit: int = 10) -> list[Card]:
        """Get cards with biggest ranking changes"""
        cards = list(self._cards.values())

        # Sort by absolute ranking change (descending)
        cards.sort(key=lambda c: abs(c.ranking_change), reverse=True)

        return cards[:limit]

    async def search_cards(self, query: str, limit: int = 20) -> list[Card]:
        """Search cards by name or issuer"""
        query_lower = query.lower()
        matching_cards = []

        for card in self._cards.values():
            if query_lower in card.name.lower() or query_lower in card.issuer.lower():
                matching_cards.append(card)

        # Sort by ranking
        matching_cards.sort(key=lambda c: c.ranking or 999)

        return matching_cards[:limit]
