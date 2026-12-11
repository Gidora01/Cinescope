"""Export Frame as offline editable Figma layers, SVG boards and an importer.

Reads the project's seed movie data. Does not modify Django or its database.
Layout is reconstructed from the templates/design system, not a browser DOM capture.
"""

from pathlib import Path
from html import escape
from PIL import Image, ImageFont, ImageDraw
from io import BytesIO
from concurrent.futures import ThreadPoolExecutor
import ast
import base64
import hashlib
import json
import math
import sys
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "artifacts" / "frame-figma" / "figma_export"
CACHE = ROOT / "artifacts" / "qa" / "figma-assets"
OUT.mkdir(parents=True, exist_ok=True)
CACHE.mkdir(parents=True, exist_ok=True)
sys.stdout.reconfigure(encoding="utf-8")
BG = "#121212"
SURFACE = "#1e1e1e"
TEXT = "#f5f5f5"
MUTED = "#a0a0a0"
GOLD = "#f5c518"
SEED = ast.parse(
    (ROOT / "movies/management/commands/seed_movies.py").read_text(encoding="utf-8")
)
ROWS = ast.literal_eval(
    next(
        n.value
        for n in SEED.body
        if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "FILMS" for t in n.targets)
    )
)
MOVIES = [
    dict(
        zip(
            [
                "title",
                "year",
                "runtime",
                "genres",
                "director",
                "cast",
                "synopsis",
                "poster",
                "backdrop",
                "score",
            ],
            r,
        )
    )
    for r in ROWS
]
ASSETS = {}


def download(item):
    key, url, maxw = item
    path = CACHE / (key + ".jpg")
    if not path.exists():
        request = urllib.request.Request(
            url, headers={"User-Agent": "Frame educational design exporter"}
        )
        with urllib.request.urlopen(request, timeout=35) as response:
            image = Image.open(BytesIO(response.read())).convert("RGB")
        image.thumbnail((maxw, maxw * 2))
        image.save(path, "JPEG", quality=87, optimize=True)
    raw = path.read_bytes()
    with Image.open(path) as im:
        width, height = im.size
    return key, {
        "data": "data:image/jpeg;base64," + base64.b64encode(raw).decode(),
        "src": url,
        "width": width,
        "height": height,
    }


def fetch_assets():
    items = [
        ("poster-" + str(i), "https://image.tmdb.org/t/p/w500/" + m["poster"], 380)
        for i, m in enumerate(MOVIES)
    ]
    items.append(
        ("backdrop", "https://image.tmdb.org/t/p/w1280/" + MOVIES[0]["backdrop"], 1440)
    )
    # Fail explicitly on a missing asset instead of silently shipping placeholders.
    with ThreadPoolExecutor(max_workers=4) as pool:
        for key, value in pool.map(download, items):
            ASSETS[key] = value
    print("Embedded artwork:", len(ASSETS))


def rgb(color):
    if not color.startswith("#"):
        return color
    return "rgb(" + ",".join(str(int(color[i : i + 2], 16)) for i in (1, 3, 5)) + ")"


def font(size, weight=400):
    filename = (
        "segoeuib.ttf"
        if weight >= 700
        else "seguisb.ttf" if weight >= 600 else "segoeui.ttf"
    )
    return ImageFont.truetype("C:/Windows/Fonts/" + filename, round(size))


def wrap(text, width, size, weight=400):
    f = font(size, weight)
    lines = []
    for paragraph in str(text).split("\n"):
        line = ""
        for word in paragraph.split():
            trial = (line + " " + word).strip()
            if line and f.getlength(trial) > width:
                lines.append(line)
                line = word
            else:
                line = trial
        lines.append(line)
    return "\n".join(lines)


