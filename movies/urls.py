from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("movies/", views.browse, name="browse"),
    path("movie/<int:pk>/", views.movie_detail, name="movie_detail"),
    path("movie/<int:pk>/review/", views.write_review, name="write_review"),
    path("movie/<int:pk>/watchlist/", views.toggle_watchlist, name="toggle_watchlist"),
    path(
        "review/<int:pk>/delete/",
        views.ReviewDeleteView.as_view(),
        name="delete_review",
    ),
    path("profile/", views.profile, name="profile"),
    path("reviews/write/", views.review_picker, name="review_picker"),
    path("pages/", views.page_guide, name="page_guide"),
]
