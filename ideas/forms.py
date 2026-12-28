from django import forms

from .models import Constellation, Idea


class IdeaForm(forms.ModelForm):
    class Meta:
        model = Idea
        fields = ["title", "description", "status", "visibility"]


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
