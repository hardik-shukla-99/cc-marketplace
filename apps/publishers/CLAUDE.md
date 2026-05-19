# apps/publishers

Publisher profiles — one per user, with a unique username that forms the namespace for package slugs.

## Model (`models.py`)

| Field | Notes |
|---|---|
| `user` | `OneToOneField(User)` — one publisher per account |
| `username` | Unique, 50 chars; becomes the prefix in `{username}/{package-name}` slugs |
| `display_name`, `bio`, `website_url`, `avatar_url` | Optional profile fields |

A `User` can exist without a `Publisher`. Users must explicitly call `claimUsername` to create one before they can submit packages.

## Key Files

| File | Responsibility |
|---|---|
| `repositories.py` | `PublisherRepository` — `get_by_username`, `get_by_user`, `username_exists`, `create`, `update` |
| `services.py` | `claim_username`, `update_profile`, `get_by_username`; raises `ConflictError` / `NotFoundError` |
| `mutations.py` | `PublisherMutation` — `claimUsername`, `updateProfile` (both auth-required) |
| `queries.py` | `PublisherQuery` — `publisher(username)` (public), `myPublisher` (auth-required) |
| `types.py` | `PublisherType`, `UpdateProfileInput` |

## Error Types

| Exception | Meaning |
|---|---|
| `ConflictError` | Username taken, or user already has a publisher profile |
| `NotFoundError` | No publisher with that username |

## Gotchas

- `update_profile` uses `save(update_fields=[...])` — only pass fields that should change; `None` values in `UpdateProfileInput` are filtered out in the mutation before calling the service
- `_to_type()` helper in `mutations.py` is also imported by `queries.py` — it lives in mutations to avoid a circular import
- The `Publisher` model has no `updated_at` field; add one if profile edit history becomes necessary
