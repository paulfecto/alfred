"""
Transaction exclusion utilities.
Determines which transactions should be excluded from spending calculations.
"""

from typing import Optional, Tuple

from .patterns import match_keywords

# Exclusion patterns for transactions that shouldn't be included in spending calculations
EXCLUSION_PATTERNS: dict[str, list[str]] = {
    "internal_transfer": [
        # Self-transfers between own accounts (be specific, not broad)
        "홍바울",  # Owner transfers between personal/business
        "본인이체", "내계좌", "내 계좌",
    ],
    "credit_card_payment": [
        "삼성카드", "현대카드", "신한카드", "KB국민카드", "롯데카드",
        "BC카드", "비씨카드", "우리비씨카드", "우리BC카드",
        "하나카드", "우리카드", "NH농협카드", "씨티카드",
        "카드대금", "결제대금",
    ],
    "loan_repayment": [
        # Loan keywords
        "대출", "상환", "원리금", "이자상환", "원금상환",
        # Loan/savings companies
        "저축은행", "웰컴저축", "다올저축", "HYUNDAICAPITAL", "현대캐피탈",
        "캐피탈", "대부", "여신",
    ],
    "atm_withdrawal": [
        "ATM", "현금인출", "CD기", "ATM출금",
        "신한ATM", "국민ATM", "하나ATM", "우리ATM", "농협ATM",
    ],
    "cancelled": [
        "취소", "환불", "반품",
    ],
    "verification": [
        "인증용", "확인용", "테스트",
        "계좌개설", "대출신청용",  # Account verification deposits
    ],
    "loan_proceeds": [
        "대출실행", "대출금", "입금(대출)",
        # Loan/savings companies (when receiving money = loan proceeds)
        "저축은행", "웰컴저축", "다올저축", "캐피탈",
    ],
    "interest_income": [
        # Only exclude interest INCOME, not interest payments
        "입출금통장 이자",
    ],
    "cashback": [
        "캐시백", "cashback", "포인트적립",
    ],
}


def should_exclude(
    description: str,
    memo: str = "",
    tx_type: str = "",
    notes: str = "",
) -> Tuple[bool, Optional[str]]:
    """
    Check if transaction should be excluded from spending calculations.

    Uses longest-match priority for more accurate pattern matching.

    Args:
        description: Transaction description
        memo: Optional memo field
        tx_type: Transaction type (입금/출금)
        notes: Optional notes field (contains transfer type info)

    Returns:
        Tuple of (should_exclude, exclusion_reason)
    """
    text = f"{description} {memo} {notes}"

    # Income transactions (입금) - check for non-revenue income
    if tx_type == "입금":
        # Check for cancellation patterns (refunds)
        cancelled_patterns = {"cancelled": EXCLUSION_PATTERNS["cancelled"]}
        if match_keywords(text, cancelled_patterns):
            return True, "cancelled"

        # Check for loan proceeds (loans are debt, not income)
        loan_patterns = {"loan_proceeds": EXCLUSION_PATTERNS["loan_proceeds"]}
        if match_keywords(text, loan_patterns):
            return True, "loan_proceeds"

        # Check for verification deposits (계좌개설, 인증용, etc.)
        verification_patterns = {"verification": EXCLUSION_PATTERNS["verification"]}
        if match_keywords(text, verification_patterns):
            return True, "verification"

        # Check for interest income (not actual revenue)
        interest_patterns = {"interest_income": EXCLUSION_PATTERNS["interest_income"]}
        if match_keywords(text, interest_patterns):
            return True, "interest_income"

        # Check for cashback (not actual revenue)
        cashback_patterns = {"cashback": EXCLUSION_PATTERNS["cashback"]}
        if match_keywords(text, cashback_patterns):
            return True, "cashback"

        # Check for internal transfers (owner deposits)
        transfer_patterns = {"internal_transfer": EXCLUSION_PATTERNS["internal_transfer"]}
        if match_keywords(text, transfer_patterns):
            return True, "internal_transfer"

        return False, None  # Normal income, include it

    # Check all exclusion patterns using shared utility
    reason = match_keywords(text, EXCLUSION_PATTERNS, use_longest_match=True)

    if reason:
        return True, reason

    return False, None


def is_cancelled_transaction(status: str) -> bool:
    """Check if transaction status indicates cancellation."""
    if not status:
        return False

    status_lower = status.lower().strip()
    return status_lower not in ["-", "", "n", "no", "normal", "정상"]


def get_exclusion_label(reason: str) -> str:
    """Get Korean label for exclusion reason."""
    labels = {
        "internal_transfer": "내부 이체",
        "credit_card_payment": "카드 결제",
        "loan_repayment": "대출 상환",
        "atm_withdrawal": "ATM 출금",
        "cancelled": "취소/환불",
        "verification": "인증/테스트",
        "loan_proceeds": "대출 입금",
        "interest_income": "이자 수입",
        "cashback": "캐시백/포인트",
    }
    return labels.get(reason, reason)
