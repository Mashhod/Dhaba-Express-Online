# AGENTS.md — Rules & Guardrails for Dhaba Express Online

## Tech Stack
- FastAPI 0.169.1
- Pydantic 2.14
- SQLModel
- SQLite
- PyJWT + pwdlib (Argon2)
- uv (.venv)
- pytest

## Workflow & Milestones
- Implement this project strictly in **7 sequential milestones** (12 files total):
  1. **Setup & Startup** (`tests/test_1_setup.py`): `.env`, `config.py`, `database.py`, `init_db()`, middleware, error handler, `/health`.
  2. **Pydantic Schemas** (`tests/test_2_schemas.py`): `UserCreate`, `OrderCreate`, `OrderPublic`, `MenuFilter`, validators, `exclude_unset`.
  3. **Menu Endpoints** (`tests/test_3_menu.py`): `GET /menu` (filters, reject extra params), `GET /menu/{dish_id}`.
  4. **Auth & Security** (`tests/test_4_auth.py`): password hashing (`pwdlib`), `DUMMY_HASH`, JWT tokens, `/auth/register`, `/auth/token`, `/auth/me`, `require_staff`.
  5. **Orders & Ownership** (`tests/test_5_orders.py`): DB-sourced prices, 1–10 items, no duplicates, ownership `404` (not `403`), atomic cancel (`placed` only).
  6. **Kitchen, Payment & Weather** (`tests/test_6_kitchen.py`): atomic claim, background task, timeout + retries, stove concurrency, batch weather check.
  7. **Live Updates & Reports** (`uv run pytest`): SSE order event stream until terminal state, staff-only sales report.
- Do not jump ahead to a later milestone until the current milestone's tests pass.
- Draft and align `spec.md`, `plan.md`, and `tasks.md` before modifying implementation files.

## Environment
- Always create and activate the project-local `.venv` managed by `uv` before installing packages or running commands.
- Use `uv sync` to install dependencies.
- Use `uv run` prefix for all Python commands.
- Keep `.env` out of Git; only commit `.env.example` and a `SECRET_KEY` of at least 32 characters in local config.

## Security & Data Guardrails
- Never trust client-supplied prices, totals, or user IDs; derive them from the database and verified JWT token.
- Never return ORM/table models directly; always use public response schemas (no password hashes or `cost_price`).
- Return `404` (not `403`) when a user accesses another user's order or event stream.
- Keep `allow_origins` explicit for CORS (never `["*"]` with credentials).
- Prefer `def` for synchronous DB/crypto calls and `async def` only for non-blocking I/O; never use deprecated `@app.on_event`.

## Testing Discipline
- Do not modify the 67 existing tests.
- Verify every task against the ready tests.
- Run: `uv run pytest` for all tests.
- Run: `uv run pytest tests/test_X_*.py -x` for per-milestone checks.

## Safety Rules
- Never run destructive file deletion commands (such as `rm` or `Remove-Item`).
- Do not delete test files or database files without explicit approval.
- Keep edits scoped to the active milestone; do not refactor unrelated ready modules (`models`, `errors`, `logs`, `retry`, `payment_company`).

## UI/UX Rules
- All web pages in `app/static` must be fully responsive (mobile-first to desktop).
- Modern, clean visual design.
- Smooth, lightweight animations.
- No clutter; clear visual hierarchy.