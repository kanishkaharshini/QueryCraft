# QueryCraft – Design Specification

## 1. Architecture Overview

QueryCraft uses a client-server architecture with a React SPA frontend and a FastAPI backend. The two communicate exclusively through a versioned REST API. The SQLite databases reside on the backend server and are never exposed directly.

```
┌─────────────────────────────────────────┐
│              React Frontend             │
│  (Vite + TypeScript + Tailwind + ShadCN)│
│                                         │
│  Pages: Dashboard, Schema, History, About│
│  State: TanStack Query + localStorage   │
└───────────────┬─────────────────────────┘
                │ HTTP REST (JSON)
                │ /api/*
┌───────────────▼─────────────────────────┐
│             FastAPI Backend             │
│                                         │
│  Routes → Services → Database / AI      │
│                                         │
│  ┌──────────┐  ┌──────────┐             │
│  │ Gemini   │  │ Fallback │  AI Layer   │
│  │ Service  │  │ Generator│             │
│  └──────────┘  └──────────┘             │
│  ┌──────────────────────────┐           │
│  │   SQLGlot Validator      │           │
│  └──────────────────────────┘           │
│  ┌──────────────────────────┐           │
│  │  Read-Only SQLite Exec   │           │
│  └──────────────────────────┘           │
│  ┌────────────┐ ┌────────────┐          │
│  │ University │ │  Company   │ Databases│
│  │ SQLite DB  │ │ SQLite DB  │          │
│  └────────────┘ └────────────┘          │
└─────────────────────────────────────────┘
```

---

## 2. Frontend Architecture

### 2.1 Directory Structure

```
frontend/src/
  components/
    layout/      Sidebar.tsx, Header.tsx
    query/       QueryInput.tsx, ExampleQuestions.tsx, SqlEditor.tsx,
                 QueryResults.tsx, SqlExplanation.tsx, QueryStatus.tsx
    schema/      SchemaExplorer.tsx, TableDetails.tsx
    history/     QueryHistory.tsx
    ui/          Reusable ShadCN wrappers and primitives
  pages/
    Dashboard.tsx
    SchemaPage.tsx
    HistoryPage.tsx
    AboutPage.tsx
  hooks/
    useQueryGenerator.ts   TanStack Query mutation for POST /query/generate
    useQueryExecutor.ts    TanStack Query mutation for POST /query/execute
  services/
    api.ts                 Axios/fetch wrapper, base URL from env
  types/
    index.ts               Shared TypeScript interfaces
  utils/
    formatters.ts          CSV export, date formatting
  App.tsx
  main.tsx
```

### 2.2 Routing

React Router v6 with the following routes:
- `/`          → Dashboard
- `/schema`    → Schema Explorer
- `/history`   → Query History
- `/about`     → About

### 2.3 State Management

- TanStack Query handles all API calls, caching, loading states, and error states.
- Query history is stored in `localStorage` under the key `qc_history`.
- Database selection is React context shared across pages.

### 2.4 Design System

Base colors defined in `tailwind.config.ts` with CSS variables:
- `--color-bg`: #111113
- `--color-sidebar`: #17171B
- `--color-card`: #1D1D23
- `--color-elevated`: #24242B
- `--color-orange`: #E58A35
- `--color-purple`: #7454A5
- `--color-text`: #F4F1EC
- `--color-muted`: #A3A0A8
- `--color-border`: #34343B

Font stack: Inter for UI, JetBrains Mono / Fira Code for SQL code.

---

## 3. Backend Architecture

### 3.1 Directory Structure

