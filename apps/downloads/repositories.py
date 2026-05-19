from apps.downloads.models import Download
from apps.packages.models import Package, PackageVersion
from apps.users.models import User


class DownloadRepository:
    def record(self, package_version: PackageVersion, user: User | None) -> Download:
        download = Download(package_version=package_version, user=user)
        download.save()
        Package.objects.filter(id=package_version.package_id).update(
            download_count=package_version.package.download_count + 1
        )
        return download
