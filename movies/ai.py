"""Review mood tag: a small, local sentiment analysis (no API, no extra packages).

Each review's words are checked against lists of positive and negative words.
"not"/"never" flip the meaning ("not good" = negative) and "very"/"really"
make a word count more. The total decides the label.
"""

import re
from collections import Counter

POSITIVE = set(
    """amazing awesome beautiful best brilliant captivating charming classic clever
    compelling enjoy enjoyed epic excellent fantastic fun funny gorgeous good great
    gripping impressive incredible love loved lovely masterpiece moving nice perfect
    powerful recommend riveting smart solid strong stunning superb thrilling touching
    unforgettable wonderful
    гоё сайхан гайхалтай мундаг шилдэг дуртай таалагдсан""".split()
)
NEGATIVE = set(
    """annoying awful bad bland boring confusing disappointing dull flat forgettable
    hate hated horrible mediocre mess messy overlong overrated pointless poor
    predictable slow stupid terrible waste weak worst
    муу уйтгартай таалагдаагүй""".split()
)
NEGATIONS = {"not", "no", "never", "isn", "wasn", "didn", "don", "doesn", "hardly", "биш"}
INTENSIFIERS = {"very": 1.5, "really": 1.5, "so": 1.3, "extremely": 2, "маш": 1.5}


def sentiment(text):
    """Return 'positive', 'neutral' or 'negative' for one review text."""
    words = [w.split("'")[0] for w in re.findall(r"[a-zа-яөүё']+", (text or "").lower())]
    total = 0.0
    for i, word in enumerate(words):
        value = 1 if word in POSITIVE else -1 if word in NEGATIVE else 0
        if not value:
            continue
        if any(w in NEGATIONS for w in words[max(0, i - 3) : i]):
            value = -value
        if i and words[i - 1] in INTENSIFIERS:
            value *= INTENSIFIERS[words[i - 1]]
        total += value
    if total > 0:
        return "positive"
    if total < 0:
        return "negative"
    return "neutral"


def review_mood(reviews):
    """Tag every review with .mood and return the audience summary for the page."""
    counts = Counter()
    for review in reviews:
        if not getattr(review, "mood", ""):
            review.mood = sentiment(review.text)
        counts[review.mood] += 1
    total = sum(counts.values())
    if not total:
        return None
    percent = {k: round(counts[k] / total * 100) for k in ("positive", "neutral", "negative")}
    if percent["positive"] >= 60:
        verdict = "Audiences mostly love this film."
    elif percent["negative"] >= 60:
        verdict = "Most viewers were disappointed."
    else:
        verdict = "Opinions are mixed."
    return {"percent": percent, "verdict": verdict}
