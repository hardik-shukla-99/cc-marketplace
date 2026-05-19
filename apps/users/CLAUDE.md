# apps/users

Handles authentication: custom `User` model, refresh-token sessions, JWT issuance, and auth rate limiting.

## Models (`models.py`)

| Model | Table | Notes |
|---|---|---|
| `User` | `users` | `AbstractBaseUser`; `email` is `USERNAME_FIELD`; UUID primary key |
| `UserSession` | `user_sessions` | One row per issued refresh token; `revoked_at` nullable |

`User.password` uses Django's built-in hashers (PBKDF2 in prod, MD5 in tests via `PASSWORD_HASHERS`).

## Token Strategy

- **Access token** — JWT (HS256), signed with `SECRET_KEY`, payload `{sub: user_id, type: "access", exp: ...}`, expiry from `JWT_ACCESS_TOKEN_EXPIRE_MINUTES`
- **Refresh token** — `secrets.token_hex(32)` raw token given to client; SHA-256 hash stored in `user_sessions.refresh_token_hash`; expiry from `JWT_REFRESH_TOKEN_EXPIRE_DAYS`
- Refresh rotation: each `refreshToken` mutation revokes the old session and creates a new one

## Key Files

| File | Responsibility |
|---|---|
| `security.py` | `hash_password`, `verify_password`, `create_access_token`, `create_refresh_token`, `decode_access_token`, `refresh_token_expiry` |
| `repositories.py` | `UserRepository` — DB lookups by email/id; `SessionRepository` — create, get active by hash, revoke |
| `services.py` | `register_user`, `authenticate_user`, `refresh_tokens`, `revoke_session`; raises `AuthError` / `ConflictError` |
| `context.py` | `get_current_user(info)` — extracts Bearer token from request, decodes JWT, returns `User`; raises `PermissionError` on failure |
| `middleware.py` | `AuthRateLimitMiddleware` — 10 `register`/`login` requests per IP per 60 s; in-memory, not distributed |
| `mutations.py` | `AuthMutation` — `register`, `login`, `refreshToken`, `logout` |
| `queries.py` | `UserQuery` — `me` (auth required) |
| `types.py` | `AuthPayload`, `RegisterInput`, `LoginInput` |

## Error Types

| Exception | Meaning |
|---|---|
| `AuthError` | Bad credentials, expired/invalid token, deactivated account |
| `ConflictError` | Email already registered |
| `PermissionError` | No/invalid Bearer token (raised by `context.py`) |

## Gotchas

- `get_current_user` reads `request.META["HTTP_AUTHORIZATION"]` — Django converts the `Authorization` header to this key
- `verify_password` calls Django's `check_password` which respects `PASSWORD_HASHERS` — tests use MD5 for speed
- Never store the raw refresh token; always pass `hash_refresh_token(raw)` to the repository
- `UserSession` rows are never deleted — only `revoked_at` is set; query always filters `revoked_at__isnull=True` and `expires_at__gt=now`
