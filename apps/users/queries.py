import strawberry

from apps.users.context import get_current_user


@strawberry.type
class UserType:
    id: strawberry.ID
    email: str


@strawberry.type
class UserQuery:
    @strawberry.field
    def me(self, info: strawberry.types.Info) -> UserType:
        user = get_current_user(info)
        return UserType(id=strawberry.ID(str(user.id)), email=user.email)
