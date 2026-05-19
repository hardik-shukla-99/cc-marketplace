import jwt
import strawberry

from apps.users.models import User
from apps.users.repositories import UserRepository
from apps.users.security import decode_access_token

_user_repo = UserRepository()


def get_current_user(info: strawberry.types.Info) -> User:
    """Extract and validate Bearer token from request; return authenticated User."""
    request = info.context["request"]
    auth_header = request.META.get("HTTP_AUTHORIZATION", "")
    if not auth_header.startswith("Bearer "):
        raise PermissionError("Authentication required")
    token = auth_header[7:]
    try:
        user_id = decode_access_token(token)
    except jwt.InvalidTokenError as e:
        raise PermissionError("Invalid or expired token") from e
    user = _user_repo.get_by_id(user_id)
    if user is None or not user.is_active:
        raise PermissionError("User not found or inactive")
    return user
