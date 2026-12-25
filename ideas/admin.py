"""Admin configuration for Thoughtstellations ideas app.

Registers the core models with the Django admin interface.
"""

from django.contrib import admin
from .models import Idea, Constellation, Reference, Connection

admin.site.register([Idea, Constellation, Reference, Connection])
