# apps/downloads

Insert-only event log for package downloads. Also maintains the denormalized `Package.download_count` counter.

## Model (`models.py`)

| Field | Notes |
|---|---|
| `package_version` | `ForeignKey(PackageVersion)` — which exact version was downloaded |
| `user` | `ForeignKey(User, null=True)` — `SET_NULL`; anonymous downloads are allowed |
| `downloaded_at` | `auto_now_add=True` — set once at insert, never changed |

`Download` records are **immutable**: `save()` raises `RuntimeError` if called on an existing instance. The guard uses `self._state.adding`, not `if self.pk` — UUID fields have a default value set before the first `save()`, so `self.pk` is always truthy even on unsaved instances.

## Key Files

| File | Responsibility |
|---|---|
| `repositories.py` | `DownloadRepository.record()` — inserts the row and increments `Package.download_count` |
| `services.py` | `record_download(slug, version, user)` — resolves slug → package → version, then delegates to repository |
| `mutations.py` | `DownloadMutation.record_download` — anonymous-friendly; attaches user only if a valid Bearer token is present |

## `DownloadRepository.record()`

```python
def record(self, package_version: PackageVersion, user: User | None) -> Download:
    download = Download(package_version=package_version, user=user)
    download.save()
    Package.objects.filter(id=package_version.package_id).update(
        download_count=package_version.package.download_count + 1
    )
    return download
```

The `UPDATE ... SET download_count = download_count + 1` pattern is intentional — `Package.download_count` is a denormalized counter. Do **not** recount from the `downloads` table at query time; that would be an unbounded scan.

## Anonymous vs Authenticated Downloads

`recordDownload` is the only mutation that does not require auth. The resolver attempts to extract the Bearer token and silently ignores `PermissionError` — so authenticated users get their download attributed, while unauthenticated users get `user=None`.

## Error Types

| Exception | Meaning |
|---|---|
| `NotFoundError` | Package slug or version not found / version is yanked |

## Gotchas

- **`_state.adding` vs `self.pk`**: UUID primary keys receive their default before the first `save()`, making `self.pk` always non-null. Use `self._state.adding` to distinguish new vs existing instances.
- **No `delete()` override**: The immutability guard only covers `save()`. Downloads should never be deleted in normal operation; the admin should enforce this through permissions.
- **`download_count` race**: The increment uses a read-modify-write pattern (`download_count + 1` reads from Python). Under high concurrency, use `F("download_count") + 1` to let the DB handle the arithmetic atomically.
