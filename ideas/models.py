"""Core domain models for Thoughtstellations.

Inspired by the universe, designed for nonlinear thinking.
"""

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class BaseModel(models.Model):
    """Abstract base model with common lifecycle fields."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        abstract = True


class Constellation(BaseModel):
    """Represent a curated collection of ideas."""

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="constellations",
    )
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Reference(BaseModel):
    """Represent a source of knowledge or inspiration."""

    class ReferenceType(models.TextChoices):
        BOOK = "book", "Book"
        ARTICLE = "article", "Article"
        PODCAST = "podcast", "Podcast"
        VIDEO = "video", "Video"
        PERSON = "person", "Person"
        OTHER = "other", "Other"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="references",
    )
    title = models.CharField(max_length=250)
    reference_type = models.CharField(
        max_length=20,
        choices=ReferenceType.choices,
        default=ReferenceType.OTHER,
    )
    url = models.URLField(blank=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.title


class Idea(BaseModel):
    """Represent a thought as a star in the user's universe."""

    class Status(models.TextChoices):
        NEBULA = "nebula", "Nebula"
        PROTOSTAR = "protostar", "Protostar"
        STAR = "star", "Star"
        RED_GIANT = "red_giant", "Red Giant"
        WHITE_DWARF = "white_dwarf", "White Dwarf"

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEBULA,
    )

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="ideas",
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    constellations = models.ManyToManyField(
        Constellation,
        related_name="ideas",
        blank=True,
    )
    references = models.ManyToManyField(
        Reference,
        related_name="ideas",
        blank=True,
    )

    def __str__(self):
        return self.title


class Connection(BaseModel):
    """Represent a relationship between two ideas."""

    class GravityType(models.TextChoices):
        DRIFTING = "drifting", "Drifting"
        TETHERED = "tethered", "Tethered"
        ORBITING = "orbiting", "Orbiting"
        LOCKED = "locked", "Locked"
        FUSED = "fused", "Fused"

    source = models.ForeignKey(
        Idea,
        on_delete=models.CASCADE,
        related_name="outgoing_connections",
    )
    target = models.ForeignKey(
        Idea,
        on_delete=models.CASCADE,
        related_name="incoming_connections",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="connections",
    )
    gravity = models.CharField(
        max_length=20,
        choices=GravityType.choices,
        default=GravityType.DRIFTING,
    )
    description = models.TextField(blank=True)

    @property
    def is_directed(self):
        return self.gravity == self.GravityType.ORBITING

    def clean(self):
        super().clean()

        if not self.source_id or not self.target_id:
            return
        if self.source_id == self.target_id:
            raise ValidationError(
                {"target": "An idea cannot connect to itself."}
            )
        if self.source.owner_id != self.target.owner_id:
            raise ValidationError(
                {"target": "Both ideas must belong to the same user."}
            )
        if self.created_by_id != self.source.owner_id:
            raise ValidationError(
                {"created_by": "The creator must own the ideas."}
            )

    def __str__(self):
        separator = "→" if self.is_directed else "↔"
        return f"{self.source} {separator} {self.target}"
