# Frame — Django movie reviews

A responsive dark movie discovery app built with Django, SQLite, HTML, CSS and vanilla JavaScript. Includes home, browse, movie detail, review editor, profile/watchlist, and separate sign-in/register screens (seven URLs across the six requested page categories).

The navbar now exposes Film spotlight, Write a review, My watchlist and Pages to guests as well. Open `/pages/` for a guide to every screen. `/reviews/write/` lets you select a film before signing in to submit a review. `/profile/` shows a public account entry screen for guests and personal data only after authentication. There are nine screen types including these two supporting pages. See `HANDOFF.md` for assignment deliverables and outstanding Figma/approval evidence.

## Run locally (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
copy .env.example .env   # then set your own DJANGO_SECRET_KEY
python manage.py migrate
python manage.py seed_movies
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/ and manage films, reviews and watchlists at http://127.0.0.1:8000/admin/. Register through the site to use personal watchlists and reviews. `seed_movies` adds 15 films and 10 demo reviews (demo users cannot sign in). Each review is tagged Positive/Neutral/Negative by the AI sentiment module in `movies/ai.py`; the 🌐 button in the navbar switches the interface between English and Mongolian. The seed command can be rerun; it updates demo films while preserving user content. Demo editorial scores are static sample values, not a live IMDb feed.

## Structure

```text
config/                   Settings, root URLs, WSGI/ASGI
movies/
  models.py               Movie, Review, Watchlist; database constraints
  admin.py                Searchable admin registrations
  forms.py                Validated 1–10 review form
  views.py                Search, genres, community scores, auth-protected actions
  urls.py                 Application routes
  migrations/             SQLite schema migrations
  management/commands/seed_movies.py
  tests.py                Public pages, auth, reviews and watchlist isolation
templates/
  base.html               Sticky navigation, theme variables, footer
  movies/                 All movie and profile screens; reusable cards
  registration/           Login and registration
static/css/style.css      Responsive layout and components
static/js/app.js          Mobile menu, rating picker, local title filter
manage.py
requirements.txt
```

## Routes

| URL | Purpose |
| --- | --- |
| `/` | Featured movie, trending, top editorial scores, recent reviews |
| `/movies/?q=&genre=` | Search title/director/cast and exact genre filtering |
| `/movie/<pk>/` | Metadata, community average, distribution and reviews |
| `/movie/<pk>/review/` | Create/update the signed-in user's review |
| `/movie/<pk>/watchlist/` | POST-only watchlist toggle |
| `/profile/` | Current user's saved films and review history |
| `/accounts/login/` | Sign in, with safe next-page handling |
| `/accounts/register/` | Register and sign in |
| `/accounts/logout/` | POST-only sign out |

Forms include CSRF protection. Templates escape user content. One review and one watchlist entry per user/movie are enforced in the database. Community ratings are computed from reviews, independently of editorial scores. Search, genre filtering and rating submission work without JavaScript; JavaScript adds the mobile menu toggle and enhanced rating/filter controls.

Poster/backdrop images use optional external TMDb demo URLs and require internet access. Failed posters fall back to a typographic card; no API key is required. Replace artwork and confirm usage rights before publishing.

## Verify

```powershell
python manage.py check
python manage.py test
```

This is a local development project. For production, configure `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, and `DJANGO_ALLOWED_HOSTS`; use an appropriate production WSGI/ASGI server, static file serving, HTTPS and secure session/CSRF cookie settings. SQLite is suitable for this small starter; plan database and media storage for larger deployments.
