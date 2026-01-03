"""
Alfred - Recommendation Engine
Calculates card recommendations based on user spending patterns
"""

import logging

from models import (
    BenefitCategory,
    Card,
    CardRecommendation,
    CardSummary,
    SpendingPattern,
    UserProfile,
)

logger = logging.getLogger(__name__)


class RecommendationEngine:
    """Engine for calculating card recommendations based on spending patterns"""

    # Category weights for scoring (importance multiplier)
    CATEGORY_WEIGHTS = {
        BenefitCategory.SHOPPING: 1.2,
        BenefitCategory.MART: 1.3,
        BenefitCategory.CAFE: 1.0,
        BenefitCategory.RESTAURANT: 1.1,
        BenefitCategory.DELIVERY: 1.2,
        BenefitCategory.OTT: 0.9,
        BenefitCategory.SAAS: 0.9,  # SaaS/개발도구
        BenefitCategory.TELECOM: 1.0,
        BenefitCategory.TRANSPORT: 1.4,
        BenefitCategory.GAS: 1.3,
        BenefitCategory.TRAVEL: 1.1,
        BenefitCategory.MEDICAL: 1.0,
        BenefitCategory.EDUCATION: 1.0,
        BenefitCategory.UTILITY: 1.1,
        BenefitCategory.INSURANCE: 1.0,  # 보험
        BenefitCategory.FITNESS: 0.9,  # 헬스/운동
        BenefitCategory.GOVERNMENT: 1.2,  # 정부/세금
    }

    # Annual fee tiers for scoring adjustment
    FEE_TIERS = [
        (0, 1.2),  # Free cards get bonus
        (10000, 1.1),  # Low fee cards
        (30000, 1.0),  # Standard cards
        (50000, 0.9),  # Medium fee
        (100000, 0.8),  # High fee
        (200000, 0.6),  # Premium cards
    ]

    def __init__(self):
        pass

    def calculate_benefit_value(
        self,
        card: Card,
        spending_patterns: list[SpendingPattern],
    ) -> tuple[int, list[BenefitCategory]]:
        """
        Calculate estimated monthly benefit value for a card based on spending.
        Returns (estimated_benefit, matching_categories)
        """
        total_benefit = 0
        matching_categories = []

        for pattern in spending_patterns:
            category = pattern.category
            monthly_spend = pattern.amount

            # Find matching benefits
            for benefit in card.benefits:
                if benefit.category == category or benefit.category == BenefitCategory.ALL:
                    if category not in matching_categories:
                        matching_categories.append(category)

                    # Calculate benefit value
                    if benefit.discount_rate:
                        category_benefit = int(monthly_spend * (benefit.discount_rate / 100))
                    elif benefit.discount_amount:
                        # Fixed amount per transaction
                        category_benefit = benefit.discount_amount * pattern.frequency
                    else:
                        continue

                    # Apply max discount cap if exists
                    if benefit.max_discount:
                        category_benefit = min(category_benefit, benefit.max_discount)

                    total_benefit += category_benefit

        # Subtract monthly portion of annual fee
        monthly_fee = card.annual_fee / 12
        net_benefit = max(0, total_benefit - monthly_fee)

        return int(net_benefit), matching_categories

    def calculate_card_score(
        self,
        card: Card,
        user_profile: UserProfile,
    ) -> tuple[float, int, list[BenefitCategory], str]:
        """
        Calculate recommendation score for a card.
        Returns (score, estimated_benefit, matching_categories, reason)
        """
        score = 0.0
        reasons = []

        # Base score from ranking (if available)
        if card.ranking:
            ranking_score = max(0, (101 - card.ranking)) / 100 * 30
            score += ranking_score

        # Calculate benefit value
        estimated_benefit, matching_categories = self.calculate_benefit_value(
            card, user_profile.spending_patterns
        )

        # Benefit value score (up to 40 points)
        if estimated_benefit > 0:
            # Normalize benefit (assume max reasonable monthly benefit is 100,000 KRW)
            benefit_score = min(estimated_benefit / 100000 * 40, 40)
            score += benefit_score
            reasons.append(f"월 예상 혜택 {estimated_benefit:,}원")

        # Category match score (up to 20 points)
        if matching_categories:
            coverage = (
                len(matching_categories) / len(user_profile.spending_patterns)
                if user_profile.spending_patterns
                else 0
            )
            coverage_score = coverage * 20
            score += coverage_score

            # Apply category weights
            for cat in matching_categories:
                weight = self.CATEGORY_WEIGHTS.get(cat, 1.0)
                score *= 1 + (weight - 1) * 0.1

            reasons.append(f"{len(matching_categories)}개 소비 카테고리 매칭")

        # Annual fee consideration
        if user_profile.max_annual_fee is not None:
            if card.annual_fee > user_profile.max_annual_fee:
                score *= 0.5
                reasons.append("연회비 기준 초과")
            elif card.annual_fee == 0:
                score *= 1.1
                reasons.append("연회비 무료")

        # Fee tier adjustment
        for fee_limit, multiplier in self.FEE_TIERS:
            if card.annual_fee <= fee_limit:
                score *= multiplier
                break

        # Card type preference
        if user_profile.preferred_card_type:
            if card.card_type == user_profile.preferred_card_type:
                score *= 1.1
            else:
                score *= 0.8

        # Issuer preference
        if user_profile.preferred_issuers and card.issuer in user_profile.preferred_issuers:
            score *= 1.15
            reasons.append("선호 카드사")

        # Spending requirement consideration
        total_spending = sum(p.amount for p in user_profile.spending_patterns)
        if card.spending_requirement > 0:
            if total_spending >= card.spending_requirement:
                reasons.append("전월실적 조건 충족")
            else:
                shortfall = card.spending_requirement - total_spending
                penalty = min(shortfall / card.spending_requirement, 0.5)
                score *= 1 - penalty
                reasons.append(f"전월실적 {shortfall:,}원 부족")

        # Normalize score to 0-100
        score = min(max(score, 0), 100)

        # Generate recommendation reason
        reason = ", ".join(reasons) if reasons else "기본 추천 카드"

        return score, estimated_benefit, matching_categories, reason

    def get_recommendations(
        self,
        cards: list[Card],
        user_profile: UserProfile,
        limit: int = 5,
    ) -> list[CardRecommendation]:
        """
        Get card recommendations for a user profile.
        """
        if not user_profile.spending_patterns:
            # If no spending patterns, return top-ranked cards
            sorted_cards = sorted(cards, key=lambda c: c.ranking or 999)[:limit]
            return [
                CardRecommendation(
                    card=self._card_to_summary(card),
                    score=50.0,
                    estimated_monthly_benefit=0,
                    matching_categories=[],
                    recommendation_reason="소비 패턴 정보 없음 - 인기 카드 추천",
                )
                for card in sorted_cards
            ]

        # Calculate scores for all cards
        scored_cards = []
        for card in cards:
            try:
                score, benefit, categories, reason = self.calculate_card_score(card, user_profile)
                scored_cards.append(
                    {
                        "card": card,
                        "score": score,
                        "benefit": benefit,
                        "categories": categories,
                        "reason": reason,
                    }
                )
            except Exception as e:
                logger.warning(f"Error scoring card {card.id}: {e}")
                continue

        # Sort by score
        scored_cards.sort(key=lambda x: x["score"], reverse=True)

        # Create recommendations
        recommendations = []
        for item in scored_cards[:limit]:
            recommendations.append(
                CardRecommendation(
                    card=self._card_to_summary(item["card"]),
                    score=round(item["score"], 1),
                    estimated_monthly_benefit=item["benefit"],
                    matching_categories=item["categories"],
                    recommendation_reason=item["reason"],
                )
            )

        return recommendations

    def compare_cards(
        self,
        cards: list[Card],
        spending_patterns: list[SpendingPattern] | None = None,
    ) -> dict:
        """
        Compare multiple cards and return comparison matrix.
        """
        if len(cards) < 2:
            return {}

        comparison = {
            "cards": [self._card_to_summary(c) for c in cards],
            "comparison_matrix": {},
            "winner_by_category": {},
            "overall_recommendation": None,
        }

        # Compare annual fees
        comparison["comparison_matrix"]["annual_fee"] = {card.id: card.annual_fee for card in cards}
        min_fee_card = min(cards, key=lambda c: c.annual_fee)
        comparison["winner_by_category"]["annual_fee"] = min_fee_card.id

        # Compare by benefit categories
        all_categories = set()
        for card in cards:
            for benefit in card.benefits:
                all_categories.add(benefit.category.value)

        for category in all_categories:
            category_benefits = {}
            for card in cards:
                matching = [b for b in card.benefits if b.category.value == category]
                if matching:
                    max_rate = max(b.discount_rate or 0 for b in matching)
                    category_benefits[card.id] = max_rate

            if category_benefits:
                comparison["comparison_matrix"][category] = category_benefits
                best_card_id = max(category_benefits, key=category_benefits.get)
                comparison["winner_by_category"][category] = best_card_id

        # Calculate estimated benefits if spending patterns provided
        if spending_patterns:
            benefit_scores = {}
            for card in cards:
                benefit, _ = self.calculate_benefit_value(card, spending_patterns)
                benefit_scores[card.id] = benefit

            comparison["comparison_matrix"]["estimated_benefit"] = benefit_scores

            if benefit_scores:
                best_overall = max(benefit_scores, key=benefit_scores.get)
                comparison["overall_recommendation"] = best_overall

        return comparison

    def _card_to_summary(self, card: Card) -> CardSummary:
        """Convert Card to CardSummary"""
        return CardSummary(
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
