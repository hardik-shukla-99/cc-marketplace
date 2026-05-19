from typing import Optional

import strawberry

from apps.packages.models import PackageKind


@strawberry.type
class TagType:
    name: str


@strawberry.type
class PackageVersionType:
    id: strawberry.ID
    version: str
    manifest: strawberry.scalars.JSON
    claude_min_version: str
    published_at: str


@strawberry.type
class PackageType:
    id: strawberry.ID
    slug: str
    name: str
    kind: str
    description: str
    readme: str
    repository_url: str
    is_published: bool
    download_count: int
    publisher_username: str
    tags: list[str]


@strawberry.type
class PackagePage:
    items: list[PackageType]
    total: int
    page: int
    page_size: int


@strawberry.input
class SubmitPackageInput:
    name: str
    kind: str
    description: str
    version: str
    manifest: strawberry.scalars.JSON
    tags: list[str] | None = None
    readme: str = ""
    repository_url: str = ""
    claude_min_version: str = ""


@strawberry.input
class PublishVersionInput:
    version: str
    manifest: strawberry.scalars.JSON
    claude_min_version: str = ""


@strawberry.input
class UpdatePackageInput:
    description: str | None = None
    readme: str | None = None
    repository_url: str | None = None
