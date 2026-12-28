from django.contrib import admin

from .models import Connection, Constellation, Idea, Reference


class ConnectionInline(admin.TabularInline):
    model = Connection
    fk_name = "source"
    extra = 0
    fields = ("target", "gravity", "created_by", "description")


@admin.register(Idea)
class IdeaAdmin(admin.ModelAdmin):
    list_display = (
        "title", "owner", "status", "visibility", "created_at", "deleted_at"
    )
    list_filter = (
        "status",
        "visibility",
        "owner",
        ("deleted_at", admin.EmptyFieldListFilter),
    )
    search_fields = ("title", "description", "owner__username")
    inlines = (ConnectionInline,)


@admin.register(Constellation)
class ConstellationAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "created_at")
    list_filter = ("owner",)
    search_fields = ("name", "description", "owner__username")


@admin.register(Reference)
class ReferenceAdmin(admin.ModelAdmin):
    list_display = ("title", "reference_type", "owner", "created_at")
    list_filter = ("reference_type", "owner")
    search_fields = ("title", "description", "owner__username")


@admin.register(Connection)
class ConnectionAdmin(admin.ModelAdmin):
    list_display = ("source", "target", "gravity", "created_by")
    list_filter = ("gravity", "created_by")
    search_fields = ("source__title", "target__title", "description")