class Board:
    def __init__(self, slug, name, width, route, auth=False, state="default"):
        self.width = width
        self.mobile = width < 700
        self.slug = slug
        self.name = name
        self.route = route
        self.auth = auth
        self.state = state
        self.margin = width * 0.05 if self.mobile else max(72, (width - 1280) / 2)
        self.content = width - 2 * self.margin
        self.layers = []
        self.groups = []
        self.links = []
        self.group = -1
        self.header = 70 if self.mobile else 84
        self.nav()

    def section(self, name, x=0, y=0, width=None, height=0):
        self.group = len(self.groups)
        self.groups.append(
            dict(
                id=self.group,
                name=name,
                x=x,
                y=y,
                width=width or self.width,
                height=height,
            )
        )
        return self.group

    def rect(
        self,
        x,
        y,
        w,
        h,
        fill=SURFACE,
        radius=0,
        name="Surface",
        stroke=None,
        strokeWidth=1,
    ):
        self.layers.append(
            dict(
                type="rect",
                name=name,
                x=round(x, 2),
                y=round(y, 2),
                width=round(w, 2),
                height=round(h, 2),
                fill=rgb(fill),
                radius=radius,
                stroke=rgb(stroke) if stroke else None,
                strokeWidth=strokeWidth if stroke else 0,
                group=self.group,
            )
        )

    def text(
        self,
        x,
        y,
        text,
        size=16,
        fill=TEXT,
        weight=400,
        width=None,
        lineHeight=None,
        letterSpacing=0,
        name=None,
    ):
        lh = lineHeight or round(size * 1.5, 2)
        text = wrap(text, width, size, weight) if width else str(text)
        measured = max(
            (
                font(size, weight).getlength(line)
                + max(0, len(line) - 1) * letterSpacing
                for line in text.split("\n")
            ),
            default=1,
        )
        h = len(text.split("\n")) * lh
        self.layers.append(
            dict(
                type="text",
                name=name or str(text).replace("\n", " ")[:70],
                text=text,
                x=round(x, 2),
                y=round(y, 2),
                width=round(width or measured + 3, 2),
                height=round(h, 2),
                font="Segoe UI",
                size=size,
                weight=weight,
                italic=False,
                fill=rgb(fill),
                lineHeight=lh,
                letterSpacing=letterSpacing,
                group=self.group,
            )
        )
        return y + h

    def image(self, x, y, w, h, key, radius=0, name="Movie artwork"):
        self.layers.append(
            dict(
                type="image",
                name=name,
                x=round(x, 2),
                y=round(y, 2),
                width=round(w, 2),
                height=round(h, 2),
                asset=key,
                src=ASSETS[key]["src"],
                radius=radius,
                group=self.group,
            )
        )

    def link(self, x, y, w, h, target, label):
        self.links.append(dict(x=x, y=y, width=w, height=h, target=target, label=label))

    def button(self, x, y, label, target=None, primary=True, width=None):
        w = width or font(13, 700).getlength(label) + 44
        self.rect(
            x,
            y,
            w,
            48,
            GOLD if primary else "#202020",
            4,
            label + " / button",
            None if primary else "#505050",
        )
        self.text(
            x + 22, y + 13, label, 13, BG if primary else TEXT, 700, lineHeight=20
        )
        if target:
            self.link(x, y, w, 48, target, label)
        return w

    def eyebrow(self, x, y, text):
        self.text(x, y, text, 10.5, GOLD, 700, letterSpacing=1.7, lineHeight=16)

    def nav(self):
        self.section("Global navigation", 0, 0, self.width, self.header)
        self.rect(0, 0, self.width, self.header, "#151515", name="Sticky navbar")
        self.rect(0, self.header - 1, self.width, 1, "#292929")
        x = self.margin
        # The F mark stays editable, using three rectangular strokes.
        self.rect(x, 25, 28, 7, GOLD)
        self.rect(x, 25, 8, 33, GOLD)
        self.rect(x, 39, 22, 7, GOLD)
        self.text(x + 40, 24, "FRAME", 23, TEXT, 700, letterSpacing=2, lineHeight=35)
        self.text(x + 135, 24, ".", 23, GOLD, 700, lineHeight=35)
        self.link(x, 20, 155, 42, "home", "Frame home")
        if self.mobile:
            self.rect(
                self.width - self.margin - 38,
                19,
                38,
                32,
                "#151515",
                4,
                stroke="#444444",
            )
            for yy in [29, 35, 41]:
                self.rect(self.width - self.margin - 28, yy, 18, 2, TEXT)
            return
        nav = [
            ("Discover", "home"),
            ("Browse films", "browse"),
            ("Film spotlight", "detail"),
            ("Write a review", "review-picker"),
            ("My watchlist", "profile-signed" if self.auth else "profile"),
            ("Pages", "pages"),
        ]
        sizes = [font(12, 400).getlength(label) + 20 for label, _ in nav]
        x = self.width - self.margin - sum(sizes) - (90 if self.auth else 200)
        for label, target in nav:
            ww = font(12).getlength(label)
            self.text(
                x, 33, label, 12, GOLD if self.slug == target else TEXT, lineHeight=18
            )
            self.link(x, 25, ww + 5, 35, target, label)
            x += ww + 20
        if self.auth:
            self.text(x + 12, 33, "Sign out", 12, MUTED)
        else:
            self.text(x + 8, 33, "Sign in", 12, TEXT)
            self.link(x, 25, 65, 35, "login", "Sign in")
            self.button(x + 80, 20, "Join Frame ↗", "register", width=120)

    def footer(self, y):
        self.section("Global footer", 0, y, self.width, 100)
        self.rect(self.margin, y, self.content, 1, "#333333")
        self.text(self.margin, y + 28, "FRAME.", 16, TEXT, 700, letterSpacing=1)
        self.text(
            self.margin + (105 if self.mobile else 140),
            y + 30,
            "For the love of the frame.",
            10 if self.mobile else 12,
            MUTED,
        )
        if not self.mobile:
            self.text(
                self.width - self.margin - 365, y + 30, "Explore all pages ↗", 12, MUTED
            )
            self.link(
                self.width - self.margin - 365,
                y + 22,
                145,
                35,
                "pages",
                "Explore all pages",
            )
            self.text(
                self.width - self.margin - 180,
                y + 30,
                "Discover. Watch. Share.",
                12,
                MUTED,
            )
        self.height = math.ceil(y + 100)

    def field(self, x, y, w, label, value="", height=48):
        self.text(x, y, label, 13, TEXT, 400, lineHeight=20)
        self.rect(
            x, y + 27, w, height, "#161616", 4, label + " / field", stroke="#444444"
        )
        if value:
            self.text(x + 12, y + 40, value, 13, MUTED, width=w - 24, lineHeight=21)
        return y + 27 + height

    def card(self, x, y, w, index):
        movie = MOVIES[index]
        h = w * 1.5
        self.image(x, y, w, h, "poster-" + str(index), 6, movie["title"] + " / Poster")
        self.rect(x + 10, y + 10, 59, 26, "rgba(18,18,18,0.92)", 3, "Editorial badge")
        self.text(
            x + 18, y + 14, "★ " + str(movie["score"]), 12, GOLD, 700, lineHeight=18
        )
        end = self.text(
            x, y + h + 14, movie["title"], 15, TEXT, 700, width=w, lineHeight=19
        )
        self.text(
            x,
            end + 6,
            f"{movie['year']}   ·   {movie['genres'].split(',')[0]}",
            11,
            MUTED,
            width=w,
            lineHeight=17,
        )
        self.link(x, y, w, h + 65, "detail", movie["title"])
        return end + 27

    def grid(self, y, indices):
        cols = 2 if self.mobile else 6
        gap = 16 if self.mobile else 22
        w = (self.content - gap * (cols - 1)) / cols
        yy = y
        for start in range(0, len(indices), cols):
            bottoms = []
            for j, index in enumerate(indices[start : start + cols]):
                bottoms.append(self.card(self.margin + j * (w + gap), yy, w, index))
            yy = max(bottoms) + 28
        return yy

    def heading(self, y, title, kicker=None, action=None):
        if kicker:
            self.eyebrow(self.margin, y, kicker)
            y += 28
        self.text(
            self.margin, y, title, 26 if self.mobile else 32, TEXT, 700, lineHeight=38
        )
        if action and not self.mobile:
            label, target = action
            ww = font(12).getlength(label)
            self.text(self.width - self.margin - ww, y + 16, label, 12, MUTED)
            self.link(self.width - self.margin - ww, y, ww, 40, target, label)
        return y + 66

    def to_dict(self):
        for g in self.groups:
            layers = [l for l in self.layers if l["group"] == g["id"]]
            if layers:
                g["height"] = max(
                    g["height"], max(l["y"] + l["height"] for l in layers) - g["y"]
                )
                g["width"] = max(
                    g["width"], max(l["x"] + l["width"] for l in layers) - g["x"]
                )
        return dict(
            slug=self.slug,
            name=self.name,
            width=self.width,
            height=self.height,
            route=self.route,
            viewport="mobile" if self.mobile else "desktop",
            state=self.state,
            background=BG,
            groups=self.groups,
            layers=self.layers,
            links=self.links,
        )


