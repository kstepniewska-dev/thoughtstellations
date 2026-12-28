from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import (
    IdeaConstellationForm,
    IdeaForm,
    IdeaReferenceForm,
    IdeaSearchForm,
)
from .models import Connection, Idea


def visible_ideas():
    """Return ideas that have not been deleted."""
    return Idea.objects.filter(deleted_at__isnull=True)


def get_demo_owner():
    """Return the temporary owner of new ideas until login exists."""
    owner, created = get_user_model().objects.get_or_create(username="demo")
    if created:
        owner.set_unusable_password()
        owner.save(update_fields=["password"])
    return owner


def home(request):
    return render(
        request, "ideas/home.html", {"has_stars": visible_ideas().exists()}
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
    idea = get_object_or_404(visible_ideas(), pk=pk)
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


def idea_delete(request, pk):
    """Ask for confirmation, then hide the idea but keep it in the database."""
    idea = get_object_or_404(visible_ideas(), pk=pk)
    if request.method == "POST":
        idea.deleted_at = timezone.now()
        idea.save(update_fields=["deleted_at", "updated_at"])
        messages.success(
            request, f"“{idea.title}” has been removed from your sky."
        )
        return redirect("idea_list")
    return render(request, "ideas/idea_confirm_delete.html", {"idea": idea})


def idea_list(request):
    ideas = visible_ideas().select_related("owner").order_by("-created_at")
    form = IdeaSearchForm(request.GET)
    if form.is_valid():
        status = form.cleaned_data["status"]
        constellation = form.cleaned_data["constellation"]
        query = form.cleaned_data["q"].casefold()
        if status:
            ideas = ideas.filter(status=status)
        if constellation:
            ideas = ideas.filter(constellations=constellation)
        if query:
            # Compared in Python: SQLite ignores letter case only for ASCII.
            ideas = [
                idea
                for idea in ideas
                if query in idea.title.casefold()
                or query in idea.description.casefold()
            ]
    return render(
        request,
        "ideas/idea_list.html",
        {
            "ideas": ideas,
            "search_form": form,
            "is_filtered": any(request.GET.get(name) for name in form.fields),
        },
    )


def get_idea_with_relations(pk):
    # Connections leading to deleted ideas are hidden too.
    outgoing = Connection.objects.filter(
        target__deleted_at__isnull=True
    ).select_related("target")
    incoming = Connection.objects.filter(
        source__deleted_at__isnull=True
    ).select_related("source")
    return get_object_or_404(
        visible_ideas().select_related("owner").prefetch_related(
            "constellations",
            "references",
            Prefetch("outgoing_connections", queryset=outgoing),
            Prefetch("incoming_connections", queryset=incoming),
        ),
        pk=pk,
    )


def render_idea_detail(
    request, idea, constellation_form=None, reference_form=None
):
    """Show an idea, keeping a submitted form so its errors are visible."""
    return render(
        request,
        "ideas/idea_detail.html",
        {
            "idea": idea,
            "constellation_form": constellation_form
            or IdeaConstellationForm(idea=idea),
            "reference_form": reference_form or IdeaReferenceForm(idea=idea),
        },
    )


def idea_detail(request, pk):
    return render_idea_detail(request, get_idea_with_relations(pk))


@require_POST
def idea_constellation_add(request, pk):
    idea = get_idea_with_relations(pk)
    form = IdeaConstellationForm(request.POST, idea=idea)
    if form.is_valid():
        constellation = form.save()
        messages.success(
            request, f"Added to the “{constellation.name}” constellation."
        )
        return redirect("idea_detail", pk=idea.pk)
    return render_idea_detail(request, idea, constellation_form=form)


@require_POST
def idea_constellation_remove(request, pk, constellation_pk):
    idea = get_object_or_404(visible_ideas(), pk=pk)
    constellation = get_object_or_404(idea.constellations, pk=constellation_pk)
    idea.constellations.remove(constellation)
    messages.success(
        request, f"Removed from the “{constellation.name}” constellation."
    )
    return redirect("idea_detail", pk=idea.pk)


@require_POST
def idea_reference_add(request, pk):
    idea = get_idea_with_relations(pk)
    form = IdeaReferenceForm(request.POST, idea=idea)
    if form.is_valid():
        reference = form.save()
        messages.success(request, f"Added the reference “{reference.title}”.")
        return redirect("idea_detail", pk=idea.pk)
    return render_idea_detail(request, idea, reference_form=form)


@require_POST
def idea_reference_remove(request, pk, reference_pk):
    idea = get_object_or_404(visible_ideas(), pk=pk)
    reference = get_object_or_404(idea.references, pk=reference_pk)
    idea.references.remove(reference)
    messages.success(request, f"Removed the reference “{reference.title}”.")
    return redirect("idea_detail", pk=idea.pk)
