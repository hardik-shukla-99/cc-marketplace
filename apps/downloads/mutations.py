import strawberry

from apps.downloads.services import NotFoundError, record_download
from apps.users.context import get_current_user


@strawberry.type
class DownloadPayload:
    package_slug: str
    version: str
    recorded: bool


@strawberry.type
class DownloadMutation:
    @strawberry.mutation
    def record_download(
        self, info: strawberry.types.Info, slug: str, version: str
    ) -> DownloadPayload:
        user = None
        request = info.context["request"]
        auth_header = request.META.get("HTTP_AUTHORIZATION", "")
        if auth_header.startswith("Bearer "):
            try:
                user = get_current_user(info)
            except PermissionError:
                pass
        try:
            record_download(slug=slug, version=version, user=user)
        except NotFoundError as e:
            raise ValueError(str(e)) from e
        return DownloadPayload(package_slug=slug, version=version, recorded=True)
