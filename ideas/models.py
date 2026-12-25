"""Core domain models for Thoughtstellations.

Inspired by the universe, designed for nonlinear thinking.
"""

from django.conf import settings
from django.db import models


class Constellation(models.Model):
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


class Reference(models.Model):
    """Represent a source of knowledge or inspiration."""

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="references",
    )
    title = models.CharField(max_length=250)
    url = models.URLField(blank=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.title


class Idea(models.Model):
    """Represent a thought as a star in the user's universe."""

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
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class Connection(models.Model):
    """Represent a relationship between two ideas."""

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
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.source} → {self.target}"
