"""
Alfred - Cards Router
Card CRUD and listing endpoints
"""

from datetime import datetime

from fastapi import APIRouter, HTTPException, Query

from dependencies import get_data_store, get_scraper
from models import BenefitCategory, CardType, RewardType

router = APIRouter(prefix="/api", tags=["cards"])


@router.get("/cards")
async def get_cards(
    card_type: CardType | None = Query(None, description="Filter by card type"),
    reward_type: RewardType | None = Query(None, description="Filter by reward type"),
    issuer: str | None = Query(None, description="Filter by issuer"),
    max_annual_fee: int | None = Query(None, description="Maximum annual fee"),
    benefit_category: BenefitCategory | None = Query(
        None, description="Filter by benefit category"
    ),
    limit: int = Query(20, ge=1, le=100, description="Number of results"),
    offset: int = Query(0, ge=0, description="Offset for pagination"),
    sort_by: str = Query("ranking", description="Sort field"),
    sort_order: str = Query("asc", description="Sort order"),
):
    """
    Get list of cards with optional filters.
    """
    data_store = get_data_store()

    cards, total = await data_store.get_cards_filtered(
        card_type=card_type,
        reward_type=reward_type,
        issuer=issuer,
        max_annual_fee=max_annual_fee,
        benefit_category=benefit_category,
        limit=limit,
        offset=offset,
        sort_by=sort_by,
        sort_order=sort_order,
    )

    summaries = await data_store.get_summary_list(cards)

    return {
        "success": True,
        "data": {
            "cards": [s.model_dump(mode="json") for s in summaries],
            "total": total,
            "limit": limit,
            "offset": offset,
        },
        "timestamp": datetime.now().isoformat(),
    }


@router.get("/cards/top")
async def get_top_cards(
    card_type: CardType | None = Query(None, description="Filter by card type"),
    limit: int = Query(10, ge=1, le=50, description="Number of results"),
):
    """
    Get top ranked cards.
    """
    data_store = get_data_store()

    cards = await data_store.get_top_cards(card_type=card_type, limit=limit)
    summaries = await data_store.get_summary_list(cards)

    return {
        "success": True,
        "data": {
            "cards": [s.model_dump(mode="json") for s in summaries],
            "period": "weekly",
            "updated_at": data_store.last_update.isoformat() if data_store.last_update else None,
        },
        "timestamp": datetime.now().isoformat(),
    }


@router.get("/cards/search")
async def search_cards(
    q: str = Query(..., min_length=1, description="Search query"),
    limit: int = Query(20, ge=1, le=100),
):
    """Search cards by name or issuer"""
    data_store = get_data_store()

    cards = await data_store.search_cards(q, limit=limit)
    summaries = await data_store.get_summary_list(cards)

    return {
        "success": True,
        "data": {
            "cards": [s.model_dump(mode="json") for s in summaries],
            "query": q,
            "total": len(summaries),
        },
        "timestamp": datetime.now().isoformat(),
    }


@router.get("/cards/{card_id}")
async def get_card_detail(card_id: str):
    """
    Get detailed information for a specific card.
    """
    data_store = get_data_store()
    scraper = get_scraper()

    card = await data_store.get_card(card_id)

    if not card:
        # Try to fetch from scraper
        card = await scraper.scrape_card_detail(card_id)
        if card:
            await data_store.update_cards([card])

    if not card:
        raise HTTPException(status_code=404, detail=f"Card {card_id} not found")

    ranking_history = await data_store.get_ranking_history(card_id)

    return {
        "success": True,
        "data": {
            "card": card.model_dump(mode="json"),
            "ranking_history": [
                {"date": dt.isoformat(), "ranking": r} for dt, r in ranking_history
            ],
        },
        "timestamp": datetime.now().isoformat(),
    }


@router.get("/benefits")
async def get_benefit_categories():
    """Get list of available benefit categories"""
    categories = [
        {"code": "all", "name_ko": "전체", "name_en": "all"},
        {"code": "shopping", "name_ko": "쇼핑", "name_en": "shopping"},
        {"code": "mart", "name_ko": "마트/편의점", "name_en": "mart"},
        {"code": "cafe", "name_ko": "카페/베이커리", "name_en": "cafe"},
        {"code": "restaurant", "name_ko": "외식", "name_en": "restaurant"},
        {"code": "delivery", "name_ko": "배달앱", "name_en": "delivery"},
        {"code": "ott", "name_ko": "OTT/스트리밍", "name_en": "ott"},
        {"code": "saas", "name_ko": "SaaS/개발도구", "name_en": "saas"},
        {"code": "telecom", "name_ko": "통신", "name_en": "telecom"},
        {"code": "transport", "name_ko": "대중교통", "name_en": "transport"},
        {"code": "gas", "name_ko": "주유", "name_en": "gas"},
        {"code": "travel", "name_ko": "여행", "name_en": "travel"},
        {"code": "medical", "name_ko": "의료", "name_en": "medical"},
        {"code": "education", "name_ko": "교육", "name_en": "education"},
        {"code": "utility", "name_ko": "공과금", "name_en": "utility"},
        {"code": "insurance", "name_ko": "보험", "name_en": "insurance"},
        {"code": "fitness", "name_ko": "헬스/운동", "name_en": "fitness"},
        {"code": "government", "name_ko": "정부/세금", "name_en": "government"},
    ]

    return {
        "success": True,
        "data": {"categories": categories},
        "timestamp": datetime.now().isoformat(),
    }


@router.get("/issuers")
async def get_issuers():
    """Get list of card issuers"""
    data_store = get_data_store()
    issuers = await data_store.get_issuers()

    return {
        "success": True,
        "data": {"issuers": issuers},
        "timestamp": datetime.now().isoformat(),
    }
