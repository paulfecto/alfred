# Expense Pipeline

A modular expense file parsing and analysis system for Korean financial institutions.

## Overview

The Expense Pipeline provides a robust infrastructure for parsing expense files from various Korean financial providers:

- **Samsung Card** (삼성카드) - Credit card statements
- **Hyundai Card** (현대카드) - Credit card statements (encrypted)
- **Kakao Bank** (카카오뱅크) - Bank account statements (encrypted, personal/business)

## Architecture

```
expense_pipeline/
  config.py                    # Configuration and settings
  models/
    expense.py                 # Expense data models
    response.py                # API response models
  services/
    parser_service.py          # Parser orchestration
    parsers/
      base.py                  # BaseParser abstract class
      samsung.py               # Samsung Card parser
      hyundai.py               # Hyundai Card parser
      kakaobank.py             # Kakao Bank parser
  utils/
    excel.py                   # Excel decryption utilities
    category.py                # Category detection
    exclusion.py               # Exclusion logic
  api/
    routes/                    # FastAPI endpoints
  tests/                       # Test suite
```

## Quick Start

### Using the Parser Service

```python
from expense_pipeline.services.parser_service import ParserService

# Initialize the service
service = ParserService(password="your_excel_password")

# Parse all available files
transactions = service.parse_all()

# Or parse specific providers
transactions = service.parse_all(providers=["samsung", "kakao_personal"])

# Get statistics
stats = service.get_stats()
print(f"Total: {stats['total']}, Included: {stats['included']}")
```

### Using Individual Parsers

```python
from pathlib import Path
from expense_pipeline.services.parsers import (
    SamsungCardParser,
    HyundaiCardParser,
    KakaoBankParser,
)

# Samsung Card (unencrypted)
parser = SamsungCardParser()
transactions = parser.parse(Path("/path/to/samsung.xlsx"))

# Hyundai Card (encrypted)
parser = HyundaiCardParser(password="your_password")
transactions = parser.parse(Path("/path/to/hyundai.xlsx"))

# Kakao Bank Personal
parser = KakaoBankParser(password="your_password", is_business=False)
transactions = parser.parse(Path("/path/to/kakao_personal.xlsx"))

# Kakao Bank Business (marks employee card transactions)
parser = KakaoBankParser(password="your_password", is_business=True)
transactions = parser.parse(Path("/path/to/kakao_business.xlsx"))
```

### Safe Parsing with Error Handling

```python
from expense_pipeline.services.parsers import SamsungCardParser

parser = SamsungCardParser()
result = parser.parse_safe(file_path)

if result.success:
    print(f"Parsed {result.total_transactions} transactions")
    print(f"Included: {result.included_count}")
    print(f"Excluded: {result.excluded_count}")
else:
    print(f"Parsing failed: {result.errors}")
```

## Parser Specifications

### Samsung Card (삼성카드)

- **File Format**: Standard OOXML (.xlsx)
- **Sheet Name**: "■ 국내이용내역"
- **Header Row**: 1
- **Data Rows**: 2+
- **Encryption**: None
- **Columns**: 카드번호, 본인가족구분, 승인일자, 승인시각, 가맹점명, 승인금액(원), 일시불할부구분, 할부개월, 승인번호, 취소여부

### Hyundai Card (현대카드)

- **File Format**: Password-protected OOXML (.xlsx)
- **Sheet**: Active sheet
- **Header Row**: 9
- **Data Rows**: 10+
- **Encryption**: Yes (password required)
- **Columns**: 이용일, 카드번호, 가맹점명, 이용 금액, 부가세, 관계, 할부, 상태

### Kakao Bank (카카오뱅크)

- **File Format**: Password-protected OOXML (.xlsx)
- **Sheet**: Active sheet
- **Header Row**: 11
- **Data Rows**: 12+
- **Data Columns**: B-H (index 1-7)
- **Encryption**: Yes (password required)
- **Columns**: 거래일시, 구분, 거래금액, 거래 후 잔액, 거래구분, 내용, 메모
- **Special**: Business accounts mark "체크카드결제" as employee card transactions

## Expense Model

```python
class Expense(BaseModel):
    source: str                    # Provider name (삼성카드, 현대카드, etc.)
    date: datetime                 # Transaction date/time
    type: str                      # Transaction type (입금/출금)
    amount: int                    # Amount in KRW (always positive)
    balance: Optional[int]         # Balance after transaction
    category: str                  # Detected category
    description: str               # Merchant/transaction description
    memo: str                      # User memo
    notes: str                     # Additional notes
    card_number: str               # Last 4 digits
    include_in_calc: bool          # Include in spending calculations
    exclusion_reason: Optional[str] # Reason for exclusion
    employee_card: bool            # Employee card transaction (business)
```