def empty(b, y, text, width=None, x=None):
    x = b.margin if x is None else x
    w = width or b.content
    h = 85 if not b.mobile else 110
    b.rect(x, y, w, h, SURFACE, 5, "Empty state", stroke="#444444")
    b.text(x + 25, y + 25, text, 13, MUTED, width=w - 50, lineHeight=22)
    return y + h


def home(b):
    y = b.header
    h = 640 if not b.mobile else 690
    b.section("Featured hero", 0, y, b.width, h)
    b.image(0, y, b.width, h, "backdrop", name="Interstellar / Hero backdrop")
    for j in range(32):
        alpha = max(0.15, 0.96 - 0.84 * (j / 31))
        if b.mobile:
            alpha = max(0.42, alpha)
        b.rect(
            j * b.width / 32,
            y,
            b.width / 32 + 0.5,
            h,
            f"rgba(18,18,18,{alpha:.3f})",
            name="Hero shade horizontal",
        )
    for j in range(16):
        b.rect(
            0,
            y + h - 160 + j * 10,
            b.width,
            10.5,
            f"rgba(18,18,18,{j/16:.3f})",
            name="Hero shade vertical",
        )
    x = b.margin
    yy = y + 62
    b.eyebrow(x, yy, "●  IN THE SPOTLIGHT")
    b.text(x, yy + 66, "Great stories stay with you.", 14, "#d0d0d0")
    b.text(
        x,
        yy + 96,
        "Interstellar",
        53 if b.mobile else 94,
        TEXT,
        700,
        lineHeight=112 if not b.mobile else 70,
    )
    metay = yy + 190 if not b.mobile else yy + 183
    b.text(x, metay, "★ 8.7 / 10 editorial", 13, GOLD, 600)
    b.text(
        x + (0 if b.mobile else 170),
        metay + (30 if b.mobile else 0),
        "2014    ·    169 min    ·    Science Fiction",
        12,
        "#cccccc",
    )
    end = b.text(
        x,
        metay + (74 if b.mobile else 52),
        " ".join(MOVIES[0]["synopsis"].split()[:35]) + "…",
        14,
        "#bcbcbc",
        width=min(510, b.content),
        lineHeight=24,
    )
    b.button(x, end + 26, "Explore film ↗", "detail")
    if b.mobile:
        b.button(x, end + 89, "Find your next favorite", "browse", False)
    else:
        b.button(x + 182, end + 26, "Find your next favorite", "browse", False)
    b.text(x, y + h - 42, "THE FRAME SELECTION", 9, MUTED, 600, letterSpacing=1.5)
    if not b.mobile:
        b.text(
            b.width - b.margin - 270,
            y + h - 42,
            "01   ―   A different perspective.",
            9,
            MUTED,
            letterSpacing=1,
        )
    yy = y + h + 35
    b.section("Trending now", 0, yy)
    yy = b.heading(
        yy, "Trending now.", "THE CONVERSATION STARTS HERE", ("All films ↗", "browse")
    )
    yy = b.grid(yy, list(range(6)))
    yy += 34
    b.section("Top rated", 0, yy)
    yy = b.heading(
        yy, "Top rated", "WORTH EVERY MINUTE", ("Explore the collection ↗", "browse")
    )
    yy = b.grid(
        yy, sorted(range(9), key=lambda i: MOVIES[i]["score"], reverse=True)[:6]
    )
    yy = (
        b.text(
            b.margin,
            yy,
            "★ Scores on film cards are editorial scores. Community ratings appear on each film page.",
            11,
            MUTED,
            width=b.content,
        )
        + 45
    )
    b.section("Recent reviews", 0, yy)
    yy = b.heading(yy, "Recent reviews", "AFTER THE CREDITS")
    yy = empty(
        b,
        yy,
        "A great film deserves a conversation. Open a film and be the first to review it.",
    )
    b.footer(yy + 80)


def browse(b):
    y = b.header + 55
    b.section("Directory header and filters", 0, y)
    b.eyebrow(b.margin, y, "YOUR NEXT GREAT WATCH")
    y = (
        b.text(
            b.margin,
            y + 35,
            "The film collection.",
            42 if b.mobile else 72,
            TEXT,
            700,
            width=b.content,
            lineHeight=51 if b.mobile else 86,
        )
        + 15
    )
    y = (
        b.text(
            b.margin,
            y,
            "Different worlds. Unforgettable stories. Find one that speaks to you.",
            16,
            MUTED,
            width=b.content,
            lineHeight=26,
        )
        + 35
    )
    h = 212 if b.mobile else 118
    b.rect(b.margin, y, b.content, h, SURFACE, 6, "Search and genre filters")
    if b.mobile:
        b.field(
            b.margin + 16,
            y + 15,
            b.content - 32,
            "Search films",
            "Title, director, or cast…",
        )
        b.field(b.margin + 16, y + 112, 135, "Genre", "All genres ▾")
        b.button(
            b.margin + 167, y + 139, "Find films ↗", "browse", width=b.content - 183
        )
    else:
        b.field(b.margin + 20, y + 15, 740, "Search films", "Title, director, or cast…")
        b.field(b.margin + 780, y + 15, 235, "Genre", "All genres ▾")
        b.button(b.margin + 1035, y + 42, "Find films ↗", "browse", width=150)
    y += h + 35
    b.text(b.margin, y, "9 films found", 14, MUTED)
    if not b.mobile:
        b.field(
            b.width - b.margin - 220,
            y - 12,
            220,
            "Filter these results",
            "Quick title filter",
        )
    y += 85 if not b.mobile else 55
    b.section("Film directory grid", 0, y)
    y = b.grid(y, list(range(9)))
    b.footer(y + 65)


