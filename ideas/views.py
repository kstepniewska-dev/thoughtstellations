from django.shortcuts import get_object_or_404, render

from .models import Idea


def idea_list(request):
    ideas = Idea.objects.select_related("owner").order_by("-created_at")
    return render(request, "ideas/idea_list.html", {"ideas": ideas})


def idea_detail(request, pk):
    idea = get_object_or_404(
        Idea.objects.select_related("owner").prefetch_related(
            "constellations",
            "references",
            "outgoing_connections__target",
            "incoming_connections__source",
        ),
        pk=pk,
    )
    return render(request, "ideas/idea_detail.html", {"idea": idea})
