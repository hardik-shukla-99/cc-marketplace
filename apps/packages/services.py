from apps.packages.models import Package, PackageVersion
from apps.packages.repositories import PackageRepository, PackageVersionRepository
from apps.packages.validators import validate_manifest
from apps.publishers.models import Publisher
from apps.publishers.repositories import PublisherRepository

_pkg_repo = PackageRepository()
_ver_repo = PackageVersionRepository()
_pub_repo = PublisherRepository()


class NotFoundError(Exception):
    pass


class ConflictError(Exception):
    pass


class ForbiddenError(Exception):
    pass


def submit_package(
    publisher: Publisher,
    name: str,
    kind: str,
    description: str,
    version: str,
    manifest: dict,
    tags: list[str] | None = None,
    readme: str = "",
    repository_url: str = "",
    claude_min_version: str = "",
) -> tuple[Package, PackageVersion]:
    validated_manifest = validate_manifest(kind, manifest)
    slug = f"{publisher.username}/{name}"
    if _pkg_repo.slug_exists(slug):
        raise ConflictError(f"Package '{slug}' already exists")
    package = _pkg_repo.create(
        publisher=publisher, name=name, slug=slug, kind=kind,
        description=description, readme=readme, repository_url=repository_url,
    )
    if tags:
        _pkg_repo.set_tags(package, tags)
    pkg_version = _ver_repo.create(
        package=package, version=version, manifest=validated_manifest,
        claude_min_version=claude_min_version,
    )
    return package, pkg_version


def publish_version(
    publisher: Publisher,
    slug: str,
    version: str,
    manifest: dict,
    claude_min_version: str = "",
) -> PackageVersion:
    package = _pkg_repo.get_by_slug_for_owner(slug, publisher)
    if package is None:
        raise NotFoundError(f"Package '{slug}' not found or you don't own it")
    if _ver_repo.version_exists(package, version):
        raise ConflictError(f"Version '{version}' already exists for '{slug}'")
    validated_manifest = validate_manifest(package.kind, manifest)
    return _ver_repo.create(
        package=package, version=version, manifest=validated_manifest,
        claude_min_version=claude_min_version,
    )


def update_package(publisher: Publisher, slug: str, **fields) -> Package:
    package = _pkg_repo.get_by_slug_for_owner(slug, publisher)
    if package is None:
        raise NotFoundError(f"Package '{slug}' not found or you don't own it")
    updatable = {k: v for k, v in fields.items() if v is not None}
    return _pkg_repo.update(package, **updatable)


def unpublish_package(publisher: Publisher, slug: str) -> None:
    package = _pkg_repo.get_by_slug_for_owner(slug, publisher)
    if package is None:
        raise NotFoundError(f"Package '{slug}' not found or you don't own it")
    _pkg_repo.update(package, is_published=False)


def yank_version(publisher: Publisher, slug: str, version: str) -> None:
    package = _pkg_repo.get_by_slug_for_owner(slug, publisher)
    if package is None:
        raise NotFoundError(f"Package '{slug}' not found or you don't own it")
    ver = _ver_repo.get(package, version)
    if ver is None:
        raise NotFoundError(f"Version '{version}' not found")
    _ver_repo.yank(ver)


def get_package(slug: str) -> Package:
    package = _pkg_repo.get_by_slug(slug)
    if package is None:
        raise NotFoundError(f"Package '{slug}' not found")
    return package


def list_packages(kind=None, tag=None, publisher_username=None,
                  sort="newest", page=1, page_size=20) -> tuple[list[Package], int]:
    return _pkg_repo.list_packages(kind=kind, tag=tag, publisher_username=publisher_username,
                                   sort=sort, page=page, page_size=page_size)


def search_packages(q: str, kind=None, page=1, page_size=20) -> tuple[list[Package], int]:
    return _pkg_repo.search(q=q, kind=kind, page=page, page_size=page_size)


def get_publisher_or_error(user) -> Publisher:
    publisher = _pub_repo.get_by_user(user)
    if publisher is None:
        raise ForbiddenError("You need a publisher profile to perform this action")
    return publisher
