from django.contrib import admin

from apps.publishers.models import Publisher


@admin.register(Publisher)
class PublisherAdmin(admin.ModelAdmin):
    list_display = ("username", "display_name", "user", "created_at")
    search_fields = ("username", "display_name", "user__email")
    raw_id_fields = ("user",)
