from django.contrib import admin
from .models import Movie, Review, Watchlist


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = [
        "title",
        "release_year",
        "director",
        "editorial_rating",
        "trending",
        "featured",
    ]
    list_filter = ["trending", "featured", "release_year"]
    search_fields = ["title", "director", "genres"]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ["movie", "user", "rating", "mood", "created_at"]
    search_fields = ["movie__title", "user__username", "text"]
    list_filter = ["rating", "mood"]


@admin.register(Watchlist)
class WatchlistAdmin(admin.ModelAdmin):
    list_display = ["user", "movie", "added_at"]
    search_fields = ["user__username", "movie__title"]
