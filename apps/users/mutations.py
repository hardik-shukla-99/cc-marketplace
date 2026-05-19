import strawberry

from apps.users.services import AuthError, ConflictError, authenticate_user, refresh_tokens, register_user, revoke_session
from apps.users.types import AuthPayload, LoginInput, RegisterInput


@strawberry.type
class AuthMutation:
    @strawberry.mutation
    def register(self, input: RegisterInput) -> AuthPayload:
        try:
            _, tokens = register_user(email=input.email, password=input.password)
        except ConflictError as e:
            raise ValueError(str(e)) from e
        return AuthPayload(
            access_token=tokens.access_token,
            refresh_token=tokens.refresh_token,
            token_type=tokens.token_type,
        )

    @strawberry.mutation
    def login(self, input: LoginInput) -> AuthPayload:
        try:
            _, tokens = authenticate_user(email=input.email, password=input.password)
        except AuthError as e:
            raise ValueError(str(e)) from e
        return AuthPayload(
            access_token=tokens.access_token,
            refresh_token=tokens.refresh_token,
            token_type=tokens.token_type,
        )

    @strawberry.mutation
    def refresh_token(self, refresh_token: str) -> AuthPayload:
        try:
            tokens = refresh_tokens(raw_refresh_token=refresh_token)
        except AuthError as e:
            raise ValueError(str(e)) from e
        return AuthPayload(
            access_token=tokens.access_token,
            refresh_token=tokens.refresh_token,
            token_type=tokens.token_type,
        )

    @strawberry.mutation
    def logout(self, refresh_token: str) -> bool:
        revoke_session(raw_refresh_token=refresh_token)
        return True
