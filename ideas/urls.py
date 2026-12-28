from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("ideas/", views.idea_list, name="idea_list"),
    path("ideas/new/", views.idea_create, name="idea_create"),
    path("ideas/<int:pk>/", views.idea_detail, name="idea_detail"),
    path("ideas/<int:pk>/edit/", views.idea_edit, name="idea_edit"),
    path("ideas/<int:pk>/delete/", views.idea_delete, name="idea_delete"),
    path(
        "ideas/<int:pk>/constellations/add/",
        views.idea_constellation_add,
        name="idea_constellation_add",
    ),
    path(
        "ideas/<int:pk>/constellations/<int:constellation_pk>/remove/",
        views.idea_constellation_remove,
        name="idea_constellation_remove",
    ),
    path(
        "ideas/<int:pk>/references/add/",
        views.idea_reference_add,
        name="idea_reference_add",
    ),
    path(
        "ideas/<int:pk>/references/<int:reference_pk>/remove/",
        views.idea_reference_remove,
        name="idea_reference_remove",
    ),
]
