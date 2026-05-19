from typing import Optional

import strawberry

from apps.packages.mutations import _pkg_to_type, _ver_to_type
from apps.packages.services import (
    NotFoundError, get_package, list_packages, search_packages,
)
from apps.packages.repositories import PackageVersionRepository
from apps.packages.types import PackagePage, PackageType, PackageVersionType

_ver_repo = PackageVersionRepository()


@strawberry.type
class PackageQuery:
    @strawberry.field
    def packages(
        self,
        kind: str | None = None,
        tag: str | None = None,
        publisher: str | None = None,
        sort: str = "newest",
        page: int = 1,
        page_size: int = 20,
    ) -> PackagePage:
        items, total = list_packages(
            kind=kind, tag=tag, publisher_username=publisher,
            sort=sort, page=page, page_size=page_size,
        )
        return PackagePage(
            items=[_pkg_to_type(p) for p in items],
            total=total, page=page, page_size=page_size,
        )

    @strawberry.field
    def package(self, slug: str) -> PackageType | None:
        try:
            return _pkg_to_type(get_package(slug))
        except NotFoundError:
            return None

    @strawberry.field
    def search_packages(
        self,
        q: str,
        kind: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> PackagePage:
        items, total = search_packages(q=q, kind=kind, page=page, page_size=page_size)
        return PackagePage(
            items=[_pkg_to_type(p) for p in items],
            total=total, page=page, page_size=page_size,
        )

    @strawberry.field
    def package_versions(self, slug: str) -> list[PackageVersionType]:
        try:
            package = get_package(slug)
        except NotFoundError:
            return []
        return [_ver_to_type(v) for v in _ver_repo.list_for_package(package)]
