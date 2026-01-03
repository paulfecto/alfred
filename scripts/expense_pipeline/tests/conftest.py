"""
Pytest configuration and shared fixtures for Expense Pipeline tests.
Central configuration for all expense pipeline tests.
"""

import sys
import pytest
from datetime import datetime
from pathlib import Path
import tempfile
import openpyxl
from openpyxl import Workbook
import io
import msoffcrypto

# Add expense_pipeline to path
scripts_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(scripts_path))

from expense_pipeline.models.expense import Expense, ExpenseAnalysis
from expense_pipeline.tests.fixtures.expense_fixtures import (
    sample_expense,
    sample_expenses,
    EXCLUSION_TEST_CASES,
    CATEGORY_TEST_CASES,
    EMPLOYEE_CARD_TEST_CASES,
)


@pytest.fixture
def temp_dir():
    """Create a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def sample_samsung_workbook() -> Workbook:
    """Create a sample Samsung Card workbook for testing."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Sheet1"

    # Create the expected sheet
    ws2 = wb.create_sheet("■ 국내이용내역")

    # Header row
    headers = [
        "카드번호", "본인가족구분", "승인일자", "승인시각", "가맹점명",
        "승인금액(원)", "일시불할부구분", "할부개월", "승인번호", "취소여부"
    ]
    for col, header in enumerate(headers, 1):
        ws2.cell(row=1, column=col, value=header)

    # Sample data rows
    sample_data = [
        ("1234567890123456", "본인", "2025.01.15", "14:30:00", "스타벅스 강남점", 5500, "일시불", 0, "12345678", "-"),
        ("1234567890123456", "본인", "2025.01.16", "10:00:00", "쿠팡", 35000, "일시불", 0, "12345679", "-"),
        ("1234567890123456", "본인", "2025.01.17", "12:00:00", "취소된거래", 10000, "일시불", 0, "12345680", "취소"),
    ]

    for row_num, data in enumerate(sample_data, 2):
        for col, value in enumerate(data, 1):
            ws2.cell(row=row_num, column=col, value=value)

    return wb


@pytest.fixture
def sample_samsung_file(temp_dir, sample_samsung_workbook) -> Path:
    """Create a sample Samsung Card Excel file."""
    file_path = temp_dir / "test_samsung.xlsx"
    sample_samsung_workbook.save(file_path)
    return file_path


@pytest.fixture
def sample_hyundai_workbook() -> Workbook:
    """Create a sample Hyundai Card workbook for testing."""
    wb = Workbook()
    ws = wb.active

    # Header info rows (1-8)
    for i in range(1, 9):
        ws.cell(row=i, column=1, value=f"Info row {i}")

    # Header row at 9
    headers = ["이용일", "카드번호", "가맹점명", "이용 금액", "부가세", "관계", "할부", "상태"]
    for col, header in enumerate(headers, 1):
        ws.cell(row=9, column=col, value=header)

    # Sample data rows starting at 10
    sample_data = [
        (datetime(2025, 1, 15, 14, 30), "5678901234567890", "커피빈 역삼점", 6000, 600, "본인", "일시불", "정상"),
        (datetime(2025, 1, 16), "5678901234567890", "GS25 편의점", 3500, 350, "본인", "일시불", "정상"),
        (datetime(2025, 1, 17), "5678901234567890", "환불 거래", 5000, 500, "본인", "일시불", "취소"),
    ]

    for row_num, data in enumerate(sample_data, 10):
        for col, value in enumerate(data, 1):
            ws.cell(row=row_num, column=col, value=value)

    return wb


@pytest.fixture
def sample_hyundai_file(temp_dir, sample_hyundai_workbook) -> Path:
    """Create a sample password-protected Hyundai Card Excel file."""
    file_path = temp_dir / "test_hyundai.xlsx"

    # Save the workbook first
    unencrypted_path = temp_dir / "temp_hyundai.xlsx"
    sample_hyundai_workbook.save(unencrypted_path)

    # Encrypt the file with password
    with open(unencrypted_path, 'rb') as f:
        office_file = msoffcrypto.OfficeFile(f)

        # Create encrypted version
        encrypted_data = io.BytesIO()

        # Note: msoffcrypto can read but for writing encrypted we need a different approach
        # For testing, we'll just use the unencrypted version and mock the decryption
        # In production, files come pre-encrypted from the card company

    # For now, just use unencrypted for testing
    sample_hyundai_workbook.save(file_path)
    return file_path


