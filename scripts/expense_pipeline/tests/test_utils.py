"""
Tests for utility modules (category, exclusion, excel).
"""

import pytest
from pathlib import Path
import tempfile
from openpyxl import Workbook
import io

from expense_pipeline.utils.category import detect_category, get_category_label, CATEGORY_KEYWORDS
from expense_pipeline.utils.exclusion import (
    should_exclude,
    is_cancelled_transaction,
    get_exclusion_label,
    EXCLUSION_PATTERNS,
)
from expense_pipeline.utils.excel import decrypt_excel, load_workbook_safe, is_encrypted


class TestCategoryDetection:
    """Tests for category detection utilities."""

    def test_detect_cafe(self):
        """Test cafe category detection."""
        assert detect_category("스타벅스 강남점") == "cafe"
        assert detect_category("투썸플레이스") == "cafe"
        assert detect_category("메가커피 역삼점") == "cafe"
        assert detect_category("이디야커피") == "cafe"
        assert detect_category("빽다방") == "cafe"

    def test_detect_mart(self):
        """Test mart category detection."""
        assert detect_category("GS25 편의점") == "mart"
        assert detect_category("CU 역삼점") == "mart"
        assert detect_category("이마트 서초점") == "mart"
        assert detect_category("홈플러스") == "mart"
        assert detect_category("코스트코") == "mart"

    def test_detect_restaurant(self):
        """Test restaurant category detection."""
        assert detect_category("맥도날드") == "restaurant"
        assert detect_category("버거킹") == "restaurant"
        assert detect_category("피자헛") == "restaurant"
        assert detect_category("BBQ 치킨") == "restaurant"
        # Korean restaurants
        assert detect_category("제육대가 세종점") == "restaurant"
        assert detect_category("국수정 세종점") == "restaurant"
        assert detect_category("뱅인타코") == "restaurant"
        assert detect_category("김밥천국") == "restaurant"

    def test_detect_delivery(self):
        """Test delivery category detection."""
        assert detect_category("배달의민족") == "delivery"
        assert detect_category("쿠팡이츠") == "delivery"
        assert detect_category("요기요") == "delivery"

    def test_detect_ott(self):
        """Test OTT category detection."""
        assert detect_category("넷플릭스") == "ott"
        assert detect_category("Netflix") == "ott"
        assert detect_category("유튜브 프리미엄") == "ott"
        assert detect_category("Spotify") == "ott"
        assert detect_category("Disney+") == "ott"

    def test_detect_saas(self):
        """Test SaaS category detection."""
        assert detect_category("Claude AI") == "saas"
        assert detect_category("OPENAI") == "saas"
        assert detect_category("GitHub") == "saas"
        assert detect_category("AWS") == "saas"
        assert detect_category("Notion") == "saas"
        # Additional dev tools
        assert detect_category("SLACK T07ABR88QH3") == "saas"
        assert detect_category("WWW.FLUX.AI") == "saas"
        assert detect_category("ROBOFLOW 구독") == "saas"
        assert detect_category("모두싸인 결제") == "saas"

    def test_detect_transport(self):
        """Test transport category detection."""
        assert detect_category("카카오모빌리티") == "transport"
        assert detect_category("택시비") == "transport"
        assert detect_category("KTX") == "transport"
        assert detect_category("버스") == "transport"
        # Mobility services
        assert detect_category("쏘카") == "transport"
        assert detect_category("UBER 승차") == "transport"
        assert detect_category("지바이크 이용") == "transport"

    def test_detect_gas(self):
        """Test gas category detection."""
        assert detect_category("GS칼텍스") == "gas"
        assert detect_category("SK에너지") == "gas"
        assert detect_category("주유소") == "gas"

    def test_detect_default(self):
        """Test default category for unknown descriptions."""
        assert detect_category("알 수 없는 가맹점") == "all"
        assert detect_category("") == "all"
        assert detect_category("ABC123") == "all"

    def test_detect_with_memo(self):
        """Test detection using memo field."""
        assert detect_category("일반가맹점", memo="스타벅스") == "cafe"
        assert detect_category("일반가맹점", memo="", notes="쿠팡") == "shopping"

    def test_detect_case_insensitive(self):
        """Test case-insensitive matching."""
        assert detect_category("NETFLIX") == "ott"
        assert detect_category("starbucks") == "cafe"

    def test_get_category_label(self):
        """Test category label retrieval."""
        assert get_category_label("cafe") == "카페/베이커리"
        assert get_category_label("mart") == "마트/편의점"
        assert get_category_label("ott") == "OTT/스트리밍"
        assert get_category_label("unknown") == "unknown"


