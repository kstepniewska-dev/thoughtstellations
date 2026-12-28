from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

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

    def test_ideas_in_a_connection_can_have_different_owners(self):
        other_idea = Idea.objects.create(owner=self.other_user, title="Other")
        connection = Connection(
            source=self.first_idea,
            target=other_idea,
            created_by=self.owner,
        )

        connection.full_clean()

    def test_connection_creator_can_be_different_from_the_idea_owner(self):
        connection = Connection(
            source=self.first_idea,
            target=self.second_idea,
            created_by=self.other_user,
        )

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


class IdeaEditTests(TestCase):
    def setUp(self):
        self.owner = get_user_model().objects.create_user(username="author")
        self.idea = Idea.objects.create(owner=self.owner, title="Old title")
        self.url = reverse("idea_edit", args=[self.idea.pk])

    def test_valid_post_updates_the_idea_and_keeps_its_owner(self):
        response = self.client.post(
            self.url,
            {
                "title": "New title",
                "status": Idea.Status.RED_GIANT,
                "visibility": Idea.Visibility.PRIVATE,
            },
            follow=True,
        )

        self.assertRedirects(
            response, reverse("idea_detail", args=[self.idea.pk])
        )
        self.assertContains(response, "has been updated")
        self.idea.refresh_from_db()
        self.assertEqual(self.idea.title, "New title")
        self.assertEqual(self.idea.status, Idea.Status.RED_GIANT)
        self.assertEqual(self.idea.visibility, Idea.Visibility.PRIVATE)
        self.assertEqual(self.idea.owner, self.owner)

    def test_invalid_post_shows_error_and_changes_nothing(self):
        response = self.client.post(
            self.url,
            {
                "title": "",
                "status": Idea.Status.STAR,
                "visibility": Idea.Visibility.PUBLIC,
            },
        )

        self.assertContains(response, "This field is required.")
        self.idea.refresh_from_db()
        self.assertEqual(self.idea.title, "Old title")
        self.assertEqual(self.idea.status, Idea.Status.NEBULA)

    def test_editing_an_unknown_idea_returns_404(self):
        response = self.client.get(reverse("idea_edit", args=[0]))

        self.assertEqual(response.status_code, 404)


class IdeaConstellationTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.owner = user_model.objects.create_user(username="author")
        self.idea = Idea.objects.create(owner=self.owner, title="Idea")
        self.constellation = Constellation.objects.create(
            owner=self.owner, name="Śnienie"
        )
        self.detail_url = reverse("idea_detail", args=[self.idea.pk])
        self.add_url = reverse("idea_constellation_add", args=[self.idea.pk])

    def add(self, existing="", new_name=""):
        return self.client.post(
            self.add_url,
            {
                "constellation-existing": existing,
                "constellation-new_name": new_name,
            },
        )

    def test_adds_an_existing_constellation(self):
        response = self.add(existing=self.constellation.pk)

        self.assertRedirects(response, self.detail_url)
        self.assertQuerySetEqual(
            self.idea.constellations.all(), [self.constellation]
        )

    def test_creates_a_new_constellation_for_the_idea_owner(self):
        response = self.add(new_name="Fresh")

        self.assertRedirects(response, self.detail_url)
        constellation = self.idea.constellations.get()
        self.assertEqual(constellation.name, "Fresh")
        self.assertEqual(constellation.owner, self.owner)

    def test_rejects_invalid_choices_without_saving(self):
        other = get_user_model().objects.create_user(username="other")
        foreign = Constellation.objects.create(owner=other, name="Foreign")
        cases = {
            "nothing chosen": ({}, "exactly one of the two"),
            "both filled in": (
                {"existing": self.constellation.pk, "new_name": "Fresh"},
                "exactly one of the two",
            ),
            "name already used": (
                {"new_name": "śnienie"},
                "You already have a constellation with this name.",
            ),
            "someone else's": (
                {"existing": foreign.pk},
                "Select a valid choice.",
            ),
        }

        for label, (data, error) in cases.items():
            with self.subTest(label):
                response = self.add(**data)

                self.assertContains(response, error)
                self.assertFalse(self.idea.constellations.exists())
                self.assertEqual(Constellation.objects.count(), 2)

    def test_remove_detaches_only_on_post_and_keeps_the_constellation(self):
        self.idea.constellations.add(self.constellation)
        url = reverse(
            "idea_constellation_remove",
            args=[self.idea.pk, self.constellation.pk],
        )

        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertTrue(self.idea.constellations.exists())

        self.assertRedirects(self.client.post(url), self.detail_url)
        self.assertFalse(self.idea.constellations.exists())
        self.assertTrue(
            Constellation.objects.filter(pk=self.constellation.pk).exists()
        )


class IdeaReferenceTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.owner = user_model.objects.create_user(username="author")
        self.idea = Idea.objects.create(owner=self.owner, title="Idea")
        self.reference = Reference.objects.create(
            owner=self.owner, title="Śnienie"
        )
        self.detail_url = reverse("idea_detail", args=[self.idea.pk])
        self.add_url = reverse("idea_reference_add", args=[self.idea.pk])

    def add(self, existing="", new_title="", new_url=""):
        return self.client.post(
            self.add_url,
            {
                "reference-existing": existing,
                "reference-new_title": new_title,
                "reference-new_type": Reference.ReferenceType.BOOK,
                "reference-new_url": new_url,
            },
        )

    def test_adds_an_existing_reference(self):
        response = self.add(existing=self.reference.pk)

        self.assertRedirects(response, self.detail_url)
        self.assertQuerySetEqual(
            self.idea.references.all(), [self.reference]
        )

    def test_creates_a_new_reference_for_the_idea_owner(self):
        response = self.add(
            new_title="Fresh", new_url="https://example.com/book"
        )

        self.assertRedirects(response, self.detail_url)
        reference = self.idea.references.get()
        self.assertEqual(reference.title, "Fresh")
        self.assertEqual(reference.owner, self.owner)
        self.assertEqual(reference.reference_type, Reference.ReferenceType.BOOK)
        self.assertEqual(reference.url, "https://example.com/book")

    def test_rejects_invalid_input_without_saving(self):
        other = get_user_model().objects.create_user(username="other")
        foreign = Reference.objects.create(owner=other, title="Foreign")
        cases = {
            "nothing chosen": ({}, "exactly one of the two"),
            "both filled in": (
                {"existing": self.reference.pk, "new_title": "Fresh"},
                "exactly one of the two",
            ),
            "URL without title": (
                {"new_url": "https://example.com"},
                "A new reference needs a title.",
            ),
            "broken URL": (
                {"new_title": "Fresh", "new_url": "not a url"},
                "Enter a valid URL.",
            ),
            "title already used": (
                {"new_title": "śnienie"},
                "You already have a reference with this title.",
            ),
            "someone else's": (
                {"existing": foreign.pk},
                "Select a valid choice.",
            ),
        }

        for label, (data, error) in cases.items():
            with self.subTest(label):
                response = self.add(**data)

                self.assertContains(response, error)
                self.assertFalse(self.idea.references.exists())
                self.assertEqual(Reference.objects.count(), 2)

    def test_remove_detaches_only_on_post_and_keeps_the_reference(self):
        self.idea.references.add(self.reference)
        url = reverse(
            "idea_reference_remove",
            args=[self.idea.pk, self.reference.pk],
        )

        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertTrue(self.idea.references.exists())

        self.assertRedirects(self.client.post(url), self.detail_url)
        self.assertFalse(self.idea.references.exists())
        self.assertTrue(
            Reference.objects.filter(pk=self.reference.pk).exists()
        )