def detail(b):
    m = MOVIES[0]
    yy = b.header
    b.section("Detail backdrop", 0, yy, b.width, 440)
    b.image(0, yy, b.width, 440, "backdrop", name="Detail backdrop")
    b.rect(0, yy, b.width, 440, "rgba(18,18,18,0.85)")
    b.section("Movie information", 0, yy + 55)
    b.text(b.margin, yy + 55, "← Back to films", 12, MUTED)
    b.link(b.margin, yy + 48, 150, 35, "browse", "Back to films")
    y = yy + 115
    pw = 180 if b.mobile else 280
    b.image(b.margin, y, pw, pw * 1.5, "poster-0", 6, "Interstellar / Poster")
    x = b.margin if b.mobile else b.margin + 332
    y = y + pw * 1.5 + 35 if b.mobile else y
    tw = b.content if b.mobile else b.content - 332
    b.eyebrow(x, y, "THE FRAME COLLECTION")
    y += 34
    y = (
        b.text(
            x,
            y,
            "Interstellar",
            42 if b.mobile else 72,
            TEXT,
            700,
            lineHeight=52 if b.mobile else 86,
        )
        + 8
    )
    b.text(x, y, "2014   ·   169 minutes   ·   ★ 8.7 editorial", 12, GOLD, width=tw)
    y += 45
    tagx = x
    for genre in m["genres"].split(", "):
        ww = font(11).getlength(genre) + 24
        b.rect(
            tagx, y, ww, 28, "rgba(0,0,0,0)", 14, genre + " / genre", stroke="#555555"
        )
        b.text(tagx + 12, y + 5, genre, 11, "#cccccc")
        tagx += ww + 8
    y += 58
    b.text(x, y, "The story", 20, TEXT, 700)
    y += 39
    y = b.text(x, y, m["synopsis"], 15, "#c4c4c4", width=tw, lineHeight=26) + 25
    b.text(x, y, "Directed by", 13, MUTED)
    y = b.text(x + 100, y, m["director"], 13, TEXT, width=tw - 100, lineHeight=22) + 16
    b.text(x, y, "Starring", 13, MUTED)
    y = b.text(x + 100, y, m["cast"], 13, TEXT, width=tw - 100, lineHeight=22) + 28
    b.button(x, y, "Write a review ↗", "review-form" if b.auth else "login")
    b.button(
        x if b.mobile else x + 190,
        y + (62 if b.mobile else 0),
        "+ Add to watchlist",
        "profile-signed" if b.auth else "login",
        False,
    )
    y = max(y + (140 if b.mobile else 85), b.header + 115 + 420 + 65)
    b.section("Community ratings and reviews", 0, y)
    if b.mobile:
        rating_y = y
        rating_x = b.margin
        rw = b.content
        review_y = y + 465
        review_w = b.content
    else:
        rating_y = y
        rating_x = b.width - b.margin - 280
        rw = 280
        review_y = y
        review_w = b.content - 332
    b.rect(rating_x, rating_y, rw, 405, SURFACE, 6, "Community rating panel")
    b.eyebrow(rating_x + 25, rating_y + 25, "COMMUNITY SCORE")
    b.text(rating_x + 25, rating_y + 60, "★ — /10", 38, GOLD, 700)
    b.text(rating_x + 25, rating_y + 120, "0 reviews", 14, MUTED)
    for j, r in enumerate(range(10, 0, -1)):
        ry = rating_y + 165 + j * 21
        b.text(rating_x + 25, ry, str(r), 11, MUTED)
        b.rect(rating_x + 58, ry + 6, rw - 115, 7, "#333333", 4)
        b.text(rating_x + rw - 35, ry, "0", 10, MUTED)
    b.eyebrow(b.margin, review_y, "AFTER THE CREDITS")
    b.text(b.margin, review_y + 28, "Community reviews", 26, TEXT, 700)
    bottom = empty(
        b,
        review_y + 90,
        "No reviews yet. Share the first perspective on this film.",
        width=review_w,
    )
    b.footer(max(bottom, rating_y + 405) + 80)


