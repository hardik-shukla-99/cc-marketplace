from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Q

from apps.packages.models import Package, PackageVersion, Tag
from apps.publishers.models import Publisher


class PackageRepository:
    def get_by_slug(self, slug: str) -> Package | None:
        try:
            return Package.objects.select_related("publisher").prefetch_related("tags").get(
                slug=slug, is_published=True
            )
        except ObjectDoesNotExist:
            return None

    def get_by_slug_for_owner(self, slug: str, publisher: Publisher) -> Package | None:
        try:
            return Package.objects.get(slug=slug, publisher=publisher)
        except ObjectDoesNotExist:
            return None

    def slug_exists(self, slug: str) -> bool:
        return Package.objects.filter(slug=slug).exists()

    def create(self, publisher: Publisher, name: str, slug: str, kind: str,
               description: str, readme: str = "", repository_url: str = "") -> Package:
        return Package.objects.create(
            publisher=publisher,
            name=name,
            slug=slug,
            kind=kind,
            description=description,
            readme=readme,
            repository_url=repository_url,
        )

    def update(self, package: Package, **fields) -> Package:
        for key, value in fields.items():
            setattr(package, key, value)
        package.save(update_fields=list(fields.keys()))
        return package

    def set_tags(self, package: Package, tag_names: list[str]) -> None:
        tags = [Tag.objects.get_or_create(name=name)[0] for name in tag_names]
        package.tags.set(tags)

    def increment_download_count(self, package: Package) -> None:
        Package.objects.filter(id=package.id).update(download_count=package.download_count + 1)

    def list_packages(self, kind: str | None = None, tag: str | None = None,
                      publisher_username: str | None = None, sort: str = "newest",
                      page: int = 1, page_size: int = 20) -> tuple[list[Package], int]:
        qs = Package.objects.filter(is_published=True).select_related("publisher").prefetch_related("tags")
        if kind:
            qs = qs.filter(kind=kind)
        if tag:
            qs = qs.filter(tags__name=tag)
        if publisher_username:
            qs = qs.filter(publisher__username=publisher_username)
        order = {
            "newest": "-created_at",
            "downloads": "-download_count",
            "updated": "-updated_at",
        }.get(sort, "-created_at")
        qs = qs.order_by(order)
        total = qs.count()
        offset = (page - 1) * page_size
        return list(qs[offset:offset + page_size]), total

    def search(self, q: str, kind: str | None = None,
               page: int = 1, page_size: int = 20) -> tuple[list[Package], int]:
        qs = Package.objects.filter(is_published=True).select_related("publisher").prefetch_related("tags")
        qs = qs.filter(
            Q(name__icontains=q) |
            Q(description__icontains=q) |
            Q(tags__name__icontains=q) |
            Q(publisher__username__icontains=q)
        ).distinct()
        if kind:
            qs = qs.filter(kind=kind)
        qs = qs.order_by("-download_count")
        total = qs.count()
        offset = (page - 1) * page_size
        return list(qs[offset:offset + page_size]), total


class PackageVersionRepository:
    def create(self, package: Package, version: str, manifest: dict,
               claude_min_version: str = "") -> PackageVersion:
        return PackageVersion.objects.create(
            package=package,
            version=version,
            manifest=manifest,
            claude_min_version=claude_min_version,
        )

    def get(self, package: Package, version: str) -> PackageVersion | None:
        try:
            return PackageVersion.objects.get(package=package, version=version, is_yanked=False)
        except ObjectDoesNotExist:
            return None

    def version_exists(self, package: Package, version: str) -> bool:
        return PackageVersion.objects.filter(package=package, version=version).exists()

    def list_for_package(self, package: Package) -> list[PackageVersion]:
        return list(PackageVersion.objects.filter(package=package, is_yanked=False).order_by("-published_at"))

    def yank(self, version: PackageVersion) -> None:
        version.is_yanked = True
        version.save(update_fields=["is_yanked"])