class TestExclusionLogic:
    """Tests for exclusion logic utilities."""

    def test_exclude_internal_transfer(self):
        """Test internal transfer exclusion."""
        # Owner name pattern (specific to avoid matching salary payments)
        should_ex, reason = should_exclude("홍바울")
        assert should_ex is True
        assert reason == "internal_transfer"

        should_ex, reason = should_exclude("본인이체")
        assert should_ex is True
        assert reason == "internal_transfer"

        should_ex, reason = should_exclude("내계좌 이체")
        assert should_ex is True
        assert reason == "internal_transfer"

    def test_exclude_credit_card_payment(self):
        """Test credit card payment exclusion."""
        should_ex, reason = should_exclude("삼성카드 결제")
        assert should_ex is True
        assert reason == "credit_card_payment"

        should_ex, reason = should_exclude("현대카드 대금")
        assert should_ex is True
        assert reason == "credit_card_payment"

        # 우리비씨카드 pattern (previously missing)
        should_ex, reason = should_exclude("우리비씨카드")
        assert should_ex is True
        assert reason == "credit_card_payment"

        should_ex, reason = should_exclude("비씨카드 결제")
        assert should_ex is True
        assert reason == "credit_card_payment"

    def test_exclude_loan_repayment(self):
        """Test loan repayment exclusion."""
        should_ex, reason = should_exclude("대출 상환")
        assert should_ex is True
        assert reason == "loan_repayment"

        # Loan/savings companies
        should_ex, reason = should_exclude("웰컴저축은행")
        assert should_ex is True
        assert reason == "loan_repayment"

        should_ex, reason = should_exclude("HYUNDAICAPITAL 납부")
        assert should_ex is True
        assert reason == "loan_repayment"

        should_ex, reason = should_exclude("현대캐피탈")
        assert should_ex is True
        assert reason == "loan_repayment"

    def test_exclude_atm_withdrawal(self):
        """Test ATM withdrawal exclusion."""
        should_ex, reason = should_exclude("ATM 출금")
        assert should_ex is True
        assert reason == "atm_withdrawal"

    def test_exclude_cancelled(self):
        """Test cancelled transaction exclusion."""
        should_ex, reason = should_exclude("취소")
        assert should_ex is True
        assert reason == "cancelled"

        should_ex, reason = should_exclude("환불 처리")
        assert should_ex is True
        assert reason == "cancelled"

    def test_exclude_verification(self):
        """Test verification transaction exclusion."""
        should_ex, reason = should_exclude("인증 테스트")
        assert should_ex is True
        assert reason == "verification"

    def test_no_exclusion_normal_transaction(self):
        """Test normal transactions are not excluded."""
        should_ex, reason = should_exclude("스타벅스 강남점")
        assert should_ex is False
        assert reason is None

        should_ex, reason = should_exclude("쿠팡")
        assert should_ex is False
        assert reason is None

    def test_income_not_excluded(self):
        """Test income transactions are not excluded."""
        should_ex, reason = should_exclude("급여", tx_type="입금")
        assert should_ex is False
        assert reason is None

    def test_income_refund_excluded(self):
        """Test income refunds are excluded."""
        should_ex, reason = should_exclude("취소 환불", tx_type="입금")
        assert should_ex is True
        assert reason == "cancelled"

    def test_income_loan_proceeds_excluded(self):
        """Test loan proceeds are excluded."""
        should_ex, reason = should_exclude("대출실행", tx_type="입금")
        assert should_ex is True
        assert reason == "loan_proceeds"

    def test_exclusion_with_memo(self):
        """Test exclusion using memo field."""
        should_ex, reason = should_exclude("일반가맹점", memo="본인이체")
        assert should_ex is True
        assert reason == "internal_transfer"

    def test_exclusion_with_notes(self):
        """Test exclusion using notes field."""
        # Transfer detected via notes field
        should_ex, reason = should_exclude("일반가맹점", notes="홍바울")
        assert should_ex is True
        assert reason == "internal_transfer"

        # Credit card payment in notes
        should_ex, reason = should_exclude("자동이체", notes="우리비씨카드")
        assert should_ex is True
        assert reason == "credit_card_payment"

    def test_exclude_interest_income(self):
        """Test interest income exclusion."""
        should_ex, reason = should_exclude("입출금통장 이자")
        assert should_ex is True
        assert reason == "interest_income"

    def test_exclude_cashback(self):
        """Test cashback exclusion."""
        should_ex, reason = should_exclude("개인사업자 체크카드 캐시백")
        assert should_ex is True
        assert reason == "cashback"

    def test_exclude_bank_atm(self):
        """Test bank-specific ATM exclusion."""
        should_ex, reason = should_exclude("신한ATM출금")
        assert should_ex is True
        assert reason == "atm_withdrawal"

        should_ex, reason = should_exclude("국민ATM출금")
        assert should_ex is True
        assert reason == "atm_withdrawal"

    def test_is_cancelled_transaction(self):
        """Test is_cancelled_transaction utility."""
        assert is_cancelled_transaction("-") is False
        assert is_cancelled_transaction("") is False
        assert is_cancelled_transaction("N") is False
        assert is_cancelled_transaction("normal") is False
        assert is_cancelled_transaction("정상") is False

        assert is_cancelled_transaction("Y") is True
        assert is_cancelled_transaction("취소") is True
        assert is_cancelled_transaction("cancelled") is True

    def test_get_exclusion_label(self):
        """Test exclusion label retrieval."""
        assert get_exclusion_label("internal_transfer") == "내부 이체"
        assert get_exclusion_label("credit_card_payment") == "카드 결제"
        assert get_exclusion_label("cancelled") == "취소/환불"
        assert get_exclusion_label("interest_income") == "이자 수입"
        assert get_exclusion_label("cashback") == "캐시백/포인트"
        assert get_exclusion_label("unknown") == "unknown"


