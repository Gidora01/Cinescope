"""Verify the delivered archive can bootstrap independently of the local DB."""

from pathlib import Path
import os
import subprocess
import sys
import uuid
import zipfile

root = Path(__file__).resolve().parent.parent
target = (
    root / "artifacts" / "qa" / ("archive-check-" + uuid.uuid4().hex[:8])
).resolve()
assert target.is_relative_to((root / "artifacts" / "qa").resolve())
target.mkdir(parents=True)
with zipfile.ZipFile(root / "artifacts" / "Frame_Django_Submission.zip") as archive:
    assert archive.testzip() is None
    assert all(
        (target / name).resolve().is_relative_to(target) for name in archive.namelist()
    )
    assert not any(
        name.endswith("db.sqlite3") or "/.build-deps/" in name
        for name in archive.namelist()
    )
    archive.extractall(target)
checkout = target / "Frame"
for args in [["check"], ["migrate", "--noinput"], ["seed_movies"], ["seed_movies"]]:
    result = subprocess.run(
        [sys.executable, "manage.py", *args],
        cwd=checkout,
        capture_output=True,
        text=True,
    )
    if result.returncode:
        raise RuntimeError(result.stdout + result.stderr)
    print("PASS:", " ".join(args))
env = dict(os.environ, DJANGO_SETTINGS_MODULE="config.settings")
smoke = """import django
django.setup()
from django.test import Client, override_settings
from movies.models import Movie
assert Movie.objects.count() == 9
with override_settings(ALLOWED_HOSTS=['testserver']):
    client=Client()
    for route in ['/', '/movies/', '/movie/1/', '/reviews/write/', '/profile/', '/pages/', '/accounts/login/', '/accounts/register/']:
        response=client.get(route)
        assert response.status_code == 200, (route,response.status_code)
    assert client.get('/movie/1/review/').status_code == 302
print('PASS: 8 guest pages render; review form requires sign-in; seed is idempotent')
"""
result = subprocess.run(
    [sys.executable, "-c", smoke], cwd=checkout, env=env, capture_output=True, text=True
)
if result.returncode:
    raise RuntimeError(result.stdout + result.stderr)
print(result.stdout.strip())
print("Clean archive bootstrap verified.")
