import uuid

from django.db import models


class PackageKind(models.TextChoices):
    SKILL = "skill", "Skill"
    AGENT = "agent", "Agent"
    MCP_EXTENSION = "mcp_extension", "MCP Extension"


class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)

    class Meta:
        db_table = "tags"

    def __str__(self):
        return self.name


class Package(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    publisher = models.ForeignKey(
        "publishers.Publisher", on_delete=models.CASCADE, related_name="packages"
    )
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=120, unique=True)
    kind = models.CharField(max_length=20, choices=PackageKind.choices)
    description = models.TextField()
    readme = models.TextField(blank=True)
    repository_url = models.URLField(blank=True)
    is_published = models.BooleanField(default=True)
    download_count = models.PositiveIntegerField(default=0)
    tags = models.ManyToManyField(Tag, blank=True, related_name="packages")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "packages"

    def __str__(self):
        return self.slug


class PackageVersion(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    package = models.ForeignKey(Package, on_delete=models.CASCADE, related_name="versions")
    version = models.CharField(max_length=50)
    manifest = models.JSONField()
    claude_min_version = models.CharField(max_length=20, blank=True)
    is_yanked = models.BooleanField(default=False)
    published_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "package_versions"
        unique_together = [("package", "version")]

    def __str__(self):
        return f"{self.package.slug}@{self.version}"