def picker(b):
    y = b.header + 55
    b.section("Review picker introduction", 0, y)
    b.eyebrow(b.margin, y, "AFTER THE CREDITS")
    y = (
        b.text(
            b.margin,
            y + 35,
            "Every film starts a conversation.",
            42 if b.mobile else 72,
            TEXT,
            700,
            width=b.content,
            lineHeight=51 if b.mobile else 86,
        )
        + 15
    )
    y = (
        b.text(
            b.margin,
            y,
            "Choose a film, give it a score from 1 to 10, and share your perspective. You can update your review any time.",
            16,
            MUTED,
            width=min(b.content, 720),
            lineHeight=26,
        )
        + 30
    )
    nh = 145 if b.mobile else 75
    b.rect(b.margin, y, b.content, nh, "#282416", 6, "Sign-in notice", stroke="#61531d")
    b.text(
        b.margin + 22,
        y + 20,
        "A perspective worth sharing. Browse the films below. Sign in when you're ready to publish your review.",
        13,
        "#d8d3be",
        width=b.content - 44,
        lineHeight=23,
    )
    y += nh + 30
    b.rect(b.margin, y, b.content, 115, SURFACE, 6, "Film search")
    b.field(
        b.margin + 20,
        y + 15,
        b.content - (40 if b.mobile else 230),
        "Find the film you watched",
        "Search by title…",
    )
    if not b.mobile:
        b.button(
            b.width - b.margin - 185,
            y + 42,
            "Search films ↗",
            "review-picker",
            width=165,
        )
    y += 155
    b.section("Review film choices", 0, y)
    cols = 1 if b.mobile else 2
    gap = 22
    w = (b.content - gap * (cols - 1)) / cols
    for start in range(0, len(MOVIES), cols):
        maxh = 0
        for j, index in enumerate(range(start, min(start + cols, len(MOVIES)))):
            x = b.margin + j * (w + gap)
            pw = 80 if b.mobile else 100
            tw = w - pw - 54
            title_h = (
                len(
                    wrap(MOVIES[index]["title"], tw, 18 if b.mobile else 21, 700).split(
                        "\n"
                    )
                )
                * 24
            )
            director_h = len(wrap(MOVIES[index]["director"], tw, 11).split("\n")) * 17
            h = max(
                215 if b.mobile else 225, 52 + title_h + 10 + director_h + 15 + 48 + 22
            )
            maxh = max(maxh, h)
            b.rect(
                x,
                y,
                w,
                h,
                SURFACE,
                6,
                "Review choice / " + MOVIES[index]["title"],
                stroke="#333333",
            )
            b.image(x + 18, y + 22, pw, pw * 1.5, "poster-" + str(index), 4)
            tx = x + pw + 36
            tw = w - pw - 54
            b.eyebrow(
                tx,
                y + 22,
                str(MOVIES[index]["year"])
                + " · "
                + MOVIES[index]["genres"].split(",")[0],
            )
            end = b.text(
                tx,
                y + 52,
                MOVIES[index]["title"],
                18 if b.mobile else 21,
                TEXT,
                700,
                width=tw,
                lineHeight=24,
            )
            end = b.text(
                tx,
                end + 10,
                MOVIES[index]["director"],
                11,
                MUTED,
                width=tw,
                lineHeight=17,
            )
            b.button(
                tx,
                max(end + 15, y + 153),
                "Review this film ↗",
                "login",
                False,
                width=min(tw, 175),
            )
        y += maxh + 22
    b.footer(y + 65)


