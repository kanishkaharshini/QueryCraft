---
inclusion: always
---

# QueryCraft – Coding Standards

## Python (Backend)

### Style
- Follow PEP 8. Max line length 100 characters.
- Use type hints on all function signatures.
- Use `async def` for FastAPI route handlers; use `def` for synchronous utilities.
- Prefer dataclasses or Pydantic models over plain dicts for structured data.

### Naming
- Files and modules: `snake_case`
- Classes: `PascalCase`
- Functions and variables: `snake_case`
- Constants: `UPPER_SNAKE_CASE`
- Private helpers: prefix with `_`

### Imports
- Standard library first, then third-party, then local.
- Use absolute imports within the `app/` package.

### Error Handling
- Raise specific custom exceptions from `utils/errors.py`, not generic `Exception`.
- Never catch `Exception` and swallow it silently.
- Always sanitize error messages before returning them in API responses.
- Never include file paths, stack traces, or internal variable values in API error responses.

### Pydantic
- Use Pydantic v2 syntax (`model_validator`, `field_validator`).
- Define all request and response shapes in `schemas/`.
- Use `model_config = ConfigDict(...)` instead of `class Config`.

### SQLAlchemy
- Use declarative base models.
- Keep model definitions in `database/models.py`.
- Do not write raw SQL strings in models; use SQLAlchemy ORM for seeding.
- Use separate engines for each database file.

### Testing
- One test file per module. Place in `backend/tests/`.
- Use `pytest.fixture` for shared setup.
- Mock Gemini API calls; never require a real API key to run tests.
- Assert on HTTP status codes AND response body shape.

## TypeScript (Frontend)

### Style
- Strict TypeScript mode enabled in `tsconfig.json`.
- Prefer `interface` for object shapes, `type` for unions and primitives.
- No `any` types. Use `unknown` and narrow where needed.
- Max line length 100 characters.

### Naming
- Files and components: `PascalCase.tsx`
- Hooks: `camelCase.ts` with `use` prefix
- Utilities and services: `camelCase.ts`
- Types and interfaces: `PascalCase`
- Constants: `UPPER_SNAKE_CASE`
- Variables and functions: `camelCase`

### React
- Use functional components with hooks only. No class components.
- Keep components small and focused. Extract sub-components when a component exceeds ~150 lines.
- Presentation components receive all data via props; they do not call APIs directly.
- Pages and hooks own data fetching and state management.
- Always handle loading, error, and empty states explicitly.

### API Layer
- All fetch calls live in `services/api.ts`.
- All TanStack Query hooks live in `hooks/`.
- Never call `fetch` or `axios` directly inside a component.

### Tailwind
- Use only the design system colors defined in `tailwind.config.ts`.
- Do not use arbitrary color values inline (`text-[#abc]`) except for the defined CSS variables.
- Compose variants with `cn()` (clsx + tailwind-merge).

### Testing
- Use Vitest + React Testing Library.
- Mock `services/api.ts` using `vi.mock`.
- Test user interactions with `userEvent`, not `fireEvent`.
- Do not test implementation details; test behavior visible to the user.

## Git
- Commit messages: `type(scope): short description` (Conventional Commits).
- Never commit `.env` files, `*.db` files, `node_modules/`, or `.venv/`.
- The `.kiro/` directory must always be committed.
