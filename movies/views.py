from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import DeleteView
from django.views.decorators.http import require_POST
from .ai import review_mood
from .forms import ReviewForm
from .models import Movie, Review, Watchlist


def rated_movies():
    return Movie.objects.annotate(
        user_rating=Avg("reviews__rating"), review_count=Count("reviews")
    )


def home(request):
    movies = rated_movies()
    return render(
        request,
        "movies/home.html",
        {
            "featured": movies.filter(featured=True).first() or movies.first(),
            "trending": movies.filter(trending=True)[:6],
            "top_rated": movies.order_by("-editorial_rating")[:6],
            "recent_reviews": Review.objects.select_related("movie", "user")[:3],
        },
    )


def browse(request):
    movies = rated_movies()
    query = request.GET.get("q", "").strip()
    genre = request.GET.get("genre", "").strip()
    genres = sorted({g for movie in Movie.objects.all() for g in movie.genre_list})
    if query:
        movies = movies.filter(
            Q(title__icontains=query)
            | Q(director__icontains=query)
            | Q(cast__icontains=query)
        )
    if genre:
        ids = [movie.pk for movie in Movie.objects.all() if genre in movie.genre_list]
        movies = movies.filter(pk__in=ids)
    return render(
        request,
        "movies/browse.html",
        {"movies": movies, "genres": genres, "query": query, "selected_genre": genre},
    )


def movie_detail(request, pk):
    movie = get_object_or_404(rated_movies(), pk=pk)
    reviews = list(movie.reviews.select_related("user"))
    try:
        mood = review_mood(reviews)
    except Exception:
        mood = None  # the page still works if the AI step fails
    counts = {
        row["rating"]: row["total"]
        for row in movie.reviews.values("rating").annotate(total=Count("id")).order_by()
    }
    total = sum(counts.values())
    breakdown = [
        {
            "rating": i,
            "count": counts.get(i, 0),
            "percent": (counts.get(i, 0) / total * 100) if total else 0,
        }
        for i in range(10, 0, -1)
    ]
    saved = (
        request.user.is_authenticated
        and Watchlist.objects.filter(user=request.user, movie=movie).exists()
    )
    return render(
        request,
        "movies/detail.html",
        {
            "movie": movie,
            "reviews": reviews,
            "breakdown": breakdown,
            "saved": saved,
            "mood": mood,
        },
    )


@login_required
def write_review(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    review = Review.objects.filter(user=request.user, movie=movie).first()
    form = ReviewForm(
        request.POST if request.method == "POST" else None, instance=review
    )
    if request.method == "POST" and form.is_valid():
        review = form.save(commit=False)
        review.movie, review.user = movie, request.user
        review.save()
        messages.success(request, "Your review has been saved.")
        return redirect(movie)
    return render(
        request,
        "movies/review_form.html",
        {
            "movie": movie,
            "form": form,
            "editing": review is not None,
            "review": review,
        },
    )


@login_required
@require_POST
def toggle_watchlist(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    entry, created = Watchlist.objects.get_or_create(user=request.user, movie=movie)
    if not created:
        entry.delete()
    messages.success(
        request,
        "Added to your watchlist." if created else "Removed from your watchlist.",
    )
    return redirect(movie)


def profile(request):
    if not request.user.is_authenticated:
        return render(request, "movies/profile.html")
    return render(
        request,
        "movies/profile.html",
        {
            "watchlist": request.user.watchlist.select_related("movie"),
            "reviews": request.user.reviews.select_related("movie"),
        },
    )


def review_picker(request):
    movies = rated_movies()
    query = request.GET.get("q", "").strip()
    if query:
        movies = movies.filter(title__icontains=query)
    return render(
        request, "movies/review_picker.html", {"movies": movies, "query": query}
    )


def page_guide(request):
    return render(request, "movies/pages.html")


def register(request):
    if request.user.is_authenticated:
        return redirect("profile")
    form = UserCreationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Welcome to Frame. Your next great film is waiting.")
        return redirect("profile")
    return render(request, "registration/register.html", {"form": form})


class ReviewDeleteView(LoginRequiredMixin, DeleteView):
    """Class-based view: a user can delete only their own review."""

    model = Review
    template_name = "movies/review_confirm_delete.html"

    def get_queryset(self):
        return Review.objects.filter(user=self.request.user).select_related("movie")

    def get_success_url(self):
        return self.object.movie.get_absolute_url()

    def form_valid(self, form):
        messages.success(self.request, "Your review has been deleted.")
        return super().form_valid(form)
