import strawberry

from apps.publishers.mutations import _to_type
from apps.publishers.services import NotFoundError, get_by_username
from apps.publishers.types import PublisherType
from apps.users.context import get_current_user


@strawberry.type
class PublisherQuery:
    @strawberry.field
    def publisher(self, username: str) -> PublisherType | None:
        try:
            return _to_type(get_by_username(username))
        except NotFoundError:
            return None

    @strawberry.field
    def my_publisher(self, info: strawberry.types.Info) -> PublisherType | None:
        user = get_current_user(info)
        from apps.publishers.repositories import PublisherRepository
        publisher = PublisherRepository().get_by_user(user)
        return _to_type(publisher) if publisher else None
