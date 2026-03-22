from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings


class Publication(models.Model):
    """Publication sur la plateforme"""

    class MediaType(models.TextChoices):
        IMAGE = "image", _("Image")
        VIDEO = "video", _("Video")

    class Status(models.TextChoices):
        ACTIVE = "active", _("Active")
        HIDDEN = "hidden", _("Hidden")
        REMOVED = "removed", _("Removed")

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="publications",
    )
    caption = models.TextField(max_length=2200, blank=True)
    media_type = models.CharField(max_length=10, choices=MediaType.choices)
    tags = models.ManyToManyField("Tag", related_name="publications", blank=True)
    status = models.CharField(
        max_length=15, choices=Status.choices, default=Status.ACTIVE
    )

    # Compteurs
    likes_count = models.PositiveIntegerField(default=0, editable=False)
    comments_count = models.PositiveIntegerField(default=0, editable=False)
    shares_count = models.PositiveIntegerField(default=0, editable=False)
    views_count = models.PositiveIntegerField(default=0, editable=False)
    saves_count = models.PositiveIntegerField(default=0, editable=False)

    is_archived = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "publications"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["-created_at"]),
            models.Index(fields=["user", "-created_at"]),
            models.Index(fields=["status", "-created_at"]),
        ]

    def __str__(self):
        return f"Publication by {self.user.username} at {self.created_at}"


class Tag(models.Model):
    """Tags pour les publications"""

    name = models.CharField(max_length=50, unique=True, db_index=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_tags",
    )
    usage_count = models.PositiveIntegerField(default=0, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "tags"
        ordering = ["-usage_count", "name"]

    def __str__(self):
        return f"#{self.name}"

    def save(self, *args, **kwargs):
        self.name = self.name.lstrip("#").lower()
        super().save(*args, **kwargs)


class PublicationLike(models.Model):
    """Likes sur les publications"""

    publication = models.ForeignKey(
        Publication, on_delete=models.CASCADE, related_name="likes"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="publication_likes",
    )
    liked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "publication_likes"
        unique_together = ["publication", "user"]
        indexes = [
            models.Index(fields=["publication", "-liked_at"]),
            models.Index(fields=["user", "-liked_at"]),
        ]


class PublicationView(models.Model):
    """Vues sur les publications"""

    publication = models.ForeignKey(
        Publication, on_delete=models.CASCADE, related_name="views"
    )
    viewer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="publication_views",
    )
    viewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "publication_views"
        unique_together = ["publication", "viewer"]


class PublicationSave(models.Model):
    """Sauvegardes de publications"""

    publication = models.ForeignKey(
        Publication, on_delete=models.CASCADE, related_name="saves"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="saved_publications",
    )
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "publication_saves"
        unique_together = ["publication", "user"]
