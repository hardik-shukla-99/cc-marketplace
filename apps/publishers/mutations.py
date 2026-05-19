import strawberry

from apps.publishers.services import ConflictError, NotFoundError, claim_username, update_profile
from apps.publishers.types import PublisherType, UpdateProfileInput
from apps.users.context import get_current_user


def _to_type(publisher) -> PublisherType:
    return PublisherType(
        id=strawberry.ID(str(publisher.id)),
        username=publisher.username,
        display_name=publisher.display_name,
        bio=publisher.bio,
        website_url=publisher.website_url,
        avatar_url=publisher.avatar_url,
    )


@strawberry.type
class PublisherMutation:
    @strawberry.mutation
    def claim_username(self, info: strawberry.types.Info, username: str) -> PublisherType:
        user = get_current_user(info)
        try:
            publisher = claim_username(user=user, username=username)
        except ConflictError as e:
            raise ValueError(str(e)) from e
        return _to_type(publisher)

    @strawberry.mutation
    def update_profile(self, info: strawberry.types.Info, input: UpdateProfileInput) -> PublisherType:
        user = get_current_user(info)
        updates = {k: v for k, v in vars(input).items() if v is not None}
        try:
            publisher = update_profile(user=user, **updates)
        except NotFoundError as e:
            raise ValueError(str(e)) from e
        return _to_type(publisher)
