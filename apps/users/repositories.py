from datetime import UTC, datetime

from django.core.exceptions import ObjectDoesNotExist

from apps.users.models import User, UserSession


class UserRepository:
    def get_by_email(self, email: str) -> User | None:
        try:
            return User.objects.get(email=email)
        except ObjectDoesNotExist:
            return None

    def get_by_id(self, user_id: str) -> User | None:
        try:
            return User.objects.get(id=user_id)
        except ObjectDoesNotExist:
            return None

    def create(self, email: str, password_hash: str) -> User:
        user = User(email=email)
        user.password = password_hash
        user.save()
        return user

    def email_exists(self, email: str) -> bool:
        return User.objects.filter(email=email).exists()


class SessionRepository:
    def create(self, user: User, token_hash: str, expires_at: datetime) -> UserSession:
        return UserSession.objects.create(
            user=user,
            refresh_token_hash=token_hash,
            expires_at=expires_at,
        )

    def get_active_by_token_hash(self, token_hash: str) -> UserSession | None:
        try:
            return UserSession.objects.select_related("user").get(
                refresh_token_hash=token_hash,
                revoked_at__isnull=True,
                expires_at__gt=datetime.now(UTC),
            )
        except ObjectDoesNotExist:
            return None

    def revoke(self, session: UserSession) -> None:
        session.revoked_at = datetime.now(UTC)
        session.save(update_fields=["revoked_at"])

    def revoke_all_for_user(self, user: User) -> None:
        UserSession.objects.filter(user=user, revoked_at__isnull=True).update(
            revoked_at=datetime.now(UTC)
        )