class TestExcelUtils:
    """Tests for Excel utility functions."""

    def test_load_workbook_safe_unencrypted(self, temp_dir):
        """Test loading an unencrypted workbook."""
        wb = Workbook()
        ws = wb.active
        ws.cell(row=1, column=1, value="Test")

        file_path = temp_dir / "test.xlsx"
        wb.save(file_path)

        loaded = load_workbook_safe(file_path)
        assert loaded.active.cell(row=1, column=1).value == "Test"

    def test_load_workbook_safe_file_not_found(self, temp_dir):
        """Test loading a nonexistent file raises error."""
        file_path = temp_dir / "nonexistent.xlsx"

        with pytest.raises(FileNotFoundError):
            load_workbook_safe(file_path)

    def test_is_encrypted_unencrypted_file(self, temp_dir):
        """Test is_encrypted returns False for unencrypted file."""
        wb = Workbook()
        file_path = temp_dir / "test.xlsx"
        wb.save(file_path)

        assert is_encrypted(file_path) is False

    def test_is_encrypted_nonexistent_file(self, temp_dir):
        """Test is_encrypted handles nonexistent file."""
        file_path = temp_dir / "nonexistent.xlsx"
        assert is_encrypted(file_path) is False

    def test_decrypt_excel_file_not_found(self, temp_dir):
        """Test decrypt_excel raises error for nonexistent file."""
        file_path = temp_dir / "nonexistent.xlsx"

        with pytest.raises(FileNotFoundError):
            decrypt_excel(file_path, "password")

    def test_decrypt_excel_wrong_password(self, temp_dir):
        """Test decrypt_excel with unencrypted file (wrong approach)."""
        # Note: msoffcrypto will fail on unencrypted files
        wb = Workbook()
        file_path = temp_dir / "test.xlsx"
        wb.save(file_path)

        with pytest.raises(ValueError):
            decrypt_excel(file_path, "password")


class TestCategoryKeywordsCoverage:
    """Tests to ensure all category keywords are tested."""

    @pytest.mark.parametrize("category", CATEGORY_KEYWORDS.keys())
    def test_category_has_keywords(self, category):
        """Test each category has keywords defined."""
        assert len(CATEGORY_KEYWORDS[category]) > 0

    @pytest.mark.parametrize("category,keywords", CATEGORY_KEYWORDS.items())
    def test_keywords_detect_correctly(self, category, keywords):
        """Test at least one keyword per category is detected correctly."""
        # Test with first keyword
        keyword = keywords[0]
        assert detect_category(keyword) == category


class TestExclusionPatternsCoverage:
    """Tests to ensure all exclusion patterns are tested."""

    @pytest.mark.parametrize("reason", EXCLUSION_PATTERNS.keys())
    def test_exclusion_reason_has_patterns(self, reason):
        """Test each exclusion reason has patterns defined."""
        assert len(EXCLUSION_PATTERNS[reason]) > 0

    @pytest.mark.parametrize("reason,patterns", EXCLUSION_PATTERNS.items())
    def test_patterns_trigger_exclusion(self, reason, patterns):
        """Test at least one pattern per reason triggers exclusion."""
        # Test with first pattern (skip for cancelled and loan_proceeds which need tx_type)
        pattern = patterns[0]

        if reason in ["cancelled", "loan_proceeds"]:
            # These need special tx_type handling
            pass
        else:
            should_ex, detected_reason = should_exclude(pattern, tx_type="출금")
            assert should_ex is True
            assert detected_reason == reason
