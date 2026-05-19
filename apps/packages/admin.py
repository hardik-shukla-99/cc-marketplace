from django.contrib import admin

from apps.packages.models import Package, PackageVersion, Tag


@admin.register(Package)
class PackageAdmin(admin.ModelAdmin):
    list_display = ("slug", "kind", "publisher", "is_published", "download_count", "created_at")
    list_filter = ("kind", "is_published")
    search_fields = ("slug", "name", "description", "publisher__username")
    raw_id_fields = ("publisher",)
    actions = ["unpublish_selected"]

    @admin.action(description="Unpublish selected packages")
    def unpublish_selected(self, request, queryset):
        queryset.update(is_published=False)


@admin.register(PackageVersion)
class PackageVersionAdmin(admin.ModelAdmin):
    list_display = ("package", "version", "is_yanked", "published_at")
    list_filter = ("is_yanked",)
    raw_id_fields = ("package",)


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
