from apps.publishers.models import Publisher
from apps.publishers.repositories import PublisherRepository
from apps.users.models import User

_repo = PublisherRepository()


class ConflictError(Exception):
    pass


class NotFoundError(Exception):
    pass


def claim_username(user: User, username: str) -> Publisher:
    if _repo.get_by_user(user) is not None:
        raise ConflictError("You already have a publisher profile")
    if _repo.username_exists(username):
        raise ConflictError("Username is already taken")
    return _repo.create(user=user, username=username)


def update_profile(user: User, **fields) -> Publisher:
    publisher = _repo.get_by_user(user)
    if publisher is None:
        raise NotFoundError("Publisher profile not found")
    return _repo.update(publisher, **fields)


def get_by_username(username: str) -> Publisher:
    publisher = _repo.get_by_username(username)
    if publisher is None:
        raise NotFoundError(f"Publisher '{username}' not found")
    return publisher
