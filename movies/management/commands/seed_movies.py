from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from movies.models import Movie, Review

User = get_user_model()

# TMDb image URLs are optional remote demo artwork; the UI provides a fallback.
FILMS = [
    (
        "Interstellar",
        2014,
        169,
        "Science Fiction, Adventure, Drama",
        "Christopher Nolan",
        "Matthew McConaughey, Anne Hathaway, Jessica Chastain",
        "A team of explorers travels beyond this galaxy to discover whether mankind has a future among the stars. A father’s promise becomes an extraordinary journey through space, time, and the things that connect us.",
        "gEU2QniE6E77NI6lCU6MxlNBvIx.jpg",
        "rAiYTfKGqDCRIIqo664sY9XZIvQ.jpg",
        8.7,
    ),
    (
        "Dune: Part Two",
        2024,
        166,
        "Science Fiction, Adventure",
        "Denis Villeneuve",
        "Timothée Chalamet, Zendaya, Rebecca Ferguson",
        "Paul Atreides joins the Fremen on the desert planet Arrakis. As love and loyalty pull him in different directions, he faces a choice that could determine the fate of an empire.",
        "1pdfLvkbY9ohJlCjQH2CZjjYVvJ.jpg",
        "xOMo8BRK7PfcJv5yvJvJ5A4f4MT.jpg",
        8.5,
    ),
    (
        "The Batman",
        2022,
        176,
        "Crime, Drama, Thriller",
        "Matt Reeves",
        "Robert Pattinson, Zoë Kravitz, Jeffrey Wright",
        "A masked vigilante follows a trail of cryptic clues through Gotham’s rain-soaked streets, uncovering a web of corruption that challenges everything he believes about his city.",
        "74xTEgt7R36Fpooo50r9T25onhq.jpg",
        "b0PlSFdDwbyK0cf5RxwDpaOJQvQ.jpg",
        7.8,
    ),
    (
        "Everything Everywhere All at Once",
        2022,
        139,
        "Adventure, Comedy, Science Fiction",
        "Daniel Kwan and Daniel Scheinert",
        "Michelle Yeoh, Stephanie Hsu, Ke Huy Quan",
        "An overwhelmed laundromat owner is swept into a multiverse adventure. Between impossible worlds and ordinary family struggles, she discovers the power of choosing kindness.",
        "w3LxiVYdWWRvEVdn5RYq6jIqkb1.jpg",
        "",
        7.8,
    ),
    (
        "Past Lives",
        2023,
        106,
        "Drama, Romance",
        "Celine Song",
        "Greta Lee, Teo Yoo, John Magaro",
        "Two childhood friends reconnect across continents and decades. A quiet reunion in New York opens a conversation about destiny, identity, and the lives we might have lived.",
        "k3waqVXSnvCZWfJYNtdamTgTtTA.jpg",
        "",
        7.9,
    ),
    (
        "Spider-Man: Across the Spider-Verse",
        2023,
        140,
        "Animation, Adventure",
        "Joaquim Dos Santos, Kemp Powers, Justin K. Thompson",
        "Shameik Moore, Hailee Steinfeld, Oscar Isaac",
        "Miles Morales is catapulted across the multiverse, where he meets a team of Spider-People charged with protecting its existence. Saving those he loves means finding his own way.",
        "8Vt6mWEReuy4Of61Lnj5Xj704m8.jpg",
        "",
        8.6,
    ),
    (
        "The Shawshank Redemption",
        1994,
        142,
        "Drama",
        "Frank Darabont",
        "Tim Robbins, Morgan Freeman, Bob Gunton",
        "Inside the walls of Shawshank prison, an unlikely friendship grows over decades. Small acts of resilience reveal the endurance of hope in a place designed to extinguish it.",
        "9cqNxx0GxF0bflZmeSMuL5tnGzr.jpg",
        "",
        9.3,
    ),
    (
        "Inception",
        2010,
        148,
        "Science Fiction, Thriller",
        "Christopher Nolan",
        "Leonardo DiCaprio, Joseph Gordon-Levitt, Elliot Page",
        "A specialist in stealing secrets from dreams is offered a chance to reclaim his life. His final assignment demands planting an idea in the deepest layers of another mind.",
        "oYuLEt3zVCKq57qu2F8dT7NIa6f.jpg",
        "",
        8.8,
    ),
    (
        "Parasite",
        2019,
        132,
        "Thriller, Drama",
        "Bong Joon Ho",
        "Song Kang-ho, Choi Woo-shik, Park So-dam",
        "A struggling family finds an opportunity in the home of a wealthy household. As their lives become entangled, an unexpected discovery threatens their carefully constructed arrangement.",
        "7IiTTgloJzvGI1TAYymCfbfl3vT.jpg",
        "",
        8.5,
    ),
    # Extra demo films without artwork: the site shows a title placeholder.
    ("The Dark Knight", 2008, 152, "Action, Crime, Drama", "Christopher Nolan",
     "Christian Bale, Heath Ledger, Aaron Eckhart",
     "Batman faces the Joker, a criminal mastermind who wants to plunge Gotham into chaos.",
     "", "", 9.0),
    ("Whiplash", 2014, 107, "Drama, Music", "Damien Chazelle",
     "Miles Teller, J.K. Simmons, Melissa Benoist",
     "A young drummer at a top music school is pushed to his limits by a ruthless instructor.",
     "", "", 8.5),
    ("Spirited Away", 2001, 125, "Animation, Family, Fantasy", "Hayao Miyazaki",
     "Rumi Hiiragi, Miyu Irino, Mari Natsuki",
     "A young girl wanders into a world of spirits and must work in a bathhouse to free her parents.",
     "", "", 8.6),
    ("Oppenheimer", 2023, 180, "Drama, History", "Christopher Nolan",
     "Cillian Murphy, Emily Blunt, Robert Downey Jr.",
     "The story of J. Robert Oppenheimer and the creation of the atomic bomb.",
     "", "", 8.3),
    ("La La Land", 2016, 128, "Comedy, Drama, Romance", "Damien Chazelle",
     "Ryan Gosling, Emma Stone, John Legend",
     "A jazz pianist and an aspiring actress fall in love while chasing their dreams in Los Angeles.",
     "", "", 8.0),
    ("Get Out", 2017, 104, "Horror, Mystery, Thriller", "Jordan Peele",
     "Daniel Kaluuya, Allison Williams, Bradley Whitford",
     "A young man visits his girlfriend's family estate and uncovers a disturbing secret.",
     "", "", 7.7),
]