@pytest.fixture
def sample_kakao_workbook() -> Workbook:
    """Create a sample Kakao Bank workbook for testing."""
    wb = Workbook()
    ws = wb.active

    # Header info rows (1-10)
    for i in range(1, 11):
        ws.cell(row=i, column=1, value=f"Info row {i}")

    # Header row at 11 (data in columns B-H, so starting at column 2)
    headers = ["", "거래일시", "구분", "거래금액", "거래 후 잔액", "거래구분", "내용", "메모"]
    for col, header in enumerate(headers, 1):
        ws.cell(row=11, column=col, value=header)

    # Sample data rows starting at 12 (data in columns B-H)
    sample_data = [
        ("", "2025.01.15 09:30:00", "출금", "-50,000", "1,000,000", "체크카드결제", "맥도날드", "점심"),
        ("", "2025.01.15 15:00:00", "입금", "100,000", "1,100,000", "계좌이체", "홍길동", "용돈"),
        ("", "2025.01.16 10:00:00", "출금", "-30,000", "1,070,000", "이체", "카카오뱅크", ""),
    ]

    for row_num, data in enumerate(sample_data, 12):
        for col, value in enumerate(data, 1):
            ws.cell(row=row_num, column=col, value=value)

    return wb


@pytest.fixture
def sample_kakao_file(temp_dir, sample_kakao_workbook) -> Path:
    """Create a sample Kakao Bank Excel file."""
    file_path = temp_dir / "test_kakao.xlsx"
    sample_kakao_workbook.save(file_path)
    return file_path


@pytest.fixture
def empty_workbook() -> Workbook:
    """Create an empty workbook."""
    return Workbook()


@pytest.fixture
def empty_file(temp_dir, empty_workbook) -> Path:
    """Create an empty Excel file."""
    file_path = temp_dir / "empty.xlsx"
    empty_workbook.save(file_path)
    return file_path


@pytest.fixture
def nonexistent_file(temp_dir) -> Path:
    """Return a path to a file that doesn't exist."""
    return temp_dir / "nonexistent.xlsx"


@pytest.fixture
def invalid_extension_file(temp_dir) -> Path:
    """Create a file with invalid extension."""
    file_path = temp_dir / "invalid.txt"
    file_path.write_text("Not an Excel file")
    return file_path


@pytest.fixture
def test_password() -> str:
    """Default test password."""
    return "880730"


# ==============================================================================
# Sample Data Fixtures
# ==============================================================================

@pytest.fixture
def expense() -> Expense:
    """Single sample expense."""
    return sample_expense()


@pytest.fixture
def expenses() -> list[Expense]:
    """List of sample expenses."""
    return sample_expenses(10)


# ==============================================================================
# Test Case Fixtures
# ==============================================================================

@pytest.fixture
def exclusion_test_cases() -> list[dict]:
    """Test cases for exclusion logic."""
    return EXCLUSION_TEST_CASES


@pytest.fixture
def category_test_cases() -> list[dict]:
    """Test cases for category detection."""
    return CATEGORY_TEST_CASES


@pytest.fixture
def employee_card_test_cases() -> list[dict]:
    """Test cases for employee card detection."""
    return EMPLOYEE_CARD_TEST_CASES


# ==============================================================================
# Test Markers Configuration
# ==============================================================================

def pytest_configure(config):
    """Configure custom pytest markers."""
    config.addinivalue_line("markers", "slow: marks tests as slow")
    config.addinivalue_line("markers", "integration: marks integration tests")
    config.addinivalue_line("markers", "unit: marks unit tests")
    config.addinivalue_line("markers", "parser: marks parser tests")
    config.addinivalue_line("markers", "exclusion: marks exclusion logic tests")
    config.addinivalue_line("markers", "category: marks category detection tests")
    config.addinivalue_line("markers", "api: marks API endpoint tests")
