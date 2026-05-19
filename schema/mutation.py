import strawberry

from apps.downloads.mutations import DownloadMutation
from apps.packages.mutations import PackageMutation
from apps.publishers.mutations import PublisherMutation
from apps.users.mutations import AuthMutation


@strawberry.type
class Mutation(AuthMutation, PublisherMutation, PackageMutation, DownloadMutation):
    pass
