# QueryCraft – Natural Language to SQL Assistant

> **Speak to your database. Get the query.**

QueryCraft converts natural-language English questions into validated, executable SQLite SELECT queries. It uses Google Gemini AI for query generation and falls back to a rule-based engine when no API key is configured.
**Live Demo:** https://query-craft-brown.vercel.app

---

## Screenshots

> _Screenshots will be added after the application is running. Place PNG files in the `screenshots/` directory._

| Dashboard | Schema Explorer | Query History |
|-----------|-----------------|---------------|
| _(screenshot)_ | _(screenshot)_ | _(screenshot)_ |

---

## Problem Statement

Relational databases hold enormous amounts of valuable information, but accessing that data requires knowing SQL. Most people who would benefit from querying a database do not know SQL. QueryCraft removes that barrier.

## Solution

A web application where you type a question in plain English, the backend converts it to a valid SQL query, you review and optionally edit the query, then execute it and see real results — all without writing a single line of SQL yourself.

---

## Features

- **Natural-language to SQL** via Google Gemini AI (or rule-based Demo Mode without an API key)
- **SQL validation** using SQLGlot — INSERT, UPDATE, DELETE, DROP, and PRAGMA are blocked before execution
- **Read-only SQLite execution** with an authorizer that enforces read-only access at the SQLite level
- **SQL explanation** — plain-English breakdown of every clause
- **Monaco Editor** for SQL inspection and editing with syntax highlighting
- **Schema Explorer** — browse tables, columns, types, primary keys, and foreign keys
- **Query History** — session history saved in localStorage
- **CSV export** of query results
- **Two sample databases**: University and Company
- **Halloween-inspired dark UI** — professional developer dashboard with a subtle seasonal atmosphere

---

## Architecture Overview

```
┌────────────────────────────────────┐
│          React 19 Frontend         │
│  Vite · TypeScript · Tailwind CSS  │
│  TanStack Query · React Router     │
│  Monaco Editor · Lucide React      │
└───────────────┬────────────────────┘
                │ HTTP REST API
                │ /api/*
┌───────────────▼────────────────────┐
│          FastAPI Backend           │
│  Python 3.11+ · Pydantic v2        │
│                                    │
│  ┌────────────┐  ┌───────────────┐ │
│  │  Gemini AI │  │ Fallback Gen  │ │
│  └────────────┘  └───────────────┘ │
│  ┌─────────────────────────────┐   │
│  │      SQLGlot Validator      │   │
│  └─────────────────────────────┘   │
│  ┌─────────────────────────────┐   │
│  │   Read-Only SQLite Executor │   │
│  └─────────────────────────────┘   │
│  ┌────────────┐ ┌───────────────┐  │
│  │University  │ │   Company     │  │
│  │  SQLite    │ │   SQLite      │  │
│  └────────────┘ └───────────────┘  │
└────────────────────────────────────┘
```

---

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React 19, TypeScript, Vite, Tailwind CSS |
| UI Components | shadcn/ui primitives, Lucide React, Monaco Editor |
| State Management | TanStack Query (react-query) |
| Routing | React Router v6 |
| Backend | Python 3.11+, FastAPI, Uvicorn |
| Data Models | SQLAlchemy, Pydantic v2 |
| SQL Validation | SQLGlot (SQLite dialect) |
| AI Integration | Google Gen AI Python SDK (google-genai) |
| Database | SQLite (two sample files) |
| Testing | Pytest + HTTPX (backend), Vitest + React Testing Library (frontend) |

---

## Database Schema

### University Database
- **departments** (id, name, building)
- **students** (id, name, age, email, department_id FK, admission_year, cgpa)
- **professors** (id, name, department_id FK, designation)
- **courses** (id, course_name, credits, department_id FK, professor_id FK)
- **enrollments** (id, student_id FK, course_id FK, marks, semester, academic_year)

Seed data: 5 departments · 30 students · 8 professors · 12 courses · 50+ enrollments

### Company Database
- **departments** (id, name, location)
- **employees** (id, name, email, age, salary, department_id FK, joining_date)
- **projects** (id, name, budget, department_id FK, status)
- **employee_projects** (id, employee_id FK, project_id FK, role)

