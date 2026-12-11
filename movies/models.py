from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.urls import reverse


class Movie(models.Model):
    title = models.CharField(max_length=200)
    release_year = models.PositiveSmallIntegerField()
    synopsis = models.TextField()
    runtime = models.PositiveSmallIntegerField(help_text="Runtime in minutes")
    genres = models.CharField(max_length=200, help_text="Comma-separated genres")
    director = models.CharField(max_length=200)
    cast = models.TextField(help_text="Comma-separated cast names")
    poster_url = models.URLField(blank=True)
    backdrop_url = models.URLField(blank=True)
    editorial_rating = models.DecimalField(
        max_digits=3,
        decimal_places=1,
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(10)],
    )
    trending = models.BooleanField(default=False)
    featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-release_year", "title"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("movie_detail", args=[self.pk])

    @property
    def genre_list(self):
        return [genre.strip() for genre in self.genres.split(",") if genre.strip()]

    @property
    def cast_list(self):
        return [name.strip() for name in self.cast.split(",") if name.strip()]


class Review(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reviews"
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)]
    )
    text = models.TextField(max_length=5000)
    MOOD_CHOICES = [
        ("positive", "Positive"),
        ("neutral", "Neutral"),
        ("negative", "Negative"),
    ]
    mood = models.CharField(
        max_length=10,
        choices=MOOD_CHOICES,
        default="neutral",
        help_text="Filled automatically by the AI sentiment analysis",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["movie", "user"], name="one_review_per_movie_user"
            ),
            models.CheckConstraint(
                condition=models.Q(rating__gte=1, rating__lte=10),
                name="review_rating_1_to_10",
            ),
        ]

    def save(self, *args, **kwargs):
        # AI module: detect the review's mood every time it is saved.
        from .ai import sentiment

        try:
            self.mood = sentiment(self.text)
        except Exception:
            self.mood = "neutral"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user} · {self.movie} · {self.rating}/10"


class Watchlist(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="watchlist"
    )
    movie = models.ForeignKey(
        Movie, on_delete=models.CASCADE, related_name="watchlisted_by"
    )
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-added_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "movie"], name="unique_watchlist_movie"
            )
        ]

    def __str__(self):
        return f"{self.user} · {self.movie}"
