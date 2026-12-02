---
inclusion: always
---

# QueryCraft – Product Steering

## What is QueryCraft?
QueryCraft is a web application that converts natural-language English questions into validated, executable SQLite SELECT queries. It is aimed at users with little or no SQL knowledge. The backend uses Google Gemini AI for query generation, with a rule-based fallback when no API key is configured.

## Core Workflow
1. User selects a sample database (University or Company).
2. User types a natural-language question or clicks an example.
3. Backend generates SQL via Gemini (AI mode) or rule-based templates (Demo mode).
4. SQL is validated by SQLGlot before being returned.
5. User can inspect and edit the SQL in a syntax-highlighted editor.
6. User clicks Run Query; backend executes read-only SQL and returns real rows.
7. Results are shown in a table with row count, execution time, and CSV export.
8. A plain-English explanation of the SQL is displayed.
9. The query is added to session history.

## Two Sample Databases
- **University**: departments, students, professors, courses, enrollments
- **Company**: departments, employees, projects, employee_projects

## AI Mode vs Demo Mode
- **AI Mode**: Active when `GEMINI_API_KEY` is set. Uses Google Gemini API.
- **Demo Mode**: Active when no key is configured. Uses a limited set of rule-based templates. Must be clearly labeled in the UI. Must not pretend to support arbitrary questions.

## Design Theme
Halloween-inspired professional dark UI. Approximately 85–90% developer dashboard, 10–15% Halloween atmosphere. Never horror. Use the defined color palette only. Do not add features or decorations outside the agreed spec.

## Tagline
"Speak to your database. Get the query."