Seed data: 5 departments · 30 employees · 10 projects · 50+ assignments

---

## AI Integration

QueryCraft uses the official **google-genai** Python SDK. The backend:
1. Loads the actual database schema from SQLite metadata.
2. Builds a system prompt that includes schema context, SQL rules, and the SQLite dialect.
3. Calls `client.models.generate_content()` with structured JSON output configuration.
4. Parses the returned `{ sql, explanation, warnings, clarification_required }` JSON.
5. Passes the generated SQL through the SQLGlot validation pipeline before returning it.

The API key is loaded from the backend `GEMINI_API_KEY` environment variable and never sent to the frontend.

---

## SQL Validation and Security

Every SQL string — whether AI-generated or user-edited — passes through this pipeline before execution:

1. **Parse** using SQLGlot with SQLite dialect. Reject parse errors.
2. **Single statement** only. Multiple statements (`;`-separated) are rejected.
3. **SELECT only**. The root expression must be `SELECT` or a CTE wrapping `SELECT`.
4. **AST walk** for forbidden node types: `Insert`, `Update`, `Delete`, `Drop`, `Create`, `Alter`, `Command` (PRAGMA/ATTACH/DETACH).
5. **Table validation** against the actual schema. Unknown tables are rejected.
6. **LIMIT injection** — adds `LIMIT MAX_QUERY_ROWS` if no LIMIT is present.

Execution additional guards:
- SQLite opened with `file:path?mode=ro` URI
- `PRAGMA query_only = 1`
- SQLite authorizer denying all non-read operations (INSERT, UPDATE, DELETE, DDL)
- Progress handler for query timeout
- Row count capped at `MAX_QUERY_ROWS`

---

## Kiro Development Workflow

This project was built using the Kiro IDE spec-driven workflow:

```
.kiro/
  specs/querycraft/
    requirements.md   EARS-notation user stories and functional requirements
    design.md         Architecture, API contracts, data model, validation pipeline
    tasks.md          Phased implementation task list with status tracking
  steering/
    product.md        Product vision and core workflow (always included)
    architecture.md   Stack and module boundaries (always included)
    coding-standards.md  Python/TypeScript conventions (always included)
    security.md       SQL safety rules and security checklist (always included)
  hooks/
    backend-tests.json   Runs pytest on backend Python file saves
    frontend-format.json  Runs ESLint on frontend TSX file saves
  agents/
    sql-reviewer.json    Custom agent for reviewing SQL safety and execution code
```

---

## Prerequisites

- **Node.js** 18+ and npm 9+
- **Python** 3.11+
- A Google Gemini API key (optional — the app runs in Demo Mode without one)
  - Get a free key at: https://aistudio.google.com/app/apikey

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/kanishkaharshini/QueryCraft.git
cd QueryCraft
```

### 2. Backend setup

```bash
cd backend

# Create virtual environment
python -m venv .venv

# Activate it
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

### 3. Frontend setup

```bash
cd frontend
npm install
cp .env.example .env
# Edit .env if the backend runs on a different port
```

---

## Environment Variable Configuration

### Backend (`backend/.env`)

| Variable | Required | Default | Description |
|---|---|---|---|
| `GEMINI_API_KEY` | No | — | Google Gemini API key. Leave empty for Demo Mode. |
| `GEMINI_MODEL` | No | `gemini-3.5-flash-lite` | Gemini model identifier. |
| `APP_ENV` | No | `development` | `development` or `production` |
| `DEBUG` | No | `true` | Enable debug logging |
| `BACKEND_HOST` | No | `127.0.0.1` | Server bind host |
| `BACKEND_PORT` | No | `8000` | Server bind port |
| `FRONTEND_ORIGIN` | No | `http://localhost:5173` | CORS allowed origin |
| `MAX_QUERY_ROWS` | No | `100` | Maximum rows returned per query |
| `QUERY_TIMEOUT_SECONDS` | No | `5` | Query execution timeout |

### Frontend (`frontend/.env`)

