"""
Alfred - Recommendations Router
Card recommendation and comparison endpoints
"""

from datetime import datetime

from fastapi import APIRouter, HTTPException

from dependencies import get_data_store, get_recommendation_engine
from models import CompareRequest, RecommendRequest

router = APIRouter(prefix="/api", tags=["recommendations"])


@router.post("/recommend")
async def get_recommendations(request: RecommendRequest):
    """
    Get card recommendations based on user spending patterns.
    """
    data_store = get_data_store()
    recommendation_engine = get_recommendation_engine()

    cards = await data_store.get_all_cards()

    if not cards:
        raise HTTPException(
            status_code=503,
            detail="No card data available. Please try again later.",
        )

    recommendations = recommendation_engine.get_recommendations(
        cards=cards,
        user_profile=request.user_profile,
        limit=request.limit,
    )

    return {
        "success": True,
        "data": {
            "recommendations": [r.model_dump(mode="json") for r in recommendations],
            "user_profile_summary": {
                "total_monthly_spending": sum(
                    p.amount for p in request.user_profile.spending_patterns
                ),
                "categories": len(request.user_profile.spending_patterns),
            },
        },
        "timestamp": datetime.now().isoformat(),
    }


@router.post("/compare")
async def compare_cards(request: CompareRequest):
    """
    Compare multiple cards.
    """
    data_store = get_data_store()
    recommendation_engine = get_recommendation_engine()

    cards = await data_store.get_cards_by_ids(request.card_ids)

    if len(cards) < 2:
        raise HTTPException(
            status_code=400,
            detail=f"At least 2 valid cards required. Found {len(cards)}.",
        )

    comparison = recommendation_engine.compare_cards(cards)

    return {
        "success": True,
        "data": comparison,
        "timestamp": datetime.now().isoformat(),
    }


# Alternative endpoints for frontend compatibility
# These delegate to the main endpoints to avoid code duplication
@router.post("/cards/recommend")
async def get_recommendations_alt(request: RecommendRequest):
    """Alternative endpoint for recommendations (frontend compatibility)"""
    return await get_recommendations(request)


@router.post("/cards/compare")
async def compare_cards_alt(request: CompareRequest):
    """Alternative endpoint for comparing cards (frontend compatibility)"""
    return await compare_cards(request)
