# apps/packages

Core domain — packages, versions, tags, and search. The most complex app.

## Models (`models.py`)

| Model | Table | Notes |
|---|---|---|
| `Package` | `packages` | One row per package; `slug = "{publisher_username}/{name}"` (unique) |
| `PackageVersion` | `package_versions` | Multiple versions per package; unique on `(package, version)` |
| `Tag` | `tags` | Shared tag pool; ManyToMany to `Package` |

`Package.kind` is a `TextChoices` enum: `skill | agent | mcp_extension`.

`Package.download_count` is a denormalized counter — updated by `DownloadRepository.record()` via `UPDATE ... SET download_count = download_count + 1`. Do not recount from `downloads` table at query time.

`PackageVersion.manifest` is a `JSONField`. Always write through `validate_manifest()` — never write raw user input directly.

## Manifest Validation (`validators.py`)

Each kind has a Pydantic model:

| Kind | Model | Required fields |
|---|---|---|
| `skill` | `SkillManifest` | `skill_file`, `trigger_phrase` |
| `agent` | `AgentManifest` | `agent_file` |
| `mcp_extension` | `McpExtensionManifest` | `server_command` |

`validate_manifest(kind, manifest_dict)` raises `ValueError` on invalid input. Call this before any `PackageVersion.objects.create()`.

## Key Files

| File | Responsibility |
|---|---|
| `repositories.py` | `PackageRepository` (CRUD, list, search), `PackageVersionRepository` (create, get, yank) |
| `services.py` | `submit_package`, `publish_version`, `update_package`, `unpublish_package`, `yank_version`, `list_packages`, `search_packages`, `get_publisher_or_error` |
| `validators.py` | Pydantic manifest validation by kind |
| `mutations.py` | `PackageMutation` — submit, update, unpublish, publishVersion, yankVersion |
| `queries.py` | `PackageQuery` — packages (list), package (get), searchPackages, packageVersions |
| `types.py` | `PackageType`, `PackageVersionType`, `PackagePage`, `SubmitPackageInput`, `PublishVersionInput`, `UpdatePackageInput` |
| `admin.py` | `PackageAdmin` with `unpublish_selected` bulk action |

## Search

Current: `icontains` across `name`, `description`, `tags__name`, `publisher__username` — works on SQLite (tests) and Postgres.

Production upgrade path:
1. Add `SearchVectorField` to `Package` with a `GinIndex`
2. Add a `post_save` signal to update the vector from `name + description + tags + publisher.username`
3. Switch `PackageRepository.search()` to use `django.contrib.postgres.search.SearchQuery` + `SearchRank`

## Error Types

| Exception | Meaning |
|---|---|
| `ConflictError` | Slug already exists, version already exists |
| `NotFoundError` | Package/version not found, or not owned by this publisher |
| `ForbiddenError` | User has no publisher profile |

## Gotchas

- **Never name a repository method `list`** — it shadows the Python builtin `list` in the return-type annotation `-> tuple[list[Package], int]` at class definition time. Use `list_packages` instead.
- `get_by_slug` filters `is_published=True` — use `get_by_slug_for_owner` (no published filter) for owner mutations
- `submit_package` constructs the slug as `f"{publisher.username}/{name}"` — validate name characters upstream if you add a submission form
- `PackagePage` is the paginated response type; `items` + `total` + `page` + `page_size`
- `unpublish_package` soft-deletes (sets `is_published=False`); there is no hard delete