```
backend/app/
  main.py              FastAPI app factory, CORS, lifespan events
  config.py            Pydantic Settings (env-driven configuration)
  api/routes/
    health.py          GET /api/health
    databases.py       GET /api/databases
    schema.py          GET /api/databases/{id}/schema, /tables
    queries.py         POST /api/query/generate, /execute, GET /examples/{id}
  services/
    gemini_service.py  Google Gen AI SDK integration
    sql_generator.py   Dispatches to Gemini or fallback
    sql_validator.py   SQLGlot validation pipeline
    query_executor.py  Read-only SQLite execution
    schema_service.py  Schema introspection
    explanation_service.py  Clause-by-clause explanation builder
  database/
    models.py          SQLAlchemy declarative models for both DBs
    connection.py      Engine factory, read-only connection helper
    seed.py            Idempotent seeding logic
  schemas/
    request.py         Pydantic request models
    response.py        Pydantic response models
  utils/
    errors.py          Custom exceptions, error sanitizer
```

### 3.2 Application Startup (Lifespan)

On startup:
1. Load `Settings` from environment / `.env`.
2. For each sample database, call `seed.ensure_initialized()` which creates the file and seeds data only if the file does not exist.
3. Validate that database files are accessible.
4. Log AI mode (Gemini or Fallback) without printing the key.

### 3.3 Configuration (`config.py`)

```python
class Settings(BaseSettings):
    gemini_api_key: Optional[str] = None
    gemini_model: str = "gemini-2.0-flash"
    app_env: str = "development"
    debug: bool = True
    backend_host: str = "127.0.0.1"
    backend_port: int = 8000
    frontend_origin: str = "http://localhost:5173"
    max_query_rows: int = 100
    query_timeout_seconds: int = 5
    university_db_path: str = "data/university.db"
    company_db_path: str = "data/company.db"

    @property
    def ai_enabled(self) -> bool:
        return bool(self.gemini_api_key)
```

---

## 4. Database Design

### 4.1 University Database (`data/university.db`)

```
departments (id PK, name, building)
      │
      ├──< students (id PK, name, age, email, department_id FK, admission_year, cgpa)
      │
      ├──< professors (id PK, name, department_id FK, designation)
      │
      └──< courses (id PK, course_name, credits, department_id FK, professor_id FK)
                │
                └──< enrollments (id PK, student_id FK, course_id FK, marks, semester, academic_year)
```

### 4.2 Company Database (`data/company.db`)

```
departments (id PK, name, location)
      │
      ├──< employees (id PK, name, email, age, salary, department_id FK, joining_date)
      │
      └──< projects (id PK, name, budget, department_id FK, status)
                │
                └──< employee_projects (id PK, employee_id FK, project_id FK, role)
```

---

## 5. API Contracts

### 5.1 GET /api/health
```json
{
  "status": "ok",
  "ai_mode": "gemini" | "fallback",
  "model": "gemini-2.0-flash" | null,
  "version": "1.0.0"
}
```

### 5.2 GET /api/databases
```json
[
  { "id": "university", "name": "University Database", "table_count": 5 },
  { "id": "company", "name": "Company Database", "table_count": 4 }
]
```

### 5.3 GET /api/databases/{database_id}/schema
```json
{
  "database_id": "university",
  "tables": [
    {
      "name": "students",
      "row_count": 30,
      "columns": [
        { "name": "id", "type": "INTEGER", "primary_key": true, "nullable": false },
        { "name": "department_id", "type": "INTEGER", "primary_key": false,
          "nullable": true, "foreign_key": { "table": "departments", "column": "id" } }
      ]
    }
  ]
}
```

### 5.4 POST /api/query/generate
Request:
```json
{ "database_id": "university", "question": "Show all students older than 20" }
```
Response:
```json
{
  "sql": "SELECT * FROM students WHERE age > 20;",
  "explanation": "...",
  "mode": "ai" | "fallback",
  "warnings": [],
  "clarification_required": false
}
```

### 5.5 POST /api/query/execute
Request:
```json
{ "database_id": "university", "sql": "SELECT * FROM students LIMIT 10;" }
```
Response:
```json
{
  "columns": ["id", "name", "age"],
  "rows": [[1, "Alice", 21]],
  "row_count": 1,
  "execution_time_ms": 4.2,
  "success": true,
  "error": null
}
```

