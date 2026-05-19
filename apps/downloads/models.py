import uuid

from django.db import models


class Download(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    package_version = models.ForeignKey(
        "packages.PackageVersion", on_delete=models.CASCADE, related_name="downloads"
    )
    user = models.ForeignKey(
        "users.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="downloads"
    )
    downloaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "downloads"

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise RuntimeError("Download records are immutable")
        super().save(*args, **kwargs)