## Category Detection

Transactions are automatically categorized based on keywords:

| Category | Korean | Examples |
|----------|--------|----------|
| cafe | 카페/베이커리 | 스타벅스, 투썸, 메가커피 |
| mart | 마트/편의점 | GS25, CU, 이마트 |
| restaurant | 외식 | 맥도날드, 피자, 치킨 |
| delivery | 배달앱 | 배달의민족, 쿠팡이츠 |
| ott | OTT/스트리밍 | 넷플릭스, 유튜브, 웨이브 |
| saas | SaaS/개발도구 | Claude, AWS, GitHub |
| transport | 대중교통 | 택시, KTX, 지하철 |
| gas | 주유 | GS칼텍스, SK에너지 |
| shopping | 쇼핑 | 쿠팡, 무신사, 11번가 |
| all | 전체 | (default) |

## Exclusion Rules

Transactions are automatically excluded from spending calculations when matching:

| Reason | Korean | Patterns |
|--------|--------|----------|
| internal_transfer | 내부 이체 | 계좌이체, 자동이체, 본인이체 |
| credit_card_payment | 카드 결제 | 삼성카드, 현대카드, 카드대금 |
| loan_repayment | 대출 상환 | 대출, 상환, 원리금 |
| atm_withdrawal | ATM 출금 | ATM, 현금인출 |
| cancelled | 취소/환불 | 취소, 환불, 반품 |
| verification | 인증/테스트 | 인증, 테스트 |
| loan_proceeds | 대출 입금 | 대출실행, 대출금 |

## Exception Handling

The parsers provide structured exception handling:

```python
from expense_pipeline.services.parsers import (
    ParserError,           # Base exception
    FileValidationError,   # File validation failed
    DecryptionError,       # Decryption failed
    ParseError,            # Parsing failed (with row info)
)

try:
    transactions = parser.parse(file_path)
except FileValidationError as e:
    print(f"File error: {e.message}")
except DecryptionError as e:
    print(f"Decryption failed: {e.message}")
except ParseError as e:
    print(f"Parse error at row {e.row_number}: {e.message}")
```

## Running Tests

```bash
cd scripts/expense_pipeline
pytest tests/ -v

# Run specific test categories
pytest tests/ -v -m parser      # Parser tests only
pytest tests/ -v -m exclusion   # Exclusion logic tests
pytest tests/ -v -m category    # Category detection tests

# With coverage
pytest tests/ --cov=. --cov-report=html
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| GMAIL_USER | paul.hong.ca@gmail.com | Gmail account for email downloads |
| GMAIL_APP_PASSWORD | | Gmail app password |
| EXCEL_PASSWORD | 880730 | Default password for encrypted files |
| EXPENSE_DIR | ~/Downloads/expensis 2025 | Directory containing expense files |

## API Endpoints

The expense pipeline provides a FastAPI-based REST API:

- `GET /parse/providers` - List supported providers
- `POST /parse/file/{provider}` - Parse a single file
- `POST /parse/all` - Parse all available files
- `GET /parse/transactions` - Get parsed transactions
- `GET /parse/files` - Get file status

## Development

### Adding a New Parser

1. Create a new file in `services/parsers/` (e.g., `shinhan.py`)
2. Extend `BaseParser` and implement required methods:

```python
from .base import BaseParser, DecryptionError
from ..models.expense import Expense

class ShinhanCardParser(BaseParser):
    SOURCE_NAME = "신한카드"
    REQUIRES_PASSWORD = True

    def _load_workbook(self, file_path: Path) -> Workbook:
        # Load and optionally decrypt the workbook
        pass

    def parse(self, file_path: Path) -> list[Expense]:
        self.validate_file(file_path)
        # Parse logic here
        pass
```

3. Register in `services/parsers/__init__.py`
4. Add to `PARSER_REGISTRY` in `services/parser_service.py`
5. Add tests in `tests/test_shinhan_parser.py`

### Adding Category Keywords

Edit `utils/category.py`:

```python
CATEGORY_KEYWORDS = {
    "new_category": ["keyword1", "keyword2", "..."],
    # ...
}
```

### Adding Exclusion Patterns

Edit `utils/exclusion.py`:

```python
EXCLUSION_PATTERNS = {
    "new_reason": ["pattern1", "pattern2", "..."],
    # ...
}
```
