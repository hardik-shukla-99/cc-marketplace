from apps.users.models import User, UserSession
from apps.users.security import hash_password, create_refresh_token, refresh_token_expiry


def make_user(email="user@example.com", password="password123", **kwargs) -> User:
    user = User(email=email, **kwargs)
    user.password = hash_password(password)
    user.save()
    return user


def make_session(user: User) -> tuple[User, str]:
    """Return (user, raw_refresh_token)."""
    raw, hashed = create_refresh_token()
    UserSession.objects.create(
        user=user,
        refresh_token_hash=hashed,
        expires_at=refresh_token_expiry(),
    )
    return user, raw
