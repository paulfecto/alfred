"""
Alfred - Rankings Router
Card ranking endpoints
"""

from datetime import datetime

from fastapi import APIRouter, Query

from dependencies import get_data_store
from models import BenefitCategory, CardType

router = APIRouter(prefix="/api/rankings", tags=["rankings"])


@router.get("")
async def get_rankings(
    card_type: CardType | None = Query(None, description="Filter by card type"),
):
    """
    Get current card rankings.
    """
    data_store = get_data_store()
    rankings = {}

    if card_type is None or card_type == CardType.CREDIT:
        credit_cards = await data_store.get_top_cards(CardType.CREDIT, limit=100)
        rankings["credit"] = {
            "card_type": CardType.CREDIT.value,
            "period": "weekly",
            "updated_at": data_store.last_update.isoformat() if data_store.last_update else None,
            "rankings": [
                {
                    "rank": i + 1,
                    "card": (await data_store.get_summary_list([c]))[0].model_dump(mode="json"),
                }
                for i, c in enumerate(credit_cards)
            ],
        }

    if card_type is None or card_type == CardType.DEBIT:
        debit_cards = await data_store.get_top_cards(CardType.DEBIT, limit=100)
        rankings["debit"] = {
            "card_type": CardType.DEBIT.value,
            "period": "weekly",
            "updated_at": data_store.last_update.isoformat() if data_store.last_update else None,
            "rankings": [
                {
                    "rank": i + 1,
                    "card": (await data_store.get_summary_list([c]))[0].model_dump(mode="json"),
                }
                for i, c in enumerate(debit_cards)
            ],
        }

    return {
        "success": True,
        "data": rankings,
        "timestamp": datetime.now().isoformat(),
    }


@router.get("/credit")
async def get_credit_rankings(
    limit: int = Query(100, ge=1, le=100),
):
    """Get credit card rankings"""
    data_store = get_data_store()

    credit_cards = await data_store.get_top_cards(CardType.CREDIT, limit=limit)
    summaries = await data_store.get_summary_list(credit_cards)

    return {
        "success": True,
        "data": {
            "card_type": "credit",
            "period": "weekly",
            "updated_at": data_store.last_update.isoformat() if data_store.last_update else None,
            "rankings": [s.model_dump(mode="json") for s in summaries],
        },
        "timestamp": datetime.now().isoformat(),
    }


@router.get("/debit")
async def get_debit_rankings(
    limit: int = Query(100, ge=1, le=100),
):
    """Get debit card rankings"""
    data_store = get_data_store()

    debit_cards = await data_store.get_top_cards(CardType.DEBIT, limit=limit)
    summaries = await data_store.get_summary_list(debit_cards)

    return {
        "success": True,
        "data": {
            "card_type": "debit",
            "period": "weekly",
            "updated_at": data_store.last_update.isoformat() if data_store.last_update else None,
            "rankings": [s.model_dump(mode="json") for s in summaries],
        },
        "timestamp": datetime.now().isoformat(),
    }


@router.get("/trending")
async def get_trending_cards(
    limit: int = Query(10, ge=1, le=50),
):
    """Get trending cards (biggest ranking changes)"""
    data_store = get_data_store()

    cards = await data_store.get_trending_cards(limit=limit)
    summaries = await data_store.get_summary_list(cards)

    return {
        "success": True,
        "data": {
            "cards": [s.model_dump(mode="json") for s in summaries],
            "updated_at": data_store.last_update.isoformat() if data_store.last_update else None,
        },
        "timestamp": datetime.now().isoformat(),
    }


@router.get("/category/{category}")
async def get_rankings_by_category(
    category: BenefitCategory,
    limit: int = Query(10, ge=1, le=50),
):
    """Get card rankings for a specific benefit category"""
    data_store = get_data_store()

    cards = await data_store.get_cards_by_category(category, limit=limit)
    summaries = await data_store.get_summary_list(cards)

    return {
        "success": True,
        "data": {
            "category": category.value,
            "cards": [s.model_dump(mode="json") for s in summaries],
            "updated_at": data_store.last_update.isoformat() if data_store.last_update else None,
        },
        "timestamp": datetime.now().isoformat(),
    }
