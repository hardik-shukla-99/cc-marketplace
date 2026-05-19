import strawberry

from apps.packages.services import (
    ConflictError, ForbiddenError, NotFoundError,
    get_publisher_or_error, publish_version, submit_package,
    unpublish_package, update_package, yank_version,
)
from apps.packages.types import (
    PackageType, PackageVersionType, PublishVersionInput,
    SubmitPackageInput, UpdatePackageInput,
)
from apps.users.context import get_current_user


def _pkg_to_type(package) -> PackageType:
    return PackageType(
        id=strawberry.ID(str(package.id)),
        slug=package.slug,
        name=package.name,
        kind=package.kind,
        description=package.description,
        readme=package.readme,
        repository_url=package.repository_url,
        is_published=package.is_published,
        download_count=package.download_count,
        publisher_username=package.publisher.username,
        tags=[t.name for t in package.tags.all()],
    )


def _ver_to_type(ver) -> PackageVersionType:
    return PackageVersionType(
        id=strawberry.ID(str(ver.id)),
        version=ver.version,
        manifest=ver.manifest,
        claude_min_version=ver.claude_min_version,
        published_at=ver.published_at.isoformat(),
    )


@strawberry.type
class PackageMutation:
    @strawberry.mutation
    def submit_package(self, info: strawberry.types.Info, input: SubmitPackageInput) -> PackageType:
        user = get_current_user(info)
        try:
            publisher = get_publisher_or_error(user)
            package, _ = submit_package(
                publisher=publisher,
                name=input.name,
                kind=input.kind,
                description=input.description,
                version=input.version,
                manifest=input.manifest,
                tags=input.tags,
                readme=input.readme,
                repository_url=input.repository_url,
                claude_min_version=input.claude_min_version,
            )
        except (ConflictError, ForbiddenError, ValueError) as e:
            raise ValueError(str(e)) from e
        return _pkg_to_type(package)

    @strawberry.mutation
    def update_package(self, info: strawberry.types.Info, slug: str,
                       input: UpdatePackageInput) -> PackageType:
        user = get_current_user(info)
        try:
            publisher = get_publisher_or_error(user)
            package = update_package(publisher=publisher, slug=slug, **vars(input))
        except (NotFoundError, ForbiddenError) as e:
            raise ValueError(str(e)) from e
        return _pkg_to_type(package)

    @strawberry.mutation
    def unpublish_package(self, info: strawberry.types.Info, slug: str) -> bool:
        user = get_current_user(info)
        try:
            publisher = get_publisher_or_error(user)
            unpublish_package(publisher=publisher, slug=slug)
        except (NotFoundError, ForbiddenError) as e:
            raise ValueError(str(e)) from e
        return True

    @strawberry.mutation
    def publish_version(self, info: strawberry.types.Info, slug: str,
                        input: PublishVersionInput) -> PackageVersionType:
        user = get_current_user(info)
        try:
            publisher = get_publisher_or_error(user)
            ver = publish_version(
                publisher=publisher, slug=slug,
                version=input.version, manifest=input.manifest,
                claude_min_version=input.claude_min_version,
            )
        except (NotFoundError, ConflictError, ForbiddenError, ValueError) as e:
            raise ValueError(str(e)) from e
        return _ver_to_type(ver)

    @strawberry.mutation
    def yank_version(self, info: strawberry.types.Info, slug: str, version: str) -> bool:
        user = get_current_user(info)
        try:
            publisher = get_publisher_or_error(user)
            yank_version(publisher=publisher, slug=slug, version=version)
        except (NotFoundError, ForbiddenError) as e:
            raise ValueError(str(e)) from e
        return True
