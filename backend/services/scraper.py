"""
Alfred - Card Gorilla API Scraper Service
Fetches card data from Card Gorilla's public API
"""

import asyncio
import contextlib
import json
import logging
import re
from datetime import datetime
from typing import Any

import httpx

from bs4 import BeautifulSoup

from models import (
    Benefit,
    BenefitCategory,
    Card,
    CardType,
    RewardType,
)

logger = logging.getLogger(__name__)


class CardGorillaScraper:
    """Scraper for Card Gorilla API"""

    # API Base URL (discovered from network inspection)
    API_BASE_URL = "https://api.card-gorilla.com:8080"
    WEB_BASE_URL = "https://www.card-gorilla.com"

    # API endpoints
    API_ENDPOINTS = {
        "credit_ranking": "/v1/charts/ranking?term=weekly&card_gb=CRD&limit=100&chart=top100",
        "debit_ranking": "/v1/charts/ranking?term=weekly&card_gb=CHK&limit=100&chart=check100",
        "card_corps": "/v1/card_corps",
        "card_detail": "/v1/cards/",  # + card_idx
    }

    # Benefit category mapping (Korean to enum)
    BENEFIT_CATEGORY_MAP = {
        # Shopping
        "쇼핑": BenefitCategory.SHOPPING,
        "생활": BenefitCategory.SHOPPING,
        # Mart
        "마트": BenefitCategory.MART,
        "편의점": BenefitCategory.MART,
        # Cafe
        "카페": BenefitCategory.CAFE,
        "베이커리": BenefitCategory.CAFE,
        "커피": BenefitCategory.CAFE,
        # Restaurant
        "외식": BenefitCategory.RESTAURANT,
        "음식점": BenefitCategory.RESTAURANT,
        # Delivery
        "배달": BenefitCategory.DELIVERY,
        # OTT/Streaming
        "OTT": BenefitCategory.OTT,
        "스트리밍": BenefitCategory.OTT,
        "디지털": BenefitCategory.OTT,
        # SaaS/Developer Tools
        "SaaS": BenefitCategory.SAAS,
        "구독": BenefitCategory.SAAS,
        "클라우드": BenefitCategory.SAAS,
        # Telecom
        "통신": BenefitCategory.TELECOM,
        "휴대폰": BenefitCategory.TELECOM,
        # Transport
        "대중교통": BenefitCategory.TRANSPORT,
        "교통": BenefitCategory.TRANSPORT,
        "택시": BenefitCategory.TRANSPORT,
        # Gas
        "주유": BenefitCategory.GAS,
        "주유소": BenefitCategory.GAS,
        # Travel
        "여행": BenefitCategory.TRAVEL,
        "항공": BenefitCategory.TRAVEL,
        "호텔": BenefitCategory.TRAVEL,
        # Medical
        "의료": BenefitCategory.MEDICAL,
        "병원": BenefitCategory.MEDICAL,
        "약국": BenefitCategory.MEDICAL,
        # Education
        "교육": BenefitCategory.EDUCATION,
        "학원": BenefitCategory.EDUCATION,
        # Utility
        "공과금": BenefitCategory.UTILITY,
        "전기": BenefitCategory.UTILITY,
        "가스비": BenefitCategory.UTILITY,
        # Insurance
        "보험": BenefitCategory.INSURANCE,
        "자동차보험": BenefitCategory.INSURANCE,
        # Fitness
        "헬스": BenefitCategory.FITNESS,
        "피트니스": BenefitCategory.FITNESS,
        "운동": BenefitCategory.FITNESS,
        "스포츠": BenefitCategory.FITNESS,
        # Government
        "세금": BenefitCategory.GOVERNMENT,
        "국세": BenefitCategory.GOVERNMENT,
        "정부": BenefitCategory.GOVERNMENT,
        # Generic
        "할인": BenefitCategory.ALL,
        "적립": BenefitCategory.ALL,
        "선택형": BenefitCategory.ALL,
    }

    # Issuer mapping
    ISSUER_MAP = {
        "삼성": "삼성카드",
        "신한": "신한카드",
        "현대": "현대카드",
        "롯데": "롯데카드",
        "국민": "KB국민카드",
        "KB": "KB국민카드",
        "하나": "하나카드",
        "우리": "우리카드",
        "BC": "BC카드",
        "NH": "NH농협카드",
        "농협": "NH농협카드",
        "기업": "IBK기업은행",
        "IBK": "IBK기업은행",
        "카카오": "카카오뱅크",
        "토스": "토스뱅크",
    }

    def __init__(self, timeout: int = 30):
        """Initialize scraper with configurable timeout"""
        self.timeout = timeout
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
            "Origin": "https://www.card-gorilla.com",
            "Referer": "https://www.card-gorilla.com/",
        }
        self._client: httpx.AsyncClient | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        """Get or create async HTTP client"""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                timeout=self.timeout,
                headers=self.headers,
                follow_redirects=True,
                verify=True,
            )
        return self._client

    async def close(self):
        """Close the HTTP client"""
        if self._client and not self._client.is_closed:
            await self._client.aclose()

    async def _fetch_api(self, endpoint: str) -> Any | None:
        """Fetch data from the API and return JSON"""
        try:
            client = await self._get_client()
            url = f"{self.API_BASE_URL}{endpoint}"
            logger.info(f"Fetching API: {url}")

            response = await client.get(url)
            response.raise_for_status()

            data = response.json()
            logger.info(f"API response received: {type(data)}")
            return data

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error fetching {endpoint}: {e}")
            return None
        except httpx.RequestError as e:
            logger.error(f"Request error fetching {endpoint}: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error fetching {endpoint}: {e}")
            return None

    def _parse_price(self, text: str) -> int:
        """Parse Korean price string to integer"""
        if not text:
            return 0

        # Remove whitespace and common characters
        text = str(text).strip().replace(",", "").replace(" ", "").replace("₩", "")

        # Handle "만원" (10,000 won)
        if "만" in text:
            match = re.search(r"(\d+(?:\.\d+)?)\s*만", text)
            if match:
                return int(float(match.group(1)) * 10000)

        # Handle "천원" (1,000 won)
        if "천" in text:
            match = re.search(r"(\d+(?:\.\d+)?)\s*천", text)
            if match:
                return int(float(match.group(1)) * 1000)

        # Handle plain numbers with "원"
        match = re.search(r"(\d+)", text.replace("원", ""))
        if match:
            return int(match.group(1))

        return 0

    def _determine_reward_type(self, benefits: list[str]) -> RewardType:
        """Determine primary reward type from benefits list"""
        benefits_text = " ".join(benefits).lower() if benefits else ""

        if "마일리지" in benefits_text or "마일" in benefits_text:
            return RewardType.MILEAGE
        elif "포인트" in benefits_text:
            return RewardType.POINTS
        elif "캐시백" in benefits_text or "현금" in benefits_text:
            return RewardType.CASHBACK
        elif "할인" in benefits_text or "%" in benefits_text:
            return RewardType.DISCOUNT
        else:
            return RewardType.MIXED

    def _categorize_benefit(self, text: str) -> BenefitCategory:
        """Categorize benefit text to BenefitCategory"""
        for keyword, category in self.BENEFIT_CATEGORY_MAP.items():
            if keyword in text:
                return category
        return BenefitCategory.ALL

    def _parse_benefit_html(self, html_content: str) -> dict:
        """
        Parse benefit HTML from key_benefit.info field to extract detailed information.

        Returns:
            dict with keys: discount_rate, max_discount, merchants, condition, description
        """
        result = {
            "discount_rate": None,
            "max_discount": None,
            "discount_amount": None,
            "merchants": [],
            "condition": None,
            "description": "",
        }

        if not html_content:
            return result

        try:
            soup = BeautifulSoup(html_content, "html.parser")
            text = soup.get_text(separator="\n", strip=True)
            result["description"] = text[:200] if text else ""

            # Extract discount rate (e.g., "5% 할인", "50% 결제일할인")
            rate_match = re.search(r"(\d+(?:\.\d+)?)\s*%\s*(?:할인|결제일할인|적립)", text)
            if rate_match:
                result["discount_rate"] = float(rate_match.group(1))

            # Extract max discount (e.g., "월 할인한도 : 5,000원", "통합 월 할인한도 : 10,000원")
            max_discount_patterns = [
                r"(?:통합\s*)?월\s*할인한도\s*:\s*([\d,]+)\s*원",
                r"할인한도\s*(?:월\s*)?([\d,]+)\s*원",
                r"월\s*최대\s*([\d,]+)\s*원",
            ]
            for pattern in max_discount_patterns:
                match = re.search(pattern, text)
                if match:
                    result["max_discount"] = int(match.group(1).replace(",", ""))
                    break

            # Extract discount amount for fixed discounts (e.g., "1,000원 할인")
            amount_match = re.search(r"([\d,]+)\s*원\s*(?:할인|적립|캐시백)", text)
            if amount_match and not result["discount_rate"]:
                result["discount_amount"] = int(amount_match.group(1).replace(",", ""))

            # Extract condition (e.g., "전월 이용금액 40만원 이상 시 제공")
            condition_patterns = [
                r"전월\s*(?:이용금액|실적)\s*([\d,]+)\s*(?:만\s*)?원\s*이상",
                r"월\s*([\d,]+)\s*(?:만\s*)?원\s*이상\s*(?:이용|결제)\s*시",
            ]
            for pattern in condition_patterns:
                match = re.search(pattern, text)
                if match:
                    amount = match.group(1).replace(",", "")
                    if "만" in text[match.start():match.end() + 5]:
                        result["condition"] = f"전월 {amount}만원 이상"
                    else:
                        result["condition"] = f"전월 {int(amount):,}원 이상"
                    break

            # Extract merchants from table or list
            # Try table first
            table = soup.find("table")
            if table:
                rows = table.find_all("tr")
                for row in rows[1:]:  # Skip header row
                    cells = row.find_all("td")
                    if len(cells) >= 2:
                        merchant_text = cells[1].get_text(strip=True)
                        # Split by comma and add each merchant
                        merchants = [m.strip() for m in merchant_text.split(",") if m.strip()]
                        result["merchants"].extend(merchants)

            # Also extract merchants from text patterns
            merchant_patterns = [
                r"(?:할인\s*대상|가맹점)\s*[:：]\s*([^-\n]+)",
            ]
            for pattern in merchant_patterns:
                match = re.search(pattern, text)
                if match:
                    merchants = [m.strip() for m in match.group(1).split(",") if m.strip()]
                    result["merchants"].extend(merchants)

            # Deduplicate merchants
            result["merchants"] = list(dict.fromkeys(result["merchants"]))[:10]  # Max 10 merchants

        except Exception as e:
            logger.warning(f"Error parsing benefit HTML: {e}")

        return result

    def _extract_issuer(self, corp_data: dict, card_name: str) -> str:
        """Extract issuer name from corp data or card name"""
        if corp_data:
            return corp_data.get("name", "") or corp_data.get("corp_name", "")

        # Fallback: extract from card name
        for keyword, issuer in self.ISSUER_MAP.items():
            if keyword in card_name:
                return issuer

        return ""

    def _parse_json_field(self, value: Any) -> Any:
        """Parse a field that might be a JSON string"""
        if isinstance(value, str):
            try:
                return json.loads(value)
            except (json.JSONDecodeError, ValueError):
                return value
        return value

    def _parse_api_card(self, data: dict, card_type: CardType) -> Card | None:
        """Parse a card from API response"""
        try:
            # Ensure data is a dict
            if not isinstance(data, dict):
                logger.warning(f"Expected dict, got {type(data)}: {data}")
                return None

            card_idx = data.get("card_idx") or data.get("idx") or data.get("id")
            if not card_idx:
                return None

            card_id = str(card_idx)
            card_name = data.get("name", "Unknown Card")

            # Extract issuer - parse JSON string if needed
            corp_data = self._parse_json_field(data.get("corp", {}))
            if isinstance(corp_data, dict):
                issuer = corp_data.get("name", "") or corp_data.get("corp_name", "")
            else:
                issuer = self._extract_issuer({}, card_name)

            # Extract image URL - handle both string and dict formats
            image_url_raw = data.get("card_img") or data.get("image_url")
            if isinstance(image_url_raw, dict):
                image_url = image_url_raw.get("url", "")
            elif isinstance(image_url_raw, str):
                image_url = image_url_raw
            else:
                image_url = None

            if image_url and not image_url.startswith("http"):
                image_url = (
                    f"https:{image_url}"
                    if image_url.startswith("//")
                    else f"{self.WEB_BASE_URL}{image_url}"
                )

            # Parse annual fee
            annual_fee_text = data.get("annual_fee_basic") or data.get("annual_fee") or "0"
            annual_fee = self._parse_price(annual_fee_text)

            # Parse ranking
            ranking = data.get("ranking") or data.get("rank") or 0

            # Parse ranking change
            ranking_change = 0
            rank_diff = data.get("rank_diff") or data.get("ranking_change") or data.get("compared")
            if rank_diff:
                with contextlib.suppress(ValueError, TypeError):
                    ranking_change = int(rank_diff)

            # Extract benefits - prefer key_benefit (detailed) over top_benefit (summary)
            key_benefits_raw = self._parse_json_field(data.get("key_benefit", []))
            top_benefits_raw = self._parse_json_field(data.get("top_benefit", []))

            # Convert to list
            if isinstance(key_benefits_raw, list) and len(key_benefits_raw) > 0:
                # Use key_benefit for detailed info
                benefits_source = key_benefits_raw
                use_detailed = True
            elif isinstance(top_benefits_raw, list):
                benefits_source = top_benefits_raw
                use_detailed = False
            elif isinstance(top_benefits_raw, str):
                benefits_source = [top_benefits_raw]
                use_detailed = False
            else:
                benefits_source = []
                use_detailed = False

            # Convert benefits to Benefit objects
            benefits = []
            benefit_titles = []  # For reward type determination

            for idx, benefit_data in enumerate(benefits_source):
                if use_detailed and isinstance(benefit_data, dict):
                    # key_benefit has detailed HTML info
                    benefit_title = benefit_data.get("title", "")
                    benefit_comment = benefit_data.get("comment", "")
                    benefit_info = benefit_data.get("info", "")

                    # Parse detailed HTML for max_discount, merchants, etc.
                    parsed = self._parse_benefit_html(benefit_info)

                    # Get category from cate field or categorize from text
                    cate_data = benefit_data.get("cate", {})
                    if isinstance(cate_data, dict):
                        cate_name = cate_data.get("name", "")
                        category = self._categorize_benefit(cate_name)
                    else:
                        category = self._categorize_benefit(benefit_comment or benefit_title)

                    # Use parsed discount_rate or extract from comment
                    discount_rate = parsed.get("discount_rate")
                    if not discount_rate:
                        rate_match = re.search(r"(\d+(?:\.\d+)?)\s*%", benefit_comment)
                        if rate_match:
                            discount_rate = float(rate_match.group(1))

                    benefit_titles.append(benefit_comment or benefit_title)

                    benefits.append(
                        Benefit(
                            id=f"{card_id}_benefit_{idx}",
                            name=benefit_comment if benefit_comment else benefit_title,
                            category=category,
                            discount_rate=discount_rate,
                            discount_amount=parsed.get("discount_amount"),
                            max_discount=parsed.get("max_discount"),
                            condition=parsed.get("condition"),
                            merchants=parsed.get("merchants", []),
                        )
                    )
                elif isinstance(benefit_data, dict):
                    # top_benefit has basic info
                    benefit_title = benefit_data.get("title", "")
                    benefit_tags = benefit_data.get("tags", [])
                    benefit_text = benefit_title + " " + " ".join(benefit_tags)
                    benefit_titles.append(benefit_text)
                    category = self._categorize_benefit(benefit_text)

                    # Extract discount rate if present
                    discount_rate = None
                    rate_match = re.search(r"(\d+(?:\.\d+)?)\s*%", benefit_text)
                    if rate_match:
                        discount_rate = float(rate_match.group(1))

                    benefits.append(
                        Benefit(
                            id=f"{card_id}_benefit_{idx}",
                            name=benefit_title if benefit_title else benefit_text[:50],
                            category=category,
                            discount_rate=discount_rate,
                        )
                    )
                else:
                    # Simple string benefit
                    benefit_title = str(benefit_data)
                    benefit_titles.append(benefit_title)
                    category = self._categorize_benefit(benefit_title)

                    discount_rate = None
                    rate_match = re.search(r"(\d+(?:\.\d+)?)\s*%", benefit_title)
                    if rate_match:
                        discount_rate = float(rate_match.group(1))

                    benefits.append(
                        Benefit(
                            id=f"{card_id}_benefit_{idx}",
                            name=benefit_title[:50],
                            category=category,
                            discount_rate=discount_rate,
                        )
                    )

            # Determine reward type
            reward_type = self._determine_reward_type(benefit_titles)

            # Get score (popularity)
            score = data.get("score") or data.get("popularity") or 0

            # Get brand info - parse JSON string if needed
            brand_data = self._parse_json_field(data.get("brand", ""))
            if isinstance(brand_data, list) and len(brand_data) > 0:
                brand = brand_data[0].get("name", "") if isinstance(brand_data[0], dict) else ""
            elif isinstance(brand_data, dict):
                brand = brand_data.get("name", "")
            else:
                brand = str(brand_data) if brand_data else ""

            # Get event info
            event_title = data.get("event_title", "") or ""

            return Card(
                id=card_id,
                name=card_name,
                issuer=issuer,
                image_url=image_url,
                annual_fee=annual_fee,
                card_type=card_type,
                reward_type=reward_type,
                ranking=ranking,
                ranking_change=ranking_change,
                previous_ranking=ranking - ranking_change if ranking_change else None,
                detail_url=f"{self.WEB_BASE_URL}/card/detail/{card_id}",
                benefits=benefits,
                updated_at=datetime.now(),
                score=score,
                brand=brand,
                event_title=event_title,
            )

        except Exception as e:
            logger.error(f"Error parsing card data: {e}", exc_info=True)
            return None

    async def scrape_top100_credit(self) -> list[Card]:
        """Scrape top 100 credit cards from API"""
        data = await self._fetch_api(self.API_ENDPOINTS["credit_ranking"])

        if not data:
            logger.warning("No data received for credit cards")
            return []

        # Handle different response formats
        cards_data = (
            data if isinstance(data, list) else data.get("data", []) or data.get("cards", [])
        )

        cards = []
        for item in cards_data:
            card = self._parse_api_card(item, CardType.CREDIT)
            if card:
                cards.append(card)

        logger.info(f"Scraped {len(cards)} credit cards from API")
        return cards

    async def scrape_top100_debit(self) -> list[Card]:
        """Scrape top 100 debit/check cards from API"""
        data = await self._fetch_api(self.API_ENDPOINTS["debit_ranking"])

        if not data:
            logger.warning("No data received for debit cards")
            return []

        # Handle different response formats
        cards_data = (
            data if isinstance(data, list) else data.get("data", []) or data.get("cards", [])
        )

        cards = []
        for item in cards_data:
            card = self._parse_api_card(item, CardType.DEBIT)
            if card:
                cards.append(card)

        logger.info(f"Scraped {len(cards)} debit cards from API")
        return cards

    async def scrape_card_detail(self, card_id: str) -> Card | None:
        """Scrape detailed card information from API"""
        endpoint = f"{self.API_ENDPOINTS['card_detail']}{card_id}"
        data = await self._fetch_api(endpoint)

        if not data:
            return None

        # Determine card type from name
        card_type = CardType.DEBIT if "체크" in data.get("name", "") else CardType.CREDIT

        return self._parse_api_card(data, card_type)

    async def scrape_category_cards(self, category: BenefitCategory) -> list[Card]:
        """Scrape cards for a specific benefit category"""
        # For now, filter from top 100 cards
        # TODO: Find category-specific API endpoint if available
        credit_cards = await self.scrape_top100_credit()

        if category == BenefitCategory.ALL:
            return credit_cards[:20]

        # Filter cards that have benefits in this category
        filtered_cards = []
        for card in credit_cards:
            for benefit in card.benefits:
                if benefit.category == category:
                    filtered_cards.append(card)
                    break

        return filtered_cards[:20]

    async def enrich_card_with_details(self, card: Card) -> Card:
        """Fetch detailed card info to get complete benefit data with max_discount, merchants, etc."""
        try:
            detailed_card = await self.scrape_card_detail(card.id)
            if detailed_card and detailed_card.benefits:
                # Keep ranking info from original card but use detailed benefits
                card.benefits = detailed_card.benefits
                logger.debug(f"Enriched card {card.id} with {len(card.benefits)} detailed benefits")
        except Exception as e:
            logger.warning(f"Failed to enrich card {card.id}: {e}")
        return card

    async def scrape_all_cards(self, enrich_details: bool = True) -> list[Card]:
        """Scrape all available cards from API

        Args:
            enrich_details: If True, fetch detailed benefit info for each card (slower but complete)
        """
        # Scrape credit and debit cards in parallel
        credit_task = self.scrape_top100_credit()
        debit_task = self.scrape_top100_debit()

        credit_cards, debit_cards = await asyncio.gather(
            credit_task, debit_task, return_exceptions=True
        )

        all_cards = []

        if isinstance(credit_cards, list):
            all_cards.extend(credit_cards)
        else:
            logger.error(f"Error scraping credit cards: {credit_cards}")

        if isinstance(debit_cards, list):
            all_cards.extend(debit_cards)
        else:
            logger.error(f"Error scraping debit cards: {debit_cards}")

        logger.info(f"Scraped {len(all_cards)} cards total from API")

        # Enrich cards with detailed benefit data (includes max_discount, merchants, etc.)
        if enrich_details and all_cards:
            logger.info(f"Enriching {len(all_cards)} cards with detailed benefit data...")
            # Process in batches to avoid overwhelming the API
            batch_size = 10
            for i in range(0, len(all_cards), batch_size):
                batch = all_cards[i:i + batch_size]
                enriched = await asyncio.gather(
                    *[self.enrich_card_with_details(card) for card in batch],
                    return_exceptions=True
                )
                for j, result in enumerate(enriched):
                    if isinstance(result, Card):
                        all_cards[i + j] = result
                # Small delay between batches to be nice to the API
                if i + batch_size < len(all_cards):
                    await asyncio.sleep(0.5)

            logger.info("Card enrichment completed")

        return all_cards

    async def get_card_corps(self) -> list[dict]:
        """Get list of card corporations/issuers"""
        data = await self._fetch_api(self.API_ENDPOINTS["card_corps"])

        if not data:
            return []

        return data if isinstance(data, list) else data.get("data", [])

    async def get_benefit_categories(self) -> list[dict]:
        """Get list of available benefit categories with Korean names"""
        categories = []
        seen = set()

        for name_ko, cat in self.BENEFIT_CATEGORY_MAP.items():
            if cat.value not in seen:
                categories.append({"code": cat.value, "name_ko": name_ko, "name_en": cat.value})
                seen.add(cat.value)

        return categories
