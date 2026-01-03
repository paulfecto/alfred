"""
Category detection utilities.
Detects spending categories from transaction descriptions.
"""

from .patterns import match_keywords

# Category detection keywords
CATEGORY_KEYWORDS: dict[str, list[str]] = {
    "shopping": [
        "쿠팡", "다이소", "무신사", "11번가", "G마켓", "옥션",
        "이베이", "티몬", "위메프", "SSG", "롯데온", "아마존", "Amazon",
        "다이슨", "영화수출포장",
    ],
    "mart": [
        "GS25", "CU", "세븐일레븐", "이마트", "하나로마트", "홈플러스",
        "롯데마트", "코스트코", "트레이더스", "편의점", "마트",
        "우체국", "우정사업본부",
    ],
    "cafe": [
        "스타벅스", "투썸", "뚜레쥬르", "메가커피", "이디야", "할리스",
        "파리바게뜨", "던킨", "커피빈", "카페", "베이커리", "빽다방",
        "팬케이크",
    ],
    "restaurant": [
        "맘스터치", "맥도날드", "버거킹", "롯데리아", "KFC", "피자",
        "치킨", "족발", "삼겹살", "고기", "식당", "레스토랑", "음식점",
        "제육", "국수", "타코", "하노이", "김밥", "푸줏간", "아라베크",
        "육회", "연어", "우리집식당",
    ],
    "delivery": [
        "요기요", "배달의민족", "우아한형제들", "쿠팡이츠", "배민",
    ],
    "ott": [
        "넷플릭스", "Netflix", "Disney", "디즈니", "Spotify", "YouTube", "Apple",
        "SCRIBD", "왓챠", "웨이브", "티빙", "쿠팡플레이", "유튜브",
        "월트디즈니",
    ],
    "saas": [
        "Claude", "ChatGPT", "OPENAI", "Cursor", "Perplexity", "VERCEL",
        "NGROK", "GitHub", "Manus", "Notion", "Figma", "AWS", "Google Cloud",
        "Anthropic", "Azure", "Supabase", "Firebase",
        # Additional SaaS/dev tools
        "SLACK", "FLUX.AI", "ROBOFLOW", "MUI.COM", "SMARTPROXY", "PADDLE",
        "모두싸인", "SUPERULTRA", "Google Digital", "구글클라우드", "GOOGLE CLOUD",
        "GOOGLE*GOOGLE", "브레이브모바일", "제로퀘스트",
    ],
    "telecom": [
        "KT", "SKT", "LG유플", "통신", "휴대폰", "알뜰폰",
    ],
    "transport": [
        "카카오모빌리티", "택시", "공항", "지하철", "버스", "코레일",
        "SRT", "KTX", "고속버스", "티머니", "교통",
        # Mobility services
        "쏘카", "SOCAR", "지바이크", "UBER", "카카오T",
    ],
    "gas": [
        "주유소", "GS칼텍스", "SK에너지", "S-OIL", "현대오일", "충전", "주유",
    ],
    "travel": [
        "항공", "BOOKING", "호텔", "에어비앤비", "Airbnb", "아고다",
        "익스피디아", "대한항공", "아시아나", "제주항공", "동방항공",
    ],
    "utility": [
        "한국전력", "가스비", "관리비", "수도", "공과금", "전기요금", "도시가스",
    ],
    "insurance": [
        "삼성화재", "현대해상", "DB손해보험", "한화손해", "보험",
        "메리츠", "KB손해", "생명보험",
    ],
    "fitness": [
        "CrossFit", "크로스핏", "헬스장", "피트니스", "gym", "요가",
        "필라테스", "운동", "스포츠",
    ],
    "government": [
        "국세청", "국세", "세금", "정부24", "민원24", "국민연금", "건강보험", "4대보험",
    ],
    "medical": [
        "병원", "약국", "의원", "치과", "안과", "피부과", "한의원",
        "정형외과", "내과", "외과",
    ],
    "education": [
        "학원", "교육", "강의", "클래스", "인프런", "패스트캠퍼스",
        "노마드코더", "유데미", "코세라",
    ],
}


def detect_category(
    description: str,
    memo: str = "",
    notes: str = "",
) -> str:
    """
    Detect spending category from transaction text.

    Uses longest-match priority to avoid order-dependent issues.
    For example, "GitHub AWS payment" will match "GitHub" (longer)
    before "AWS" if they're in different categories.

    Args:
        description: Main transaction description
        memo: Optional memo field
        notes: Optional notes field

    Returns:
        Category string (defaults to "all" if no match)
    """
    # Combine all text for matching
    text = f"{description} {memo} {notes}"

    # Use shared pattern matching with longest-match priority
    category = match_keywords(text, CATEGORY_KEYWORDS, use_longest_match=True)

    return category or "all"


def get_category_label(category: str) -> str:
    """Get Korean label for a category."""
    labels = {
        "all": "전체",
        "shopping": "쇼핑",
        "mart": "마트/편의점",
        "cafe": "카페/베이커리",
        "restaurant": "외식",
        "delivery": "배달앱",
        "ott": "OTT/스트리밍",
        "saas": "SaaS/개발도구",
        "telecom": "통신",
        "transport": "대중교통",
        "gas": "주유",
        "travel": "여행",
        "utility": "공과금",
        "insurance": "보험",
        "fitness": "헬스/운동",
        "government": "정부/세금",
        "medical": "의료",
        "education": "교육",
    }
    return labels.get(category, category)
