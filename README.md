# Alfred - Personal Finance Intelligence

Real-time Korean credit card comparison and expense tracking platform.

## Quick Start

```bash
# Start everything
make dev

# Open browser
open http://localhost:5173
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |

## Features

- **Card Rankings**: TOP100 credit/debit cards from Card Gorilla
- **Smart Comparison**: Compare up to 5 cards with visual charts
- **AI Recommendations**: Card matching based on spending patterns
- **Expense Tracking**: Parse expenses from Samsung, Hyundai, Kakao Bank
- **Real-time Updates**: WebSocket live updates
- **Korean UI**: Full Korean localization with dark mode

## Architecture

```
Frontend (React + Vite)     Backend (FastAPI)
     :5173                       :8000
        |                          |
        +----------+---------------+
                   |
          +--------+--------+
          |                 |
     Card Gorilla      Gmail/Excel
     (scraping)        (expenses)
```

## Commands

```bash
make dev          # Start development
make logs         # View logs
make status       # Container status
make health       # API health check
make scrape       # Trigger data refresh
make down         # Stop containers
```

## Project Structure

```
alfred/
  backend/          # FastAPI - Cards API (:8000)
    routers/        # API endpoints
    services/       # Scraper, data store, recommendations
  frontend/         # React + TypeScript (:5173)
    src/components/ # UI components
    src/pages/      # Dashboard, Cards, Compare, Recommend
  scripts/          # Expense pipeline (:8002)
    expense_pipeline/
      services/parsers/  # Samsung, Hyundai, Kakao parsers
```

## API Quick Reference

```bash
# Health
curl http://localhost:8000/health

# Get cards
curl "http://localhost:8000/api/cards?limit=10"

# Search
curl "http://localhost:8000/api/cards/search?q=samsung"

# Rankings
curl http://localhost:8000/api/rankings/credit

# Compare cards
curl -X POST http://localhost:8000/api/cards/compare \
  -H "Content-Type: application/json" \
  -d '{"card_ids": ["123", "456"]}'

# Get recommendations
curl -X POST http://localhost:8000/api/cards/recommend \
  -H "Content-Type: application/json" \
  -d '{"user_profile": {"spending_patterns": [{"category": "shopping", "amount": 500000}]}}'
```

Full API docs at http://localhost:8000/docs

## Configuration

**Backend** (`backend/.env`):
```env
DEBUG=true
REFRESH_INTERVAL_MINUTES=30
```

**Expense Pipeline** (`scripts/.env`):
```env
GMAIL_USER=your-email@gmail.com
GMAIL_APP_PASSWORD=xxxx-xxxx-xxxx
EXCEL_PASSWORD=your-password
```

## Development

### Prerequisites
- Docker & Docker Compose
- (Optional) Python 3.11+, Node 20+

### Local Development
```bash
# Backend
cd backend && pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# Frontend (already running - don't start new instances)
# http://localhost:5173
```

### Adding a Parser
1. Create `scripts/expense_pipeline/services/parsers/newprovider.py`
2. Extend `BaseParser` class
3. Register in `parser_service.py`

### Adding an Endpoint
1. Add route in `backend/routers/`
2. Add models in `backend/models.py`
3. Register in `backend/main.py`

## Tech Stack

| Layer | Stack |
|-------|-------|
| Frontend | React 19, TypeScript, Vite, TailwindCSS, shadcn/ui |
| Backend | FastAPI, Pydantic, httpx, APScheduler |
| Infrastructure | Docker, Docker Compose, nginx |

## Supported Card Issuers

Shinhan, Samsung, Hyundai, KB Kookmin, Woori, Hana, Lotte, NH Nonghyup

## Expense Providers

- Samsung Card
- Hyundai Card (encrypted Excel)
- Kakao Bank (Personal & Business)

## License

Educational purposes. Please respect Card Gorilla's terms of service.
