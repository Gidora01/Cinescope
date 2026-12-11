from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Movie, Review, Watchlist


class MovieFlowTests(TestCase):
    def setUp(self):
        self.movie = Movie.objects.create(
            title="Test Film",
            release_year=2024,
            synopsis="A story.",
            runtime=100,
            genres="Drama, Adventure",
            director="A Director",
            cast="An Actor",
            featured=True,
            trending=True,
        )
        self.user = get_user_model().objects.create_user(
            "viewer", password="UsefulPassword913!"
        )

    def test_public_pages_and_filters(self):
        for url in [
            "/",
            "/movies/",
            self.movie.get_absolute_url(),
            "/accounts/login/",
            "/accounts/register/",
        ]:
            self.assertEqual(self.client.get(url).status_code, 200)
        self.assertContains(self.client.get("/movies/?genre=Drama&q=Test"), "Test Film")
        self.assertContains(self.client.get("/movies/?q=missing"), "No films match")

    def test_authenticated_review_create_update_and_validation(self):
        url = reverse("write_review", args=[self.movie.pk])
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(url).status_code, 200)
        self.client.post(url, {"rating": 11, "text": "Invalid"})
        self.assertFalse(Review.objects.exists())
        self.client.post(url, {"rating": 9, "text": "A beautiful film."})
        self.client.post(url, {"rating": 8, "text": "Updated thoughts."})
        self.assertEqual(Review.objects.count(), 1)
        self.assertEqual(Review.objects.get().rating, 8)
        self.assertContains(
            self.client.get(self.movie.get_absolute_url()), "Updated thoughts."
        )
        self.assertContains(self.client.get("/profile/"), "Updated thoughts.")

    def test_watchlist_is_post_only_and_private(self):
        self.client.force_login(self.user)
        url = reverse("toggle_watchlist", args=[self.movie.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.client.post(url)
        self.assertEqual(Watchlist.objects.filter(user=self.user).count(), 1)
        other = get_user_model().objects.create_user(
            "other", password="UsefulPassword914!"
        )
        self.client.force_login(other)
        self.assertNotContains(self.client.get("/profile/"), "Test Film")
        self.client.force_login(self.user)
        self.client.post(url)
        self.assertFalse(Watchlist.objects.exists())

    def test_registration_and_logout(self):
        response = self.client.post(
            "/accounts/register/",
            {
                "username": "newviewer",
                "password1": "UsefulPassword915!",
                "password2": "UsefulPassword915!",
            },
        )
        self.assertRedirects(response, "/profile/")
        self.assertEqual(self.client.get("/accounts/logout/").status_code, 405)
        self.assertRedirects(self.client.post("/accounts/logout/"), "/")

    def test_navigation_exposes_all_page_types(self):
        response = self.client.get("/")
        for label in [
            "Film spotlight",
            "Write a review",
            "My watchlist",
            "Pages",
            "Sign in",
            "Join Frame",
        ]:
            self.assertContains(response, label)
        for url in ["/pages/", "/reviews/write/", "/profile/"]:
            self.assertEqual(self.client.get(url).status_code, 200)
        self.assertContains(self.client.get("/profile/"), "Sign in to your watchlist")
        self.assertContains(
            self.client.get("/reviews/write/"),
            reverse("write_review", args=[self.movie.pk]),
        )

    def test_review_text_is_escaped_and_csrf_enforced(self):
        Review.objects.create(
            movie=self.movie,
            user=self.user,
            rating=10,
            text="<script>alert(1)</script>",
        )
        self.assertContains(
            self.client.get(self.movie.get_absolute_url()), "&lt;script&gt;"
        )
        from django.test import Client

        protected = Client(enforce_csrf_checks=True)
        protected.force_login(self.user)
        self.assertEqual(
            protected.post(
                reverse("toggle_watchlist", args=[self.movie.pk])
            ).status_code,
            403,
        )


class ReviewMoodTests(TestCase):
    def test_sentiment_labels(self):
        from .ai import sentiment

        self.assertEqual(sentiment("An amazing, beautiful masterpiece."), "positive")
        self.assertEqual(sentiment("Boring and way too slow."), "negative")
        self.assertEqual(sentiment("It was not good at all."), "negative")
        self.assertEqual(sentiment("I watched it on Sunday."), "neutral")

    def test_mood_is_saved_in_database(self):
        user = get_user_model().objects.create_user("moodtester", password="x-Pass-12345")
        movie = Movie.objects.create(
            title="Test", release_year=2020, synopsis="s", runtime=90,
            genres="Drama", director="d", cast="c",
        )
        review = Review.objects.create(movie=movie, user=user, rating=9, text="Brilliant and moving")
        review.refresh_from_db()
        self.assertEqual(review.mood, "positive")


class DeleteAnd404Tests(TestCase):
    def test_owner_can_delete_review_and_others_cannot(self):
        User = get_user_model()
        owner = User.objects.create_user("owner", password="x-Pass-12345")
        User.objects.create_user("other", password="x-Pass-12345")
        movie = Movie.objects.create(
            title="Test", release_year=2020, synopsis="s", runtime=90,
            genres="Drama", director="d", cast="c",
        )
        review = Review.objects.create(movie=movie, user=owner, rating=5, text="ok")
        url = reverse("delete_review", args=[review.pk])
        self.client.login(username="other", password="x-Pass-12345")
        self.assertEqual(self.client.post(url).status_code, 404)
        self.client.login(username="owner", password="x-Pass-12345")
        self.assertRedirects(self.client.post(url), movie.get_absolute_url())
        self.assertFalse(Review.objects.filter(pk=review.pk).exists())

    def test_custom_404_page(self):
        with self.settings(DEBUG=False):
            response = self.client.get("/movie/99999/")
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "This scene was cut.", status_code=404)
