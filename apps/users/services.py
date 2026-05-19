from dataclasses import dataclass

from apps.users.models import User
from apps.users.repositories import SessionRepository, UserRepository
from apps.users.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    hash_refresh_token,
    refresh_token_expiry,
    verify_password,
)


@dataclass
class AuthTokens:
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


_user_repo = UserRepository()
_session_repo = SessionRepository()


class AuthError(Exception):
    pass


class ConflictError(Exception):
    pass


def register_user(email: str, password: str) -> tuple[User, AuthTokens]:
    if _user_repo.email_exists(email):
        raise ConflictError("Email already registered")
    user = _user_repo.create(email=email, password_hash=hash_password(password))
    tokens = _issue_tokens(user)
    return user, tokens


def authenticate_user(email: str, password: str) -> tuple[User, AuthTokens]:
    user = _user_repo.get_by_email(email)
    if user is None or not verify_password(password, user.password):
        raise AuthError("Invalid credentials")
    if not user.is_active:
        raise AuthError("Account is deactivated")
    tokens = _issue_tokens(user)
    return user, tokens


def refresh_tokens(raw_refresh_token: str) -> AuthTokens:
    token_hash = hash_refresh_token(raw_refresh_token)
    session = _session_repo.get_active_by_token_hash(token_hash)
    if session is None:
        raise AuthError("Invalid or expired refresh token")
    _session_repo.revoke(session)
    return _issue_tokens(session.user)


def revoke_session(raw_refresh_token: str) -> None:
    token_hash = hash_refresh_token(raw_refresh_token)
    session = _session_repo.get_active_by_token_hash(token_hash)
    if session:
        _session_repo.revoke(session)


def _issue_tokens(user: User) -> AuthTokens:
    access = create_access_token(str(user.id))
    raw_refresh, hashed_refresh = create_refresh_token()
    _session_repo.create(user=user, token_hash=hashed_refresh, expires_at=refresh_token_expiry())
    return AuthTokens(access_token=access, refresh_token=raw_refresh)
