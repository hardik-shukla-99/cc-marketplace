import strawberry


@strawberry.type
class AuthPayload:
    access_token: str
    refresh_token: str
    token_type: str


@strawberry.input
class RegisterInput:
    email: str
    password: str


@strawberry.input
class LoginInput:
    email: str
    password: str
