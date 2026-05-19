import strawberry

from apps.packages.queries import PackageQuery
from apps.publishers.queries import PublisherQuery
from apps.users.queries import UserQuery


@strawberry.type
class Query(UserQuery, PublisherQuery, PackageQuery):
    @strawberry.field
    def health(self) -> str:
        return "ok"