| Variable | Required | Default | Description |
|---|---|---|---|
| `VITE_API_BASE_URL` | No | `http://localhost:8000/api` | Backend API base URL |

---

## Running the Application

### Start the backend

```bash
cd backend
# Activate your virtual environment first
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The backend will:
- Create `data/university.db` and `data/company.db` on first run
- Seed them with realistic sample data
- Print the AI mode (Gemini or Demo) to the console

### Start the frontend

```bash
cd frontend
npm run dev
```

Open **http://localhost:5173** in your browser.

---

## API Documentation

With the backend running, visit:
- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc

---

## Sample Questions

### University Database
- Show all students.
- Find students older than 20.
- Count students in each department.
- List students enrolled in Computer Science courses.
- Find the top 5 students by marks.
- Show all professors and their departments.

### Company Database
- Show all employees.
- Find employees earning more than 50000.
- List employees in the Engineering department.
- Find the highest-paid employees.
- Count employees in each department.
- Show employees working on more than two projects.

---

## Running Tests

### Backend tests

```bash
cd backend
# Activate virtual environment first
python -m pytest tests/ -v
```

Expected: **68 tests pass**. No Gemini API key required — the AI service is mocked.

### Frontend tests

```bash
cd frontend
npm run test
```

Expected: **21 tests pass**.

### Production build

```bash
cd frontend
npm run build
```

Output is in `frontend/dist/`.

---

## Known Limitations

- Only the two provided sample databases are available. You cannot connect your own database in this MVP.
- Demo Mode supports a limited set of common questions only. Configure a Gemini API key for full natural-language support.
- Query results are capped at 100 rows.
- History is stored in `localStorage` and is lost when browser storage is cleared.
- No authentication or multi-user sessions.
- SQLite databases are stored on the local filesystem. For cloud deployment, a persistent disk is required.

---

## Deployment

**Live App:** https://query-craft-brown.vercel.app  
**Live API:** https://querycraft-v05z.onrender.com/api/health

### Backend (Render)

1. Create a new Render **Web Service** connected to this repository.
2. Set **Root Directory** to `backend`.
3. **Build Command:** `pip install -r requirements.txt`
4. **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Set the following **Environment Variables** in Render:
   - `PYTHON_VERSION=3.11.11`
   - `APP_ENV=production`
   - `DEBUG=false`
   - `GEMINI_API_KEY=<your-gemini-api-key>` *(optional — omit for Demo Mode)*
   - `GEMINI_MODEL=gemini-3.5-flash-lite`
   - `FRONTEND_ORIGIN=https://query-craft-brown.vercel.app` *(exact Vercel URL, no trailing `/`)*
   - `MAX_QUERY_ROWS=100`
   - `QUERY_TIMEOUT_SECONDS=5`
6. **Database note:** A Render Persistent Disk is **optional** because `ensure_databases` automatically creates and seeds the read-only SQLite databases (`data/university.db` and `data/company.db`) on startup. If you want to persist files across restarts, attach a disk at `/data` and set `UNIVERSITY_DB_PATH=/data/university.db` and `COMPANY_DB_PATH=/data/company.db`.
7. Never commit real `.env` files or API keys to GitHub. Always configure secrets in Render's Environment Variables.

### Frontend (Vercel)

1. Import this repository into Vercel and set **Root Directory** to `frontend`.
2. **Framework Preset:** `Vite` (Build Command: `npm run build`, Output Directory: `dist`).
3. Add a **Config** (non-secret) environment variable in Vercel:
   - `VITE_API_BASE_URL=https://querycraft-v05z.onrender.com/api`
4. Deploy (or **Redeploy** after adding `VITE_API_BASE_URL` so Vite bundles it).
5. `frontend/vercel.json` configures SPA rewrites so refreshing `/schema`, `/history`, or `/about` routes cleanly to `index.html`.

   ---

## Future Improvements

- Support user-supplied database connections (PostgreSQL, MySQL).
- Save query history to the backend for cross-device persistence.
- Export schema diagrams as SVG.
- Query result visualization (charts).
- Shareable query links.
- Fine-tuned model for SQL generation with database-specific optimization.
- Authentication and workspace support for teams.
