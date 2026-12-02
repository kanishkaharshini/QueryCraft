# QueryCraft – Implementation Tasks

## Phase 1: Project Initialization and Configuration

- [x] 1.1 Create root project directory structure (querycraft/, backend/, frontend/, .kiro/)
- [x] 1.2 Create .kiro/specs/querycraft/requirements.md
- [x] 1.3 Create .kiro/specs/querycraft/design.md
- [x] 1.4 Create .kiro/specs/querycraft/tasks.md
- [x] 1.5 Create .kiro/steering/ files (product, architecture, coding-standards, security)
- [x] 1.6 Create .kiro/hooks/ files (backend-tests, frontend-format)
- [x] 1.7 Create .kiro/agents/sql-reviewer.json
- [ ] 1.8 Create root README.md with full documentation
- [ ] 1.9 Create root LICENSE (MIT)
- [ ] 1.10 Create root .gitignore
- [ ] 1.11 Initialize backend Python virtual environment and install dependencies
- [ ] 1.12 Initialize frontend with Vite + React + TypeScript

## Phase 2: Backend – Database Models and Seeding

- [ ] 2.1 Create backend/app/config.py (Pydantic Settings)
- [ ] 2.2 Create backend/app/database/models.py (SQLAlchemy models for both DBs)
- [ ] 2.3 Create backend/app/database/connection.py (engine factory, read-only helper)
- [ ] 2.4 Create backend/app/database/seed.py (idempotent seeding for university + company)
- [ ] 2.5 Seed university database: 5 departments, 30 students, 8 professors, 12 courses, 50 enrollments
- [ ] 2.6 Seed company database: 5 departments, 30 employees, 10 projects, 50 employee-project assignments
- [ ] 2.7 Verify both databases initialize correctly on first run

## Phase 3: Backend – Services

- [ ] 3.1 Create backend/app/utils/errors.py (custom exceptions, error sanitizer)
- [ ] 3.2 Create backend/app/services/schema_service.py (schema introspection from SQLite)
- [ ] 3.3 Create backend/app/services/sql_validator.py (SQLGlot-based validation pipeline)
- [ ] 3.4 Create backend/app/services/query_executor.py (read-only SQLite execution with authorizer)
- [ ] 3.5 Create backend/app/services/gemini_service.py (Google Gen AI SDK integration)
- [ ] 3.6 Create backend/app/services/explanation_service.py (clause-by-clause explanation builder)
- [ ] 3.7 Create backend/app/services/sql_generator.py (dispatcher: Gemini or fallback)
- [ ] 3.8 Implement rule-based fallback generator (intent matching + safe templates)

## Phase 4: Backend – API Endpoints

- [ ] 4.1 Create backend/app/schemas/request.py (Pydantic request models)
- [ ] 4.2 Create backend/app/schemas/response.py (Pydantic response models)
- [ ] 4.3 Create backend/app/api/routes/health.py (GET /api/health)
- [ ] 4.4 Create backend/app/api/routes/databases.py (GET /api/databases)
- [ ] 4.5 Create backend/app/api/routes/schema.py (GET /api/databases/{id}/schema and /tables)
- [ ] 4.6 Create backend/app/api/routes/queries.py (POST /api/query/generate, /execute, GET /examples)
- [ ] 4.7 Create backend/app/main.py (app factory, CORS, lifespan, router registration)
- [ ] 4.8 Verify all endpoints return correct HTTP status codes and shapes

## Phase 5: Backend – Tests

- [ ] 5.1 Create backend/tests/test_health.py
- [ ] 5.2 Create backend/tests/test_schema.py
- [ ] 5.3 Create backend/tests/test_sql_validation.py (all forbidden statement types)
- [ ] 5.4 Create backend/tests/test_query_execution.py
- [ ] 5.5 Create backend/tests/test_query_generation.py (AI mocked, fallback)
- [ ] 5.6 Run pytest and confirm all tests pass

## Phase 6: Frontend – Setup and Design System

- [ ] 6.1 Configure tailwind.config.ts with QueryCraft color palette and fonts
- [ ] 6.2 Set up global CSS variables and base styles
- [ ] 6.3 Configure shadcn/ui
- [ ] 6.4 Create frontend/src/types/index.ts (all shared TypeScript interfaces)
- [ ] 6.5 Create frontend/src/services/api.ts (API client with base URL from env)
- [ ] 6.6 Create frontend/src/utils/formatters.ts (CSV export, date/time formatting)

## Phase 7: Frontend – Layout Components

- [ ] 7.1 Create Sidebar.tsx (navigation links, database selector, AI mode badge)
- [ ] 7.2 Create Header.tsx (logo, page title, settings icon)
- [ ] 7.3 Implement responsive mobile navigation (collapsible menu)
- [ ] 7.4 Add QueryCraft ghost logo SVG

## Phase 8: Frontend – Dashboard Page

- [ ] 8.1 Create QueryInput.tsx (large textarea, Generate SQL button, loading state)
- [ ] 8.2 Create ExampleQuestions.tsx (clickable chips for each database)
- [ ] 8.3 Create QueryStatus.tsx (scanning animation, AI/Demo mode indicator)
- [ ] 8.4 Create SqlEditor.tsx (Monaco/CodeMirror with SQL syntax highlighting, copy/edit/run)
- [ ] 8.5 Create SqlExplanation.tsx (clause-by-clause breakdown panel)
- [ ] 8.6 Create QueryResults.tsx (table with columns, rows, row count, execution time, CSV export)
- [ ] 8.7 Create Dashboard.tsx page (compose all query components)
- [ ] 8.8 Wire useQueryGenerator.ts hook (TanStack mutation for POST /query/generate)
- [ ] 8.9 Wire useQueryExecutor.ts hook (TanStack mutation for POST /query/execute)

## Phase 9: Frontend – Schema, History, and About Pages

- [ ] 9.1 Create TableDetails.tsx (expandable table card with columns and key badges)
- [ ] 9.2 Create SchemaExplorer.tsx (fetches real schema, renders all tables)
- [ ] 9.3 Create SchemaPage.tsx
- [ ] 9.4 Create QueryHistory.tsx (session history list with reuse/copy/clear actions)
- [ ] 9.5 Create HistoryPage.tsx
- [ ] 9.6 Create AboutPage.tsx (product explanation, tech stack, security model)

## Phase 10: Frontend – Tests

- [ ] 10.1 Create Dashboard render test
- [ ] 10.2 Create database selector interaction test
- [ ] 10.3 Create example questions click test
- [ ] 10.4 Create generate SQL API call test (mocked)
- [ ] 10.5 Create SQL editor display test
- [ ] 10.6 Create run query results display test (mocked)
- [ ] 10.7 Create error state display test
- [ ] 10.8 Create query history add/clear test
- [ ] 10.9 Create copy SQL test
- [ ] 10.10 Run Vitest and confirm all tests pass

## Phase 11: Integration and Finalization

- [ ] 11.1 Start backend and frontend, test both databases end-to-end
- [ ] 11.2 Test AI generation with a configured GEMINI_API_KEY
- [ ] 11.3 Test fallback mode without an API key
- [ ] 11.4 Test malicious SQL rejection (DROP, DELETE, INSERT, multi-statement)
- [ ] 11.5 Test responsive layout on mobile viewport
- [ ] 11.6 Run production frontend build (vite build)
- [ ] 11.7 Review .env.example files are complete and no .env files are committed
- [ ] 11.8 Verify .kiro directory is fully committed
- [ ] 11.9 Final README review against acceptance criteria
