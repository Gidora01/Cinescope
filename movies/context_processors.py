from .models import Movie


def navigation(request):
    return {
        "navigation_movie": Movie.objects.filter(featured=True).first()
        or Movie.objects.first()
    }
