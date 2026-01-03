# Alfred - Dependency Versions
# Last Updated: January 2, 2026

## Runtime Environments

| Component | Current | Target (Jan 2026) | Status |
|-----------|---------|-------------------|--------|
| Python | 3.12 | 3.14-slim | UPGRADE |
| Node.js | 20 (Iron) | 24 (Krypton LTS) | UPGRADE |
| Package Manager (Python) | pip | UV 0.9.x | UPGRADE |
| Package Manager (Node) | npm | npm (bundled) | OK |

## Backend Dependencies (Python)

| Package | Current | Target | Status |
|---------|---------|--------|--------|
| fastapi | >=0.104.0 | >=0.115.0 | UPGRADE |
| uvicorn[standard] | >=0.24.0 | >=0.34.0 | UPGRADE |
| starlette | >=0.27.0 | >=0.45.0 | UPGRADE |
| pydantic | >=2.5.0 | >=2.10.0 | UPGRADE |
| pydantic-settings | >=2.1.0 | >=2.7.0 | UPGRADE |
| httpx | >=0.25.0 | >=0.28.0 | UPGRADE |
| slowapi | >=0.1.9 | >=0.1.9 | OK |
| python-dotenv | >=1.0.0 | >=1.0.1 | UPGRADE |
| apscheduler | >=3.10.0 | >=3.11.0 | UPGRADE |
| websockets | >=12.0 | >=14.0 | UPGRADE |
| ruff | >=0.1.0 | >=0.8.0 | UPGRADE |
| pytest | >=7.4.0 | >=8.3.0 | UPGRADE |
| pytest-asyncio | >=0.21.0 | >=0.25.0 | UPGRADE |
| pytest-cov | >=4.1.0 | >=6.0.0 | UPGRADE |
| mypy | >=1.6.0 | >=1.14.0 | UPGRADE |

## Frontend Dependencies (Node.js)

| Package | Current | Target | Status |
|---------|---------|--------|--------|
| react | ^19.2.0 | ^19.2.0 | OK |
| react-dom | ^19.2.0 | ^19.2.0 | OK |
| react-router-dom | ^7.1.0 | ^7.1.0 | OK |
| lucide-react | ^0.562.0 | ^0.468.0 | OK |
| vite | ^7.2.4 | ^7.2.4 | OK |
| tailwindcss | ^4.1.18 | ^4.1.18 | OK |
| typescript | ~5.9.3 | ~5.9.3 | OK |
| @vitejs/plugin-react | ^5.1.1 | ^5.1.1 | OK |
| @tailwindcss/vite | ^4.1.18 | ^4.1.18 | OK |
| eslint | ^9.39.1 | ^9.39.1 | OK |
| prettier | ^3.4.2 | ^3.4.2 | OK |

## Container Images

| Image | Current | Target | Status |
|-------|---------|--------|--------|
| python | 3.12-slim | 3.14-slim | UPGRADE |
| node | 20-alpine | 24-alpine | UPGRADE |
| nginx | 1.25-alpine | 1.27-alpine | UPGRADE |

## Key Changes for January 2026

### 1. Python Package Management: pip -> UV
- UV is a fast Python package installer written in Rust
- 10-100x faster than pip
- Drop-in replacement with better dependency resolution
- Single tool replaces pip, pip-tools, pipx, poetry, pyenv, virtualenv

### 2. Python 3.14 Features
- Performance improvements (faster startup, better JIT)
- Enhanced type annotations
- Improved error messages
- Better async/await support

### 3. Node.js 24 LTS (Krypton)
- Active LTS as of October 2025
- V8 JavaScript engine updates
- Native fetch API improvements
- Better ESM support

## Notes
- All dependencies run in Docker containers only
- No local installations required
- UV replaces pip for all Python package operations
- Frontend dependencies are already at latest versions
