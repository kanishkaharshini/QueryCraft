---
inclusion: always
---

# QueryCraft – Architecture Steering

## Project Structure

```
QueryCraft/
  .kiro/           Kiro specs, steering, hooks, agents
  frontend/        React 19 + Vite + TypeScript SPA
  backend/         Python 3.11+ FastAPI application
  screenshots/     Project screenshots for README
  README.md
  LICENSE
  .gitignore
```

## Frontend Technology
- React 19, TypeScript, Vite
- Tailwind CSS with custom CSS variables for the design system
- shadcn/ui for accessible component primitives
- Lucide React for icons
- Monaco Editor or CodeMirror for SQL editing
- TanStack Query (react-query) for all API state management
- React Router v6 for client-side routing

## Backend Technology
- Python 3.11+, FastAPI, Uvicorn
- Pydantic v2 for request/response models and settings
- SQLAlchemy for database models and schema management
- SQLGlot for SQL parsing and validation (SQLite dialect)
- Google Gen AI Python SDK (google-genai) for Gemini integration
- python-dotenv for environment loading

## Database
- SQLite, two separate files: `backend/data/university.db` and `backend/data/company.db`
- Databases are created and seeded on first run only (idempotent)
- Never overwrite existing data on restart

## Key Architecture Rules
1. API routes only handle HTTP concerns (validation, response shaping).
2. Business logic lives in services/, not in routes/.
3. Database I/O lives in database/ and query_executor, not scattered across the app.
4. Frontend API calls go through `services/api.ts` only; never directly in components.
5. Presentation components receive data as props; hooks and pages own data fetching.
6. All environment configuration is loaded through `config.py` (Pydantic Settings).
7. No hardcoded database paths, API keys, or URLs in application code.

## API Base URL
- Development: `http://localhost:8000/api`
- Configured via `VITE_API_BASE_URL` in frontend `.env`

## CORS
- Backend accepts requests only from `FRONTEND_ORIGIN` (default: `http://localhost:5173`).

## Module Boundaries
```
routes/ → schemas/ (Pydantic)
routes/ → services/
services/ → database/
services/ → utils/
gemini_service → Google Gen AI SDK (external)
query_executor → SQLite (stdlib)
sql_validator → SQLGlot (library)
```
