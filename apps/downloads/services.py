from apps.downloads.models import Download
from apps.downloads.repositories import DownloadRepository
from apps.packages.repositories import PackageRepository, PackageVersionRepository
from apps.users.models import User

_pkg_repo = PackageRepository()
_ver_repo = PackageVersionRepository()
_dl_repo = DownloadRepository()


class NotFoundError(Exception):
    pass


def record_download(slug: str, version: str, user: User | None) -> Download:
    package = _pkg_repo.get_by_slug(slug)
    if package is None:
        raise NotFoundError(f"Package '{slug}' not found")
    pkg_version = _ver_repo.get(package, version)
    if pkg_version is None:
        raise NotFoundError(f"Version '{version}' not found or yanked")
    return _dl_repo.record(package_version=pkg_version, user=user)
