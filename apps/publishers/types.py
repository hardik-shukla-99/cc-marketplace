import strawberry


@strawberry.type
class PublisherType:
    id: strawberry.ID
    username: str
    display_name: str
    bio: str
    website_url: str
    avatar_url: str


@strawberry.input
class UpdateProfileInput:
    display_name: str | None = None
    bio: str | None = None
    website_url: str | None = None
    avatar_url: str | None = None
