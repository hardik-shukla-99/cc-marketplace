# schema/

Root Strawberry schema — aggregates all app-level `Query` and `Mutation` mixin types into a single schema instance mounted at `/graphql`.

## Files

| File | Responsibility |
|---|---|
| `query.py` | `Query` class — inherits from all app query mixins |
| `mutation.py` | `Mutation` class — inherits from all app mutation mixins |
| `schema.py` | `schema = strawberry.Schema(query=Query, mutation=Mutation)` singleton |

## Composition Pattern

Each app exposes a `@strawberry.type` mixin class (e.g. `UserQuery`, `PackageQuery`). The root classes use multiple inheritance to merge them:

```python
# schema/query.py
@strawberry.type
class Query(UserQuery, PublisherQuery, PackageQuery):
    @strawberry.field
    def health(self) -> str:
        return "ok"

# schema/mutation.py
@strawberry.type
class Mutation(AuthMutation, PublisherMutation, PackageMutation, DownloadMutation):
    pass
```

The `schema.py` module exposes the singleton used by `config/urls.py`:

```python
schema = strawberry.Schema(query=Query, mutation=Mutation)
```

## Adding a New App

1. Create `apps/<new_app>/queries.py` with a `@strawberry.type class <Name>Query`.
2. Create `apps/<new_app>/mutations.py` with a `@strawberry.type class <Name>Mutation`.
3. Import both into `schema/query.py` and `schema/mutation.py` respectively.
4. Add the mixin to the `Query` / `Mutation` inheritance list.

No changes to `schema/schema.py` are needed — the singleton is built from the composed `Query` and `Mutation` classes.

## URL Wiring

`config/urls.py` imports `schema` from this module and mounts it:

```python
from schema.schema import schema
path("graphql", csrf_exempt(AsyncGraphQLView.as_view(schema=schema)))
```

The view is `csrf_exempt` because authentication uses Bearer JWT tokens, not session cookies.

## Gotchas

- **MRO order matters**: Python resolves method conflicts left-to-right. If two mixin classes define a field with the same name, the leftmost one wins. Avoid name collisions across app query/mutation types.
- **`health` field lives in root `Query`**: It's not app-specific, so it's defined directly in `schema/query.py` rather than in any app.
- **Single schema instance**: `schema.py` is imported once at process start. Never re-instantiate or monkey-patch the schema at runtime.
