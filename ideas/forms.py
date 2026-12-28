from django import forms

from .models import Constellation, Idea, Reference


class IdeaForm(forms.ModelForm):
    class Meta:
        model = Idea
        fields = ["title", "description", "status", "visibility"]


class IdeaSearchForm(forms.Form):
    """Narrow down the idea list; every field is optional."""

    q = forms.CharField(
        max_length=200, required=False, label="Search titles and descriptions"
    )
    status = forms.ChoiceField(
        choices=[("", "All statuses"), *Idea.Status.choices],
        required=False,
    )
    constellation = forms.ModelChoiceField(
        queryset=Constellation.objects.order_by("name"),
        required=False,
        empty_label="All constellations",
    )


class IdeaConstellationForm(forms.Form):
    """Add an idea to an existing constellation or to a new one."""

    prefix = "constellation"

    existing = forms.ModelChoiceField(
        queryset=Constellation.objects.none(),
        required=False,
        label="Existing constellation",
    )
    new_name = forms.CharField(
        max_length=Constellation._meta.get_field("name").max_length,
        required=False,
        label="Or create a new one",
    )

    def __init__(self, *args, idea, **kwargs):
        super().__init__(*args, **kwargs)
        self.idea = idea
        self.fields["existing"].queryset = (
            Constellation.objects.filter(owner=idea.owner)
            .exclude(ideas=idea)
            .order_by("name")
        )

    def clean(self):
        cleaned_data = super().clean()
        if self.errors:
            return cleaned_data

        existing = cleaned_data.get("existing")
        new_name = cleaned_data.get("new_name")
        if bool(existing) == bool(new_name):
            raise forms.ValidationError(
                "Choose an existing constellation or name a new one "
                "(exactly one of the two)."
            )
        # Compared in Python: SQLite ignores letter case only for ASCII.
        if new_name and any(
            constellation.name.casefold() == new_name.casefold()
            for constellation in self.idea.owner.constellations.all()
        ):
            self.add_error(
                "new_name", "You already have a constellation with this name."
            )
        return cleaned_data

    def save(self):
        constellation = self.cleaned_data["existing"]
        if not constellation:
            constellation = Constellation.objects.create(
                owner=self.idea.owner, name=self.cleaned_data["new_name"]
            )
        self.idea.constellations.add(constellation)
        return constellation


class IdeaReferenceForm(forms.Form):
    """Add an existing or a new reference to an idea."""

    prefix = "reference"

    existing = forms.ModelChoiceField(
        queryset=Reference.objects.none(),
        required=False,
        label="Existing reference",
    )
    new_title = forms.CharField(
        max_length=Reference._meta.get_field("title").max_length,
        required=False,
        label="Or add a new one: title",
    )
    new_type = forms.ChoiceField(
        choices=Reference.ReferenceType.choices,
        initial=Reference.ReferenceType.OTHER,
        required=False,
        label="Type of the new reference",
    )
    new_url = forms.URLField(
        max_length=Reference._meta.get_field("url").max_length,
        required=False,
        label="URL of the new reference (optional)",
    )

    def __init__(self, *args, idea, **kwargs):
        super().__init__(*args, **kwargs)
        self.idea = idea
        self.fields["existing"].queryset = (
            Reference.objects.filter(owner=idea.owner)
            .exclude(ideas=idea)
            .order_by("title")
        )

    def clean(self):
        cleaned_data = super().clean()
        if self.errors:
            return cleaned_data

        existing = cleaned_data.get("existing")
        new_title = cleaned_data.get("new_title")
        wants_new = bool(new_title or cleaned_data.get("new_url"))
        if bool(existing) == wants_new:
            raise forms.ValidationError(
                "Choose an existing reference or add a new one "
                "(exactly one of the two)."
            )
        if wants_new and not new_title:
            self.add_error("new_title", "A new reference needs a title.")
        # Compared in Python: SQLite ignores letter case only for ASCII.
        elif new_title and any(
            reference.title.casefold() == new_title.casefold()
            for reference in self.idea.owner.references.all()
        ):
            self.add_error(
                "new_title", "You already have a reference with this title."
            )
        return cleaned_data

    def save(self):
        reference = self.cleaned_data["existing"]
        if not reference:
            reference = Reference.objects.create(
                owner=self.idea.owner,
                title=self.cleaned_data["new_title"],
                reference_type=self.cleaned_data["new_type"]
                or Reference.ReferenceType.OTHER,
                url=self.cleaned_data["new_url"],
            )
        self.idea.references.add(reference)
        return reference
