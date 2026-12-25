from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .models import Connection, Constellation, Idea, Reference


class ConnectionTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.owner = user_model.objects.create_user(username="owner")
        self.other_user = user_model.objects.create_user(username="other")
        self.first_idea = Idea.objects.create(owner=self.owner, title="First")
        self.second_idea = Idea.objects.create(owner=self.owner, title="Second")

    def test_only_orbiting_connections_are_directed(self):
        orbiting = Connection(gravity=Connection.GravityType.ORBITING)
        tethered = Connection(gravity=Connection.GravityType.TETHERED)

        self.assertTrue(orbiting.is_directed)
        self.assertFalse(tethered.is_directed)

    def test_cannot_connect_an_idea_to_itself(self):
        connection = Connection(
            source=self.first_idea,
            target=self.first_idea,
            created_by=self.owner,
        )

        with self.assertRaises(ValidationError):
            connection.full_clean()

    def test_ideas_in_a_connection_must_have_the_same_owner(self):
        other_idea = Idea.objects.create(owner=self.other_user, title="Other")
        connection = Connection(
            source=self.first_idea,
            target=other_idea,
            created_by=self.owner,
        )

        with self.assertRaises(ValidationError):
            connection.full_clean()

    def test_connection_creator_must_own_the_ideas(self):
        connection = Connection(
            source=self.first_idea,
            target=self.second_idea,
            created_by=self.other_user,
        )

        with self.assertRaises(ValidationError):
            connection.full_clean()


class IdeaViewTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.owner = user_model.objects.create_user(username="viewer")
        self.idea = Idea.objects.create(
            owner=self.owner,
            title="Pomysł",
            description="Opis pomysłu.",
        )

    def test_idea_list_shows_ideas(self):
        response = self.client.get(reverse("idea_list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.idea.title)

    def test_idea_detail_shows_related_objects(self):
        constellation = Constellation.objects.create(
            owner=self.owner,
            name="Moja konstelacja",
        )
        reference = Reference.objects.create(
            owner=self.owner,
            title="Moje źródło",
        )
        related_idea = Idea.objects.create(
            owner=self.owner,
            title="Powiązany pomysł",
        )
        self.idea.constellations.add(constellation)
        self.idea.references.add(reference)
        Connection.objects.create(
            source=self.idea,
            target=related_idea,
            created_by=self.owner,
            gravity=Connection.GravityType.ORBITING,
        )

        response = self.client.get(
            reverse("idea_detail", args=[self.idea.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, constellation.name)
        self.assertContains(response, reference.title)
        self.assertContains(response, related_idea.title)

    def test_idea_detail_returns_404_for_unknown_idea(self):
        response = self.client.get(reverse("idea_detail", args=[0]))

        self.assertEqual(response.status_code, 404)