class IdeaDeleteTests(TestCase):
    def setUp(self):
        self.owner = get_user_model().objects.create_user(username="author")
        self.idea = Idea.objects.create(owner=self.owner, title="Doomed")
        self.url = reverse("idea_delete", args=[self.idea.pk])

    def test_get_only_asks_for_confirmation(self):
        response = self.client.get(self.url)

        self.assertContains(response, "Delete star?")
        self.idea.refresh_from_db()
        self.assertIsNone(self.idea.deleted_at)

    def test_post_hides_the_idea_but_keeps_it_in_the_database(self):
        response = self.client.post(self.url, follow=True)

        self.assertRedirects(response, reverse("idea_list"))
        self.assertContains(response, "has been removed from your sky")
        self.idea.refresh_from_db()
        self.assertIsNotNone(self.idea.deleted_at)
        self.assertNotContains(self.client.get(reverse("idea_list")), "Doomed")
        self.assertContains(
            self.client.get(reverse("home")), "Create your first star"
        )
        for name in ("idea_detail", "idea_edit", "idea_delete"):
            with self.subTest(name):
                url = reverse(name, args=[self.idea.pk])
                self.assertEqual(self.client.get(url).status_code, 404)

    def test_connections_with_a_deleted_idea_are_hidden(self):
        other = Idea.objects.create(owner=self.owner, title="Survivor")
        for source, target in ((self.idea, other), (other, self.idea)):
            Connection.objects.create(
                source=source, target=target, created_by=self.owner
            )
        self.idea.deleted_at = timezone.now()
        self.idea.save()

        response = self.client.get(reverse("idea_detail", args=[other.pk]))

        self.assertNotContains(response, "Doomed")
        self.assertContains(response, "No connections yet.")


class IdeaSearchTests(TestCase):
    def setUp(self):
        owner = get_user_model().objects.create_user(username="author")
        self.constellation = Constellation.objects.create(
            owner=owner, name="Night"
        )
        self.dream = Idea.objects.create(
            owner=owner, title="Śnienie", status=Idea.Status.STAR
        )
        self.dream.constellations.add(self.constellation)
        self.garden = Idea.objects.create(
            owner=owner, title="Garden", description="A ŻABA lives here"
        )
        Idea.objects.create(
            owner=owner, title="Śnienie (deleted)", deleted_at=timezone.now()
        )

    def test_search_and_filters(self):
        cases = {
            "title, any letter case": ({"q": "śNIEN"}, [self.dream]),
            "description": ({"q": "żaba"}, [self.garden]),
            "status": ({"status": Idea.Status.STAR}, [self.dream]),
            "constellation": (
                {"constellation": self.constellation.pk},
                [self.dream],
            ),
            "combined": ({"q": "garden", "status": Idea.Status.STAR}, []),
        }

        for label, (params, expected) in cases.items():
            with self.subTest(label):
                response = self.client.get(reverse("idea_list"), params)

                self.assertEqual(list(response.context["ideas"]), expected)

    def test_no_matches_message_differs_from_an_empty_sky(self):
        response = self.client.get(reverse("idea_list"), {"q": "nothing"})

        self.assertContains(response, "No stars match your search.")
        self.assertNotContains(response, "Your sky is still empty.")


class IdeaCreateTests(TestCase):
    def test_home_button_changes_after_the_first_star(self):
        response = self.client.get(reverse("home"))
        self.assertContains(response, "Create your first star")

        owner = get_user_model().objects.create_user(username="viewer")
        Idea.objects.create(owner=owner, title="First")

        response = self.client.get(reverse("home"))
        self.assertContains(response, "Create a new star")
        self.assertNotContains(response, "Create your first star")

    def test_valid_post_creates_an_idea_owned_by_demo(self):
        response = self.client.post(
            reverse("idea_create"),
            {
                "title": "New thought",
                "status": Idea.Status.STAR,
                "visibility": Idea.Visibility.PRIVATE,
            },
            follow=True,
        )

        idea = Idea.objects.get()
        self.assertRedirects(response, reverse("idea_detail", args=[idea.pk]))
        self.assertEqual(idea.owner.username, "demo")
        self.assertFalse(idea.owner.has_usable_password())
        self.assertEqual(idea.visibility, Idea.Visibility.PRIVATE)
        self.assertContains(response, "is now shining in your sky")

    def test_post_without_title_shows_error_and_saves_nothing(self):
        response = self.client.post(
            reverse("idea_create"),
            {
                "title": "",
                "status": Idea.Status.NEBULA,
                "visibility": Idea.Visibility.PUBLIC,
            },
        )

        self.assertContains(response, "This field is required.")
        self.assertFalse(Idea.objects.exists())
