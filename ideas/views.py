from django.contrib import messages
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404, redirect, render

from .forms import IdeaForm
from .models import Idea


def get_demo_owner():
    """Return the temporary owner of new ideas until login exists."""
    owner, created = get_user_model().objects.get_or_create(username="demo")
    if created:
        owner.set_unusable_password()
        owner.save(update_fields=["password"])
    return owner


def home(request):
    return render(
        request, "ideas/home.html", {"has_stars": Idea.objects.exists()}
    )


def idea_create(request):
    form = IdeaForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        idea = form.save(commit=False)
        idea.owner = get_demo_owner()
        idea.save()
        messages.success(request, f"“{idea.title}” is now shining in your sky.")
        return redirect("idea_detail", pk=idea.pk)
    return render(request, "ideas/idea_form.html", {"form": form})


def idea_edit(request, pk):
    idea = get_object_or_404(Idea, pk=pk)
    form = IdeaForm(
        request.POST if request.method == "POST" else None, instance=idea
    )
    if form.is_valid():
        form.save()
        messages.success(request, f"“{idea.title}” has been updated.")
        return redirect("idea_detail", pk=idea.pk)
    return render(
        request, "ideas/idea_form.html", {"form": form, "idea": idea}
    )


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
