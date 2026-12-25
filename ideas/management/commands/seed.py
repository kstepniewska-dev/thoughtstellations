from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from ideas.models import Connection, Constellation, Idea, Reference


class Command(BaseCommand):
    help = "Create sample Thoughtstellations data."

    def handle(self, *args, **options):
        user_model = get_user_model()
        owner, _ = user_model.objects.get_or_create(username="demo")

        constellation, _ = Constellation.objects.get_or_create(
            owner=owner,
            name="Kosmiczne pomysły",
        )
        references = [
            Reference.objects.get_or_create(
                owner=owner,
                title="Myślenie projektowe",
                defaults={"reference_type": Reference.ReferenceType.BOOK},
            )[0],
            Reference.objects.get_or_create(
                owner=owner,
                title="Notatki z obserwacji",
                defaults={"reference_type": Reference.ReferenceType.OTHER},
            )[0],
        ]

        ideas = [
            Idea.objects.get_or_create(
                owner=owner,
                title="Dziennik pomysłów",
                defaults={
                    "description": "Miejsce na pierwsze, nieoszlifowane myśli.",
                    "status": Idea.Status.NEBULA,
                },
            )[0],
            Idea.objects.get_or_create(
                owner=owner,
                title="Mapa inspiracji",
                defaults={
                    "description": "Łączenie pomysłów z ich źródłami.",
                    "status": Idea.Status.PROTOSTAR,
                },
            )[0],
            Idea.objects.get_or_create(
                owner=owner,
                title="Projekt na zaliczenie",
                defaults={
                    "description": "Pomysł rozwinięty w konkretny plan działania.",
                    "status": Idea.Status.STAR,
                },
            )[0],
        ]

        for idea in ideas:
            idea.constellations.add(constellation)
        ideas[0].references.add(references[0])
        ideas[1].references.add(references[1])

        Connection.objects.get_or_create(
            source=ideas[0],
            target=ideas[1],
            gravity=Connection.GravityType.ORBITING,
            defaults={
                "created_by": owner,
                "description": "Prowadzi do inspiracji.",
            },
        )
        Connection.objects.get_or_create(
            source=ideas[1],
            target=ideas[2],
            gravity=Connection.GravityType.TETHERED,
            defaults={
                "created_by": owner,
                "description": "Pomaga rozwinąć projekt.",
            },
        )

        self.stdout.write(
            self.style.SUCCESS("Sample data created for user 'demo'.")
        )
