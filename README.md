# cc-marketplace

A marketplace for Claude Code skills, agents, and MCP extensions — built with Django 5 + Strawberry GraphQL.

## Stack

| Layer | Technology |
|-------|-----------|
| Framework | Django 5.x (ASGI) |
| API | Strawberry GraphQL (`/graphql`) |
| Database | PostgreSQL 16 |
| Auth | JWT (email + password) |
| Package manager | uv |
| Deployment | Docker + Docker Compose |

## Quickstart

```bash
# 1. Copy env and set your own SECRET_KEY + POSTGRES_PASSWORD
cp .env.example .env

# 2. Start services (runs migrations automatically)
docker compose up --build

# 3. Open the GraphQL playground
open http://localhost:8000/graphql
```

## API

All operations go through `POST /graphql`. A GraphQL playground is served at `GET /graphql`.

### Auth mutations
```graphql
mutation { register(input: {email: "you@example.com", password: "secure123", username: "yourname"}) { accessToken refreshToken } }
mutation { login(input: {email: "you@example.com", password: "secure123"}) { accessToken refreshToken } }
mutation { refreshToken(refreshToken: "...") { accessToken refreshToken } }
mutation { logout(refreshToken: "...") }
```

### Publisher profile
```graphql
mutation { claimUsername(username: "yourname") { username } }
mutation { updateProfile(input: {displayName: "Your Name", bio: "Hi"}) { username displayName } }
query    { publisher(username: "yourname") { username displayName packages { slug } } }
```

### Packages
```graphql
# Submit a skill
mutation {
  submitPackage(input: {
    name: "my-skill", kind: "skill",
    description: "Does something useful",
    version: "0.1.0",
    manifest: {skill_file: "skill.py", trigger_phrase: "/my-skill"}
    tags: ["utility"]
  }) { slug }
}

# Browse
query { packages(kind: "skill", sort: "newest") { items { slug description } total } }

# Search
query { searchPackages(q: "useful") { items { slug } total } }

# Get one
query { package(slug: "yourname/my-skill") { slug description downloadCount } }
```

### Package kinds and their manifests

| Kind | Required manifest fields |
|------|--------------------------|
| `skill` | `skill_file`, `trigger_phrase` |
| `agent` | `agent_file` |
| `mcp_extension` | `server_command` |

## Development

```bash
# Install dependencies
uv sync

# Run tests
uv run pytest

# Run locally (needs Postgres — see .env.example)
uv run python manage.py migrate
uv run uvicorn config.asgi:application --reload
```

## REST endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Liveness check |
| GET | `/health/db` | DB connectivity check |
| GET | `/admin/` | Django Admin (moderation) |