def review_form(b):
    left = b.margin if b.mobile else (b.width - 780) / 2
    w = b.content if b.mobile else 780
    y = b.header + 55
    b.section("Review editor", left, y, w)
    b.text(left, y, "← Interstellar", 12, MUTED)
    b.link(left, y, 180, 28, "detail", "Back to Interstellar")
    y += 60
    b.eyebrow(left, y, "YOUR PERSPECTIVE MATTERS")
    y += 35
    y = (
        b.text(
            left,
            y,
            "After the credits.",
            42 if b.mobile else 64,
            TEXT,
            700,
            width=w,
            lineHeight=52 if b.mobile else 77,
        )
        + 20
    )
    b.text(
        left,
        y,
        "Share your take on Interstellar (2014).",
        15,
        MUTED,
        width=w,
        lineHeight=25,
    )
    y += 70
    panel_y = y
    pad = 20 if b.mobile else 32
    px = left + pad
    inner = w - 2 * pad
    b.rect(
        left,
        y,
        w,
        680 if b.mobile else 590,
        SURFACE,
        8,
        "Review form panel",
        stroke="#292929",
    )
    y += 32
    b.text(px, y, "Your rating / 10", 16, TEXT)
    y += 40
    cols = 5 if b.mobile else 10
    bw = (inner - 6 * (cols - 1)) / cols
    for j in range(10):
        xx = px + (j % cols) * (bw + 6)
        yy = y + (j // cols) * 53
        b.rect(xx, yy, bw, 45, "#161616", 4, "Rating / " + str(j + 1), stroke="#555555")
        b.text(
            xx + (bw - font(14).getlength(str(j + 1))) / 2,
            yy + 12,
            str(j + 1),
            14,
            TEXT,
            lineHeight=21,
        )
    y += 115 if b.mobile else 62
    b.text(px, y, "Select a score from 1 to 10.", 11, MUTED)
    y += 45
    b.field(
        px,
        y,
        inner,
        "Your review",
        "What stayed with you after the credits rolled?",
        height=225,
    )
    y += 295
    y = (
        b.text(
            px,
            y,
            "Be thoughtful. Be honest. Keep it about the film. Maximum 5,000 characters.",
            11,
            MUTED,
            width=inner,
            lineHeight=18,
        )
        + 22
    )
    b.button(px, y, "Publish review ↗", "detail")
    b.footer(max(y + 120, panel_y + (750 if b.mobile else 660)))


def profile(b, signed=False):
    y = b.header + 80
    b.section("Personal collection", 0, y)
    if not signed:
        tw = b.content if b.mobile else 660
        x = b.margin
        b.eyebrow(x, y, "YOUR LIFE IN FILM")
        y += 35
        y = (
            b.text(
                x,
                y,
                "A collection\nthat feels like you.",
                42 if b.mobile else 66,
                TEXT,
                700,
                width=tw,
                lineHeight=51 if b.mobile else 79,
            )
            + 25
        )
        y = (
            b.text(
                x,
                y,
                "Keep your next great watch close. Your account brings saved films and everything you've reviewed together in one place.",
                16,
                MUTED,
                width=tw,
                lineHeight=27,
            )
            + 28
        )
        b.button(x, y, "Sign in to your watchlist ↗", "login", width=265)
        b.button(
            x if b.mobile else x + 280,
            y + (65 if b.mobile else 0),
            "Create an account",
            "register",
            False,
            width=190,
        )
        cx = b.margin if b.mobile else b.margin + 730
        cy = y + 155 if b.mobile else b.header + 100
        cw = b.content if b.mobile else b.content - 730
        b.rect(
            cx, cy, cw, 370, "#242219", 8, "Collection feature panel", stroke="#504629"
        )
        b.eyebrow(cx + 28, cy + 30, "YOUR PERSONAL COLLECTION")
        b.text(
            cx + 28,
            cy + 82,
            "One place for\nevery great story.",
            32,
            TEXT,
            700,
            width=cw - 56,
            lineHeight=40,
        )
        for j, label in enumerate(
            [
                "Save films you want to watch",
                "Find your past reviews",
                "Revisit and update your ratings",
            ]
        ):
            yy = cy + 195 + j * 47
            b.rect(cx + 28, yy - 8, cw - 56, 1, "#3a362b")
            b.text(cx + 28, yy, "0" + str(j + 1), 10, GOLD)
            b.text(cx + 58, yy, label, 12, TEXT, width=cw - 86, lineHeight=18)
        b.footer(max(y + (185 if b.mobile else 160), cy + 445))
    else:
        b.rect(b.margin, y, 72, 72, "#393629", 36, "Sample account avatar")
        b.text(b.margin + 22, y + 13, "F", 32, GOLD, 700)
        x = b.margin + 95
        b.eyebrow(x, y, "YOUR LIFE IN FILM")
        b.text(x, y + 30, "filmlover", 32 if b.mobile else 48, TEXT, 700)
        b.text(
            x,
            y + 95,
            "Member since November 2026 · 3 saved films · 1 review",
            12,
            MUTED,
            width=b.content - 95,
        )
        y += 180
        b.section("Personal watchlist", 0, y)
        y = b.heading(y, "Your watchlist", action=("Find more films ↗", "browse"))
        y = b.grid(y, [0, 1, 4])
        y += 35
        b.section("Personal review history", 0, y)
        y = b.heading(y, "Your reviews")
        cw = b.content if b.mobile else (b.content - 40) / 3
        b.rect(b.margin, y, cw, 275, SURFACE, 6, "Sample review card", stroke="#292929")
        b.rect(b.margin + 24, y + 25, 36, 36, "#393629", 18, "Reviewer avatar")
        b.text(b.margin + 36, y + 32, "F", 14, GOLD, 700)
        b.text(b.margin + 73, y + 25, "filmlover", 13, TEXT, 700)
        b.text(b.margin + 73, y + 47, "Nov 11, 2026", 10, MUTED)
        b.text(b.margin + cw - 65, y + 25, "★ 8/10", 12, GOLD, 700)
        b.text(b.margin + 24, y + 90, "Interstellar ↗", 18, TEXT, 700)
        b.text(
            b.margin + 24,
            y + 130,
            "An unforgettable journey through space and time. The score and performances stayed with me long after the credits.",
            13,
            "#bdbdbd",
            width=cw - 48,
            lineHeight=23,
        )
        b.text(b.margin, y + 292, "Edit your review ↗", 12, GOLD)
        b.link(b.margin, y + 285, 170, 35, "review-form", "Edit your review")
        b.footer(y + 385)


def auth(b, register=False):
    w = b.content if b.mobile else 500
    x = (b.width - w) / 2
    y = b.header + 65
    p = 20 if b.mobile else 32
    b.section("Account form", x, y, w)
    h = 850 if register else 590
    b.rect(
        x,
        y,
        w,
        h,
        SURFACE,
        8,
        "Registration card" if register else "Sign-in card",
        stroke="#292929",
    )
    xx = x + p
    ww = w - 2 * p
    y += 32
    b.eyebrow(xx, y, "A PLACE FOR FILM PEOPLE" if register else "WELCOME BACK")
    y += 36
    y = (
        b.text(
            xx,
            y,
            "Start your story." if register else "Back to the story.",
            36 if b.mobile else 38,
            TEXT,
            700,
            width=ww,
            lineHeight=45,
        )
        + 15
    )
    y = (
        b.text(
            xx,
            y,
            (
                "Save the films you love. Share what moves you."
                if register
                else "Your watchlist and your next great film await."
            ),
            14,
            MUTED,
            width=ww,
            lineHeight=24,
        )
        + 30
    )
    for label in (
        ["Username", "Password", "Password confirmation"]
        if register
        else ["Username", "Password"]
    ):
        end = b.field(xx, y, ww, label)
        y = end + 24
        if register and label == "Username":
            y = (
                b.text(
                    xx,
                    y,
                    "Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.",
                    11,
                    MUTED,
                    width=ww,
                    lineHeight=18,
                )
                + 20
            )
        if register and label == "Password":
            y = (
                b.text(
                    xx,
                    y,
                    "Your password must contain at least 8 characters and cannot be entirely numeric or too common.",
                    11,
                    MUTED,
                    width=ww,
                    lineHeight=18,
                )
                + 20
            )
    b.button(
        xx,
        y + 8,
        "Create account ↗" if register else "Sign in ↗",
        "profile-signed",
        width=ww,
    )
    b.text(
        xx,
        y + 88,
        "Already a member? Sign in" if register else "New to Frame? Create an account",
        12,
        GOLD,
        width=ww,
    )
    b.link(
        xx, y + 80, ww, 35, "login" if register else "register", "Switch account form"
    )
    b.footer(max(b.header + 65 + h + 85, y + 180))


def pages(b):
    y = b.header + 55
    b.section("Page guide introduction", 0, y)
    b.eyebrow(b.margin, y, "FIND YOUR WAY AROUND")
    y = (
        b.text(
            b.margin,
            y + 35,
            "Your guide to Frame.",
            42 if b.mobile else 72,
            TEXT,
            700,
            width=b.content,
            lineHeight=51 if b.mobile else 86,
        )
        + 15
    )
    y = (
        b.text(
            b.margin,
            y,
            "Discover a story, take a closer look, and make it part of your collection. Every screen is connected below.",
            16,
            MUTED,
            width=min(700, b.content),
            lineHeight=26,
        )
        + 45
    )
    b.section("Page guide tiles", 0, y)
    tiles = [
        (
            "DISCOVER",
            "Home",
            "The spotlight film, trending picks and recent community reviews.",
            "home",
        ),
        (
            "EXPLORE",
            "Browse films",
            "Search the collection by title, director or cast, then filter by genre.",
            "browse",
        ),
        (
            "LOOK CLOSER",
            "Movie detail",
            "Read the story, discover the cast and explore community ratings.",
            "detail",
        ),
        (
            "SHARE",
            "Write a review",
            "Pick a film, sign in, then submit a score and a written review.",
            "review-picker",
        ),
        (
            "COLLECT",
            "My watchlist",
            "Your saved films, account summary and review history.",
            "profile",
        ),
        (
            "WELCOME BACK",
            "Sign in",
            "Continue with your account and return to your next great watch.",
            "login",
        ),
        (
            "GET STARTED",
            "Join Frame",
            "Create an account to save films and share your perspective.",
            "register",
        ),
    ]
    cols = 1 if b.mobile else 2
    gap = 22
    w = (b.content - gap * (cols - 1)) / cols
    for j, (kicker, title, description, target) in enumerate(tiles):
        x = b.margin + (j % cols) * (w + gap)
        yy = y + (j // cols) * 230
        b.rect(x, yy, w, 208, SURFACE, 6, "Guide tile / " + title, stroke="#393939")
        b.eyebrow(x + 28, yy + 28, "0" + str(j + 1) + " / " + kicker)
        b.text(
            x + 28, yy + 75, title + " ↗", 27, TEXT, 700, width=w - 56, lineHeight=35
        )
        b.text(x + 28, yy + 133, description, 14, MUTED, width=w - 56, lineHeight=23)
        b.link(x, yy, w, 208, target, title)
    b.footer(y + math.ceil(len(tiles) / cols) * 230 + 65)


def svg(screen):
    width = screen["width"]
    height = screen["height"]
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" viewBox="0 0 {width} {height}"><title>{escape(screen["name"])}</title><rect width="100%" height="100%" fill="{BG}"/>'
    ]
    for i, l in enumerate(screen["layers"]):
        x, y, w, h = l["x"], l["y"], l["width"], l["height"]
        name = escape(l["name"], quote=True)
        if l["type"] == "text":
            text = ""
            for j, line in enumerate(l["text"].split("\n")):
                text += f'<tspan x="{x}" y="{y+l["size"]+j*l["lineHeight"]}">{escape(line)}</tspan>'
            out.append(
                f'<text data-name="{name}" font-family="Segoe UI,Segoe UI Symbol,Arial,sans-serif" font-size="{l["size"]}" font-weight="{l["weight"]}" letter-spacing="{l["letterSpacing"]}" fill="{l["fill"]}">{text}</text>'
            )
        elif l["type"] == "image":
            clip = ""
            if l.get("radius"):
                clip = f' clip-path="url(#clip{i})"'
                out.append(
                    f'<defs><clipPath id="clip{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{l["radius"]}"/></clipPath></defs>'
                )
            out.append(
                f'<image data-name="{name}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" xlink:href="{ASSETS[l["asset"]]["data"]}"{clip}/>'
            )
        else:
            stroke = (
                f' stroke="{l["stroke"]}" stroke-width="{l["strokeWidth"]}"'
                if l.get("stroke")
                else ""
            )
            out.append(
                f'<rect data-name="{name}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{l.get("radius",0)}" fill="{l["fill"]}"{stroke}/>'
            )
    out.append("</svg>")
    return "".join(out)


def build():
    fetch_assets()
    screens = []
    specs = [
        ("home", "Home", "/", home, False),
        ("browse", "Browse films", "/movies/", browse, False),
        ("detail", "Movie detail", "/movie/1/", detail, False),
        ("review-form", "Write a review", "/movie/1/review/", review_form, True),
        ("profile", "Watchlist entry", "/profile/", profile, False),
        ("login", "Sign in", "/accounts/login/", auth, False),
        ("register", "Register", "/accounts/register/", lambda b: auth(b, True), False),
        ("review-picker", "Review picker", "/reviews/write/", picker, False),
        ("pages", "Pages guide", "/pages/", pages, False),
        (
            "profile-signed",
            "Personal watchlist",
            "/profile/",
            lambda b: profile(b, True),
            True,
        ),
    ]
    # Remove only previously generated mobile SVGs inside this export folder.
    for path in OUT.glob("*-mobile.svg"):
        if path.resolve().parent != OUT.resolve():
            raise ValueError("Unexpected export path")
        path.unlink()
    for mode, width in [("desktop", 1440)]:
        for i, (slug, title, route, render, signed) in enumerate(specs):
            state = (
                "sample-account"
                if slug == "profile-signed"
                else "authenticated-form" if slug == "review-form" else "guest"
            )
            b = Board(slug, title + " / " + mode, width, route, signed, state)
            render(b)
            screen = b.to_dict()
            screen["file"] = (
                f"{i+1:02}-{slug}" + ("" if mode == "desktop" else "-mobile") + ".svg"
            )
            screens.append(screen)
            (OUT / screen["file"]).write_text(svg(screen), encoding="utf-8")
    (OUT / "screens.json").write_text(
        json.dumps(screens, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    (OUT / "assets.json").write_text(
        json.dumps(ASSETS, separators=(",", ":")), encoding="utf-8"
    )
    for key, value in ASSETS.items():
        dest = OUT / "assets"
        dest.mkdir(exist_ok=True)
        (dest / (key + ".jpg")).write_bytes(
            base64.b64decode(value["data"].split(",")[1])
        )
    importer = OUT / "editable-importer"
    importer.mkdir(exist_ok=True)
    (importer / "code.js").write_text(
        (ROOT / "scripts/figma_importer.js").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    manifest = {
        "name": "Frame — Import editable screens",
        "api": "1.0.0",
        "main": "code.js",
        "ui": "ui.html",
        "editorType": ["figma"],
        "documentAccess": "dynamic-page",
        "networkAccess": {"allowedDomains": ["none"]},
    }
    (importer / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    payload = json.dumps(
        {"screens": screens, "assets": ASSETS},
        ensure_ascii=False,
        separators=(",", ":"),
    ).replace("</", "<\\/")
    ui = (
        (ROOT / "scripts/figma_importer_ui.html")
        .read_text(encoding="utf-8")
        .replace("/* EXPORT_DATA */{}", payload)
    )
    (importer / "ui.html").write_text(ui, encoding="utf-8")
    make_readme(screens)
    html = '<!doctype html><html lang="mn"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Frame Figma exports</title><style>body{background:#121212;color:#f5f5f5;font:15px system-ui;padding:32px}a{color:#f5c518}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:22px}article{padding:20px;background:#1e1e1e;border:1px solid #333;border-radius:8px}img{width:100%;height:290px;object-fit:cover;object-position:top;border:1px solid #444}h1{font-size:36px}p{color:#a0a0a0}</style><h1>FRAME / Editable Figma export</h1><p>10 desktop screens. Native editable text requires the offline importer.</p><section>'
    for s in screens:
        html += f'<article><a href="{s["file"]}"><img src="{s["file"]}" alt="{escape(s["name"])}" loading="lazy"><h2>{escape(s["name"])}</h2></a><p>{s["width"]} × {s["height"]} · {len(s["layers"])} layers</p></article>'
    (OUT / "preview.html").write_text(html + "</section>", encoding="utf-8")
    stats = {
        "screens": len(screens),
        "layers": sum(len(s["layers"]) for s in screens),
        "textLayers": sum(l["type"] == "text" for s in screens for l in s["layers"]),
        "imageLayers": sum(l["type"] == "image" for s in screens for l in s["layers"]),
        "assets": len(ASSETS),
        "source": "Frame Django templates and demo movie seed data; reconstructed layout, not DOM capture",
        "figmaExecuted": False,
    }
    (OUT / "export-info.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    archive = ROOT / "artifacts" / "Frame_Figma_Editable.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for path in sorted(OUT.rglob("*")):
            if path.is_file():
                z.write(path, Path("figma_export") / path.relative_to(OUT))
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
    print(json.dumps(stats, indent=2))
    print("ZIP:", archive, archive.stat().st_size, "bytes")


def make_readme(screens):
    names = "\n".join(
        f'- `{s["file"]}` — {s["name"]} ({s["width"]} × {s["height"]})' for s in screens
    )
    text = (
        """# Frame → Figma editable export

Кофены жишээ багцтай адил бүтэцтэй, Frame киноны сайтын 10 desktop дэлгэцийн offline export. Текст, зураг, дүрс тусдаа layer болно. Native Figma файлд импортлох үйлдлийг хэрэглэгч Figma Desktop дээр хийнэ.

## Зөвлөх арга — засварлах Text layer

1. ZIP-ийг бүрэн задлана. `figma_export` хавтас дотор SVG, JSON, `editable-importer` байна.
2. Figma Desktop дээр шинэ Design file нээнэ.
3. Figma menu → Plugins → Development → Import plugin from manifest…
4. `editable-importer/manifest.json` файлыг сонгоно.
5. Plugins → Development → **Frame — Import editable screens** ажиллуулна.
6. `10 desktop screens` сонгогдсон байна.
7. **Import editable screens** товчийг дарж дуусахыг хүлээнэ.

Хэрэв manifest импортлох үед local plugin ID шаардаж байвал Plugins → Development → New plugin → Figma design → Custom UI замаар local plugin үүсгээд, үүссэн manifest-ийн `id`-г хадгалан энэ багцын manifest-ийн бусад тохиргоо ба code.js/ui.html файлыг хуулна. Зохиомол plugin ID ашиглаагүй.

Одоогийн page-ийн байгаа контентын баруун талд шинэ frame-үүд нэмнэ. Өмнөх контентыг устгахгүй. Импортын алдаа гарвал зөвхөн тухайн оролдлогоор үүсгэсэн frame-үүдийг буцаана. Нэг session-д давхар дарахыг хаасан; дахин plugin ажиллуулахад шинэ хуулбар үүснэ.

## SVG-г шууд оруулах

SVG файлуудыг Figma canvas руу чирж болно. Гэхдээ Figma SVG-ийн текстийг vector болгох магадлалтай. **Text layer-ийг үсэг бүрээр нь засах бол importer ашиглана.** JPEG зураг нь editable image fill, бичвэр нь TextNode, panel/button нь RectangleNode болно. Киноны зураг нь bitmap хэвээр; зураг доторх хэвлэмэл poster title тусдаа текст болдоггүй.

## Багцын бүтэц

- `01-home.svg` … `10-profile-signed.svg` — desktop 1440px
- `screens.json` — frame, section group, position, text, shape, image reference, prototype links
- `assets.json` ба `assets/` — багцад шингээсэн artwork; importer интернет ашиглахгүй
- `editable-importer/manifest.json`, `code.js`, `ui.html` — offline importer
- `preview.html` — бүх SVG-ийн browser preview
- `export-info.json` — frame/layer тооллого ба баталгаажуулалтын хүрээ

## Юу засварлаж болох вэ

Text, font, size, color, card surface, button, badge, image fill, frame position, section group. Importer нь боломжтой font-оос Segoe UI, Inter, Arial, Noto Sans дарааллаар сонгоно. Text box-ийн өргөн ба explicit line break-ийг хадгална; font өөр бол бага зэргийн хэмжээсийн зөрүү гарч болно.

Импортын дараа navbar, card, primary action дээр prototype navigation холбох сонголттой. Эдгээр нь Figma доторх дэлгэц хооронд шилжих холбоос; Django registration, review save, database үйлдэл ажиллахгүй. Mobile hamburger-ийн overlay state энэ багцад тусдаа бэлтгээгүй.

## Тайлбар ба хязгаар

Энэ export нь Frame-ийн одоогийн template, CSS дизайн ба demo movie data-аас сэргээн байрлуулсан design reference. Browser DOM-ийн pixel-exact capture биш. Hero shade нь editable олон transparent rectangle-ээр ойролцоолсон. Auto layout, component instances, backend logic автоматаар үүсгэхгүй. Native Figma импортын гүйцэтгэлийг эндээс баталгаажуулаагүй; локал importer smoke test нь API mock дээр ажиллана.

`Personal watchlist` дахь filmlover account, 3 saved films, 1 review нь **зөвхөн дизайн үзүүлэх жишээ төлөв**. Django database-д хэрэглэгч эсвэл review үүсгээгүй. Public home/detail дээр empty review төлөвийг хадгалсан.

Artwork нь одоогийн сайтын demo TMDb URL-уудаас татаж багцад оруулсан. Сургалтын танилцуулгаас гадуур нийтлэхээс өмнө ашиглах эрхийг шалгаарай. Figma token, account credential шаардахгүй, plugin network access нь `none`.

## Дэлгэцүүд

"""
        + names
        + """

Figma file URL: ____________________
Prototype URL: ____________________
"""
    )
    (OUT / "README_MN.md").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    build()
