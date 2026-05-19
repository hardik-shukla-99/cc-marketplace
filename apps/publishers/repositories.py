from django.core.exceptions import ObjectDoesNotExist

from apps.publishers.models import Publisher
from apps.users.models import User


class PublisherRepository:
    def get_by_username(self, username: str) -> Publisher | None:
        try:
            return Publisher.objects.select_related("user").get(username=username)
        except ObjectDoesNotExist:
            return None

    def get_by_user(self, user: User) -> Publisher | None:
        try:
            return Publisher.objects.get(user=user)
        except ObjectDoesNotExist:
            return None

    def username_exists(self, username: str) -> bool:
        return Publisher.objects.filter(username=username).exists()

    def create(self, user: User, username: str) -> Publisher:
        return Publisher.objects.create(user=user, username=username)

    def update(self, publisher: Publisher, **fields) -> Publisher:
        for key, value in fields.items():
            setattr(publisher, key, value)
        publisher.save(update_fields=list(fields.keys()))
        return publisher
