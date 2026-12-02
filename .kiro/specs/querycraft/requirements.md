# QueryCraft – Requirements Specification

## Overview
QueryCraft is a web application that converts natural-language questions into validated, executable SQLite SELECT queries using the Google Gemini AI API, with a rule-based fallback when no API key is configured.

---

## User Stories

### US-01: Natural Language to SQL
As a user with no SQL knowledge,
I want to type a question in plain English,
So that I get a valid SQL query without writing any code.

### US-02: SQL Inspection and Editing
As a user who understands some SQL,
I want to review and edit the generated query before running it,
So that I can refine or correct it.

### US-03: Safe Query Execution
As a user,
I want to execute the generated query against a sample database,
So that I see real results and can verify the query is correct.

### US-04: SQL Explanation
As a beginner,
I want a plain-English explanation of the generated SQL,
So that I can learn what each clause does.

### US-05: Database Schema Exploration
As a user,
I want to browse the tables, columns, and relationships of the selected database,
So that I understand what data is available.

### US-06: Query History
As a user,
I want to review the queries I generated this session,
So that I can re-use or reference them without re-typing.

### US-07: Database Switching
As a user,
I want to switch between University and Company sample databases,
So that I can explore different data models.

### US-08: Fallback Mode
As a user without a Gemini API key configured,
I want the application to still function in demo mode,
So that I can evaluate the product.

---

## Functional Requirements

### FR-01: Natural Language Input
WHEN the user enters a natural-language question and clicks Generate SQL,
THE SYSTEM SHALL send the question along with the selected database schema to the AI service and return a validated SQL query.

### FR-02: AI-Powered Generation
WHEN a valid GEMINI_API_KEY is present in the backend environment,
THE SYSTEM SHALL use the Google Gemini API to generate SQL from the natural-language question.

### FR-03: Fallback Generation
WHEN no GEMINI_API_KEY is configured,
THE SYSTEM SHALL activate rule-based fallback mode and display a clear "Demo Mode" indicator.

### FR-04: Mode Indicator
WHEN the backend is running,
THE SYSTEM SHALL display whether AI Mode or Demo Mode is active in the UI.

### FR-05: SQL Validation
WHEN the AI or fallback service produces a SQL string,
THE SYSTEM SHALL validate the SQL using SQLGlot before it is displayed or executed, rejecting any non-SELECT or multi-statement query.

### FR-06: SQL Editing
WHEN a SQL query has been generated and displayed,
THE SYSTEM SHALL allow the user to edit it in a syntax-highlighted code editor.

### FR-07: Query Execution
WHEN the user clicks Run Query,
THE SYSTEM SHALL execute the SQL against the selected read-only SQLite database and return actual rows.

### FR-08: Results Display
WHEN query execution succeeds,
THE SYSTEM SHALL display columns, rows, row count, and execution time in a responsive table.

### FR-09: CSV Export
WHEN query results are displayed,
THE SYSTEM SHALL allow the user to download the results as a CSV file.

### FR-10: SQL Explanation
WHEN a SQL query has been generated,
THE SYSTEM SHALL display a plain-English explanation of the query, broken down by SQL clause.

### FR-11: Schema Explorer
WHEN the user navigates to the Schema Explorer,
THE SYSTEM SHALL retrieve and display the actual schema of the selected database, including tables, columns, data types, primary keys, foreign keys, and row counts.

### FR-12: Query History
WHEN the user generates SQL,
THE SYSTEM SHALL save the question, SQL, database, timestamp, and execution status to session storage.

### FR-13: History Reuse
WHEN viewing query history,
THE SYSTEM SHALL allow the user to re-open a previous question or copy its SQL.

### FR-14: Database Selection
WHEN the user selects a different database,
THE SYSTEM SHALL update all schema information, example questions, and query context to match the new selection.

### FR-15: Example Questions
WHEN the application loads or the database changes,
THE SYSTEM SHALL display clickable example questions for the active database.

### FR-16: Safe Database Initialization
WHEN the backend starts,
THE SYSTEM SHALL create and seed the sample databases only if they do not already exist, preserving any existing data.

---

## Non-Functional Requirements

### NFR-01: Security
The application SHALL never execute SQL that is not a read-only SELECT statement.
The application SHALL use a SQLite read-only connection and an authorizer that blocks all write operations.
The application SHALL never expose the GEMINI_API_KEY to the frontend.
The application SHALL never allow users to supply arbitrary database paths.

### NFR-02: Performance
Query execution SHALL complete within the configurable QUERY_TIMEOUT_SECONDS limit (default 5 seconds).
The API SHALL respond to generate and execute requests within 10 seconds under normal conditions.
Result sets SHALL be capped at MAX_QUERY_ROWS rows (default 100).

### NFR-03: Reliability
The application SHALL remain functional in Demo Mode without an AI API key.
The application SHALL display clear error messages for validation failures, execution errors, and AI service failures.

### NFR-04: Maintainability
The codebase SHALL follow the architecture conventions in the design specification.
Frontend and backend concerns SHALL be clearly separated.
API credentials SHALL be managed only through environment variables.

### NFR-05: Usability
The UI SHALL be responsive on desktop and mobile.
The UI SHALL display appropriate loading, empty, error, and success states.
The UI SHALL provide accessible color contrast.

---

## Acceptance Criteria

### AC-01: Backend health endpoint returns JSON with AI mode status.
### AC-02: Both sample databases initialize and seed on first run.
### AC-03: Schema endpoint returns actual column metadata for each database.
### AC-04: Generate endpoint returns valid SQL for natural-language questions.
### AC-05: Execute endpoint returns real rows from the SQLite database.
### AC-06: INSERT/UPDATE/DELETE/DROP SQL is rejected with an error response.
### AC-07: Multi-statement SQL is rejected with an error response.
### AC-08: Fallback mode activates and is labeled clearly when no API key is set.
### AC-09: Frontend displays results in a table with column headings and row count.
### AC-10: CSV export downloads a valid file with column headers.
### AC-11: Query history entries persist within the browser session.
### AC-12: Schema Explorer shows tables, columns, types, and key indicators.
### AC-13: Database selector switches context for schema, examples, and generation.
### AC-14: Backend and frontend automated tests pass.
### AC-15: Production frontend build completes without errors.

---

## Security Requirements

### SR-01: SQL Allowlist
Only SELECT statements and SELECT-based CTEs are permitted for execution.

### SR-02: Statement Count
Exactly one SQL statement per execution request is allowed.

### SR-03: Read-Only Connection
Database connections used for query execution SHALL be opened with SQLite URI mode `?mode=ro` and `query_only=1 PRAGMA`.

### SR-04: Authorizer
An SQLite authorizer callback SHALL deny SQLITE_INSERT, SQLITE_UPDATE, SQLITE_DELETE, SQLITE_CREATE_TABLE, SQLITE_DROP_TABLE, SQLITE_ATTACH, SQLITE_DETACH, and all PRAGMA operations.

### SR-05: Table and Column Validation
The validator SHALL confirm that all referenced tables and columns exist in the selected database schema before execution.

### SR-06: No Path Traversal
The execute endpoint SHALL accept only the string identifiers "university" and "company" as database IDs; any other value SHALL return HTTP 400.

### SR-07: Error Sanitization
Internal exceptions, file paths, and stack traces SHALL NOT be returned to the frontend. Generic safe error messages SHALL be used.

### SR-08: CORS
The backend SHALL accept requests only from the configured FRONTEND_ORIGIN.

### SR-09: Credential Safety
The GEMINI_API_KEY SHALL never appear in logs, API responses, or frontend environment variables.