# Demo reviews so the AI review mood can be seen right away.
# Demo users get an unusable password, so nobody can sign in as them.
DEMO_REVIEWS = [
    ("Interstellar", "demo_saraa", 10, "An amazing, beautiful film. I loved the music and the story."),
    ("Interstellar", "demo_bat", 8, "Really powerful and emotional, a masterpiece of science fiction."),
    ("Interstellar", "demo_anu", 5, "Too long and a bit confusing in the middle."),
    ("The Batman", "demo_saraa", 7, "Great atmosphere and strong acting."),
    ("The Batman", "demo_bat", 4, "Boring and way too slow for me."),
    ("Inception", "demo_anu", 9, "Brilliant idea, smart and thrilling from start to end."),
    ("Inception", "demo_saraa", 6, "I watched it twice to understand the plot."),
    ("Past Lives", "demo_bat", 9, "Touching, quiet and unforgettable."),
    ("Dune: Part Two", "demo_anu", 3, "It was not good. Very predictable story."),
    ("The Shawshank Redemption", "demo_bat", 10, "Маш гоё кино, гайхалтай түүхтэй."),
]


class Command(BaseCommand):
    help = (
        "Add or update 15 sample films and demo reviews for the AI mood feature."
    )

    def handle(self, *args, **options):
        for index, row in enumerate(FILMS):
            (
                title,
                year,
                runtime,
                genres,
                director,
                cast,
                synopsis,
                poster,
                backdrop,
                score,
            ) = row
            Movie.objects.update_or_create(
                title=title,
                release_year=year,
                defaults={
                    "runtime": runtime,
                    "genres": genres,
                    "director": director,
                    "cast": cast,
                    "synopsis": synopsis,
                    "poster_url": (
                        f"https://image.tmdb.org/t/p/w500/{poster}" if poster else ""
                    ),
                    "backdrop_url": (
                        f"https://image.tmdb.org/t/p/original/{backdrop}"
                        if backdrop
                        else ""
                    ),
                    "editorial_rating": score,
                    "trending": index < 6,
                    "featured": index == 0,
                },
            )
        for title, username, rating, text in DEMO_REVIEWS:
            user, created = User.objects.get_or_create(username=username)
            if created:
                user.set_unusable_password()
                user.save()
            movie = Movie.objects.get(title=title)
            Review.objects.update_or_create(
                movie=movie, user=user, defaults={"rating": rating, "text": text}
            )
        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {len(FILMS)} films and {len(DEMO_REVIEWS)} demo reviews."
                " Your own reviews and watchlists were preserved."
            )
        )
