---
inclusion: always
---

# QueryCraft – Security Steering

## Critical Security Rules

These rules are non-negotiable. Never bypass them for convenience or speed.

### 1. SQL Execution Safety

- **Never execute raw AI-generated SQL.** Every SQL string must pass the SQLGlot validation pipeline before execution.
- **Only SELECT queries.** The validator must reject INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, REPLACE, ATTACH, DETACH, PRAGMA, and all other non-SELECT statements.
- **One statement only.** Multi-statement SQL (separated by `;`) must be rejected.
- **CTE safety.** Common Table Expressions are allowed only when the final SELECT statement is read-only.
- **Read-only connection.** Open SQLite with `file:path?mode=ro` URI and set `PRAGMA query_only = 1`.
- **Authorizer.** Register an SQLite authorizer that returns `SQLITE_DENY` for all operations except `SQLITE_SELECT` and `SQLITE_READ`.
- **Timeout.** Use `set_progress_handler` or equivalent to interrupt queries exceeding `QUERY_TIMEOUT_SECONDS`.
- **Row cap.** Always apply `LIMIT MAX_QUERY_ROWS` before execution.

### 2. Database Access Control

- **Fixed database list.** The only valid database IDs are `"university"` and `"company"`. Any other value must return HTTP 400.
- **No path traversal.** Database file paths are determined entirely by the backend configuration. Users never supply file paths.
- **No dynamic database creation.** Users cannot create or attach databases.

### 3. Credentials and Secrets

- **No hardcoded keys.** The `GEMINI_API_KEY` and all credentials must be loaded from environment variables only.
- **Never expose the API key.** The key must never appear in API responses, logs, frontend code, or `.env` files committed to Git.
- **Frontend environment variables.** Only `VITE_API_BASE_URL` is allowed in the frontend `.env`. Never add backend secrets to frontend env.
- **Missing key = fallback.** A missing `GEMINI_API_KEY` activates Demo Mode. It must never crash the application.

### 4. Error Handling and Information Disclosure

- **Sanitize all errors.** Internal exceptions, file paths, stack traces, database internals, and SQLite error codes must never reach the frontend.
- **Generic messages.** Use user-friendly error messages. Log the full details server-side only.
- **No debug mode in production.** Set `DEBUG=false` and `APP_ENV=production` for deployment.

### 5. CORS

- Configure `allow_origins` using the `FRONTEND_ORIGIN` environment variable.
- Never set `allow_origins=["*"]` in production.
- In development, only allow `http://localhost:5173`.

### 6. Input Validation

- Validate all request bodies using Pydantic models before processing.
- The natural-language question field must be a non-empty string under a reasonable length limit (e.g., 1000 characters).
- Treat AI-generated SQL as untrusted input, the same as user-supplied SQL.

### 7. Rate Limiting

- The MVP does not require rate limiting, but do not suppress Gemini rate-limit errors. Return HTTP 429 with a friendly message.

### 8. Dependency Security

- Do not add packages that have known critical CVEs.
- Do not add packages solely for convenience if a standard library solution exists.

## Security Checklist (review before each Phase completion)

- [ ] No `.env` file committed to Git
- [ ] No `GEMINI_API_KEY` in any response body or log line
- [ ] All SQL validated before execution
- [ ] Only read-only SQLite connections used for query execution
- [ ] Database ID allowlist enforced
- [ ] Error messages sanitized
- [ ] CORS configured from environment variable
- [ ] `MAX_QUERY_ROWS` applied to all query results