### 5.6 GET /api/query/examples/{database_id}
```json
{
  "database_id": "university",
  "examples": [
    "Show all students.",
    "Find students older than 20."
  ]
}
```

---

## 6. AI Request and Response Flow

```
User question
    │
    ▼
sql_generator.generate(question, db_id)
    │
    ├─[ai_enabled=True]──► gemini_service.generate(question, schema_context)
    │                           │
    │                           ▼
    │                    Build system prompt with schema
    │                           │
    │                           ▼
    │                    Call Gemini API (structured JSON output)
    │                           │
    │                           ▼
    │                    Parse response: { sql, explanation, warnings }
    │                           │
    │                           ▼
    │                    sql_validator.validate(sql, db_id)
    │                           │
    │                           ▼
    │                    Return GenerateResponse
    │
    └─[ai_enabled=False]─► fallback_generator.generate(question, db_id)
                                │
                                ▼
                         Intent matching (regex / keywords)
                                │
                                ▼
                         Template substitution
                                │
                                ▼
                         sql_validator.validate(sql, db_id)
                                │
                                ▼
                         Return GenerateResponse (mode="fallback")
```

---

## 7. SQL Validation Pipeline

```
raw_sql (string)
    │
    ▼
1. Strip / normalize whitespace
    │
    ▼
2. SQLGlot.parse(sql, dialect="sqlite")
   → ParseError → reject
    │
    ▼
3. Count statements → more than 1 → reject
    │
    ▼
4. Check root node is SELECT or CTE-SELECT → reject if not
    │
    ▼
5. Walk AST for forbidden node types:
   Insert, Update, Delete, Drop, Create, Alter, Replace,
   Command (PRAGMA/ATTACH/DETACH) → reject if found
    │
    ▼
6. Extract referenced table names
   → check against schema → reject unknown tables
    │
    ▼
7. Inject LIMIT if not present (cap at MAX_QUERY_ROWS)
    │
    ▼
8. Return validated SQL string
```

---

## 8. Query Execution

```python
def execute_query(sql, db_path):
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.execute("PRAGMA query_only = 1")
    conn.set_authorizer(read_only_authorizer)
    conn.set_progress_handler(timeout_handler, 1000)
    cursor = conn.execute(sql)
    rows = cursor.fetchmany(MAX_QUERY_ROWS)
    return columns, rows, execution_time_ms
```

The authorizer returns `sqlite3.SQLITE_DENY` for all operations except `SQLITE_SELECT` and `SQLITE_READ`.

---

## 9. Error Handling Strategy

| Layer | Error | Response |
|---|---|---|
| Validation | Parse error | HTTP 422, safe message |
| Validation | Forbidden statement | HTTP 400, "Only SELECT queries are allowed" |
| Validation | Unknown table | HTTP 400, "Referenced table does not exist" |
| Execution | Timeout | HTTP 408, "Query exceeded timeout" |
| Execution | SQLite error | HTTP 500, sanitized message, no path/trace |
| Gemini | API error | Log internally, return fallback result |
| Gemini | Rate limit | HTTP 429, friendly message |
| Config | Missing DB file | HTTP 503, "Database unavailable" |

Frontend error handling:
- TanStack Query `onError` callbacks display toast notifications.
- Empty states shown for zero-row results.
- Inline error banners for execution failures.

---

## 10. Unit Testing Strategy

### Backend (pytest + HTTPX)
- Use `pytest.fixture` with a `TestClient` from FastAPI.
- Seed a fresh in-memory SQLite database per test module.
- Mock `gemini_service` using `unittest.mock.patch`.
- Parametrize SQL validation tests across all forbidden statement types.

### Frontend (Vitest + React Testing Library)
- Mock `api.ts` using `vi.mock`.
- Test component rendering, interaction, and state changes in isolation.
- Use `userEvent` for simulating clicks and typing.
