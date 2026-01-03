# Alfred - Project Context

Personal finance platform: Card comparison + Expense tracking

## Services

| Service | Port | Path |
|---------|------|------|
| Cards API | 8000 | `backend/` |
| Expense API | 8002 | `scripts/expense_pipeline/` |
| Frontend | 5173 | `frontend/` |

## Key Commands

```bash
make dev      # Start all
make logs     # View logs
make health   # Check APIs
```

## Code Patterns

**Python**: Type hints, async/await, Pydantic models
**TypeScript**: Strict mode, no `any`, functional components

## Key Files

- `backend/main.py` - FastAPI app
- `backend/services/scraper.py` - Card Gorilla scraper
- `scripts/expense_pipeline/services/parsers/` - Expense parsers
- `frontend/src/App.tsx` - React entry

## Development Rules

1. Read files before editing
2. Use absolute paths
3. Don't auto-commit
4. Frontend is always running at :5173

## Config

Use `.env` (copy from `.env.example`). Never commit real credentials.
