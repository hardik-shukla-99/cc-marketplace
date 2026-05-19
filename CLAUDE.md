# cc-marketplace

A GraphQL marketplace API for Claude Code skills, agents, and MCP extensions.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Framework | Django 5.x (ASGI via uvicorn) |
| API | Strawberry GraphQL — single endpoint at `POST /graphql` |
| Database | PostgreSQL 16 |
| Auth | JWT (HS256) — access + refresh tokens, refresh stored as SHA-256 hash |
| Package manager | uv |
| Validation | Pydantic v2 (manifest validation only) |

## Running Locally

```bash
# Install deps
uv sync

# Apply migrations (needs Postgres running — see .env)
uv run python manage.py migrate

# Start dev server
uv run uvicorn config.asgi:application --reload

# Run tests
uv run pytest

# Check coverage
uv run pytest --cov=apps --cov=schema
```

## Environment

Copy `.env.example` → `.env`. Required variables:

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Django + JWT signing key (min 50 chars) |
| `POSTGRES_DB/USER/PASSWORD` | Database credentials |
| `DB_HOST` | Postgres host (`localhost` for local, `db` inside Docker) |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | Default: 30 |
| `JWT_REFRESH_TOKEN_EXPIRE_DAYS` | Default: 30 |

Settings module is selected via `DJANGO_SETTINGS_MODULE`:
- `config.settings.development` — local dev, reads from `.env`
- `config.settings.testing` — SQLite in-memory, used by pytest
- `config.settings.production` — strict, all vars required

## Project Layout

```
apps/
  users/       Custom auth: User, UserSession, JWT, rate-limit middleware
  publishers/  Publisher profiles (one per user, unique username)
  packages/    Package + PackageVersion + Tag; search; manifest validation
  downloads/   Immutable download event log; increments package.download_count
config/        Django project settings, ASGI entry, URL routing
schema/        Strawberry root Query + Mutation (aggregates all apps)
tests/         Integration tests using Django test client against SQLite
```

Each app follows the same internal layering:

```
models.py       → Django ORM models (source of truth for DB schema)
repositories.py → All DB access; only layer that touches ORM queries
services.py     → Business logic; calls repositories; raises typed errors
types.py        → Strawberry input/output types
mutations.py    → GraphQL mutations; calls services; translates errors to ValueError
queries.py      → GraphQL queries; calls services
admin.py        → Django Admin registration
```

## GraphQL API

**Playground:** `GET http://localhost:8000/graphql`

### Auth (no token required)
```graphql
mutation { register(input: {email: "x@y.com", password: "pass"}) { accessToken refreshToken } }
mutation { login(input: {email: "x@y.com", password: "pass"}) { accessToken refreshToken } }
mutation { refreshToken(refreshToken: "...") { accessToken refreshToken } }
mutation { logout(refreshToken: "...") }
```

### Protected endpoints
Pass `Authorization: Bearer <accessToken>` header.

```graphql
query  { me { id email } }
mutation { claimUsername(username: "mypub") { username } }
mutation { submitPackage(input: {...}) { slug } }
```

### Package kinds and required manifest fields

| kind | Required fields |
|------|----------------|
| `skill` | `skill_file`, `trigger_phrase` |
| `agent` | `agent_file` |
| `mcp_extension` | `server_command` |

## Key Architectural Decisions

- **Single packages table** with `kind` enum + `JSONField` manifest. Pydantic validates manifest shape before write (`apps/packages/validators.py`).
- **Refresh tokens** are stored as SHA-256 hashes in `user_sessions` — raw token given to client, never stored.
- **Search** uses Django `icontains` in tests/dev. Production upgrade path: add `SearchVectorField` + GIN index via migration and switch `PackageRepository.search` to use `SearchQuery`/`SearchRank`.
- **Download records are immutable** — `Download.save()` raises `RuntimeError` if `_state.adding` is False.
- **Auth rate limiting** via `AuthRateLimitMiddleware` (10 req/min/IP, in-memory, keyed on `register`/`login` operations).
- **CSRF exempt** on `/graphql` — the endpoint uses JWT Bearer tokens, not session cookies.
- **Repository methods must not be named `list`** — it shadows the Python builtin in return-type annotations at class definition time.

## Testing

Tests live in `tests/` and run against SQLite (no Postgres needed):

```bash
uv run pytest                         # all tests + coverage
uv run pytest tests/users/ -v         # single module
uv run pytest -k "test_register" -v   # single test
```

- All test functions use `@pytest.mark.django_db(transaction=True)`
- `tests/factories.py` provides `make_user()`, `make_session()` — use these, not `User.objects.create()`
- `graphql_client` fixture in `conftest.py` wraps Django's test `Client`; pass `token=` for authenticated calls
- Coverage threshold is **80%** (`--cov-fail-under=80` in `pyproject.toml`)

## Migrations

```bash
# After changing a model
uv run python manage.py makemigrations

# Apply (needs Postgres for dev, SQLite auto-applies in tests)
uv run python manage.py migrate
```

Always run `makemigrations` with `DJANGO_SETTINGS_MODULE=config.settings.development` to pick up Postgres-specific field types.

## Adding a New App

1. Create `apps/<name>/` with `models.py`, `repositories.py`, `services.py`, `types.py`, `mutations.py`, `queries.py`, `admin.py`, `apps.py`
2. Add `"apps.<name>"` to `INSTALLED_APPS` in `config/settings/base.py`
3. Mix the new query class into `schema/query.py → Query`
4. Mix the new mutation class into `schema/mutation.py → Mutation`
5. Run `makemigrations`
