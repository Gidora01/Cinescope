"""Build the Mongolian report, editable design boards and clean source archive."""

from pathlib import Path
from html import escape
import json
import textwrap
import zipfile
import sys
import ast
import os

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "artifacts"
DESIGN = OUT / "figma-kit"
OUT.mkdir(exist_ok=True)
DESIGN.mkdir(exist_ok=True)

SOURCES = [
    (
        "IMDb Watchlist FAQ",
        "https://help.imdb.com/article/imdb/track-movies-tv/watchlist-faq/G9PA556494DM8YBA",
    ),
    (
        "IMDb Profile FAQ",
        "https://help.imdb.com/article/imdb/general-information/faq-for-the-your-profile-feature/GJSRJTR7G24USEPC",
    ),
    ("TMDb Finding Data", "https://developer.themoviedb.org/docs/finding-data"),
    (
        "TMDb Discover Movie",
        "https://developer.themoviedb.org/reference/discover-movie",
    ),
]


def source(path):
    return (ROOT / path).read_text(encoding="utf-8")


def function(path, name):
    text = source(path)
    node = next(
        n
        for n in ast.walk(ast.parse(text))
        if isinstance(n, ast.FunctionDef) and n.name == name
    )
    start = min([node.lineno] + [d.lineno for d in node.decorator_list])
    return "\n".join(text.splitlines()[start - 1 : node.end_lineno])


def css_rule(selector):
    text = source("static/css/style.css")
    if selector not in text:
        selector = selector.replace("{", " {")
    start = text.index(selector)
    return text[start : text.index("}", start) + 1]


# Paragraphs describe decisions and actual implementation, rather than claiming
# a Figma file or a teacher approval that has not been provided.
SECTIONS = []


def add(title, paragraphs, code="", file=""):
    SECTIONS.append(
        {"title": title, "paragraphs": paragraphs, "code": code, "file": file}
    )


add(
    "1 Сэдэв зорилго ба хамрах хүрээ",
    [
        "Сэдэв: Frame киноны мэдээлэл, үнэлгээ, сэтгэгдэл болон хувийн watchlist бүхий веб систем. Зорилго нь хэрэглэгч кино олох, дэлгэрэнгүй мэдээлэл унших, 1–10 оноогоор үнэлэх, сэтгэгдлээ нийтлэх, үзэхээр төлөвлөсөн киногоо хадгалах урсгалыг Django болон цэвэр HTML, CSS, JavaScript ашиглан хэрэгжүүлэх юм.",
        "Зорилтот хэрэглэгч нь үзэх киногоо сонгож буй кино сонирхогч. Гол урсгал: Discover → Browse films → Movie detail → Write a review → Sign in → Review form → Movie detail. Хоёр дахь урсгал: Movie detail → Add to watchlist → My watchlist.",
        "Багшийн тавьсан 5-аас дээш хуудасны шаардлагад хариу болгон 7 үндсэн дэлгэц, нэмэлтээр Review picker ба Pages guide гэсэн 2 дэлгэц хэрэгжүүлэв. Кино бүрийн detail URL-ийг тусдаа дизайн гэж давхар тоолоогүй. Admin нь энэ тоонд ороогүй.",
        "Сэдэв баталгаажуулсан багш: ____________________. Оюутны нэр, код: ____________________. Бүлэг: ____________________. Баталгаажуулсан огноо: ____________________. Эдгээр нь оюутан бодитоор бөглөх мэдээлэл болно.",
    ],
)
add(
    "2 Судалгааны арга ба эх сурвалж",
    [
        "Харьцуулах системээр IMDb болон The Movie Database буюу TMDb-ийг сонгов. Аль аль нь кино олох, киноны тухай мэдээлэлд хүрэхэд чиглэсэн тул Frame-ийн үндсэн хэрэглээтэй холбоотой. 2026 оны 11 сарын 11-нд үйлчилгээний албан ёсны тусламж болон хөгжүүлэгчийн баримт бичгийг шалгав.",
        "IMDb-ийн Watchlist, Profile тайлбар; TMDb-ийн Finding Data болон Discover Movie баримт бичгийг ашиглав. Энэ нь үйл ажиллагаанд төвлөрсөн баримт бичгийн судалгаа бөгөөд хэрэглэгчийн ярилцлага, usability хэмжилт хийсэн гэсэн үг биш. Үндсэн вебүүдэд шууд хандах оролдлого хязгаарлагдсан учраас тэдгээрийн өнөөгийн дэлгэцийг үзэж баталгаажуулсан мэтээр тайлбарлаагүй.",
        "Харьцуулах шалгуур: кино олох арга, хувийн цуглуулга, хэрэглэгчийн үйлдлийн түүх, Frame-д хэрэгжүүлэх цар хүрээ. Давуу тал гэдэг нь тухайн боломж манай хэрэглэгчийн зорилгыг хэрхэн дэмжихийг үнэлсэн дизайны дүгнэлт юм.",
    ]
    + [f"Эх сурвалж {i + 1}: {name}. {url}" for i, (name, url) in enumerate(SOURCES)],
)
add(
    "3 IMDb судалгаа ба хэрэгжүүлсэн санаа",
    [
        "IMDb-ийн албан ёсны тайлбарт Watchlist нь үзэхийг хүссэн бүтээлээ хадгалах боломж бөгөөд киноны title page дээрх нэмэх үйлдлээр ашигладаг гэж тодорхойлсон. Манай хэрэглээнд энэ нь олсон киногоо дараа дахин хайх шаардлагыг бууруулна. [1]",
        "Frame-д Movie detail дээр Add to watchlist товч, Profile дээр зөвхөн тухайн хэрэглэгчийн хадгалсан кино харагдах жагсаалт хэрэгжүүлсэн. Давхар хадгалалтыг database unique constraint-ээр хориглосон. IMDb-ийн олон төрлийн эрэмбэлэлтийг энэ хувилбарт дуурайлгүй хадгалсан огноогоор жагсаасан.",
        "IMDb Profile нь ratings, reviews болон жагсаалтын үйлдлүүдийг нэгтгэдэг гэж тайлбарладаг. Энэ санааг Frame-ийн хувийн хуудасны review history хэсэгт хялбаршуулан тусгасан. Эндээс өмнөх сэтгэгдлээ дахин нээж засах боломжтой. [2]",
        "Дизайны шийдвэр: watchlist холбоосыг зочинд ч харагдуулж, хоосон redirect-ийн оронд хэрэглээний тайлбар ба Sign in үйлдэл үзүүлнэ. Хувийн өгөгдөл нь нэвтэрсний дараа л харагдана. Ингэснээр боломжийн оршин байгааг нуухгүйгээр өгөгдлийн тусгаарлалтыг хадгална.",
    ],
)
add(
    "4 TMDb судалгаа ба харьцуулсан дүгнэлт",
    [
        "TMDb-ийн Finding Data баримт бичиг текстэн search болон нөхцөлөөр discover хийхийг ялгадаг. Frame-д энэ зарчмыг хайлтын input, genre select гэсэн хоёр ойлгомжтой хэрэгсэлд буулгасан. Title, director, cast хайлт ба яг тохирох genre шүүлтүүрийг Django ORM гүйцэтгэнэ. [3]",
        "TMDb Discover Movie нь олон шүүлтүүр, эрэмбэлэх сонголттой. Давуу тал нь хэрэгцээнд нийцсэн кино олох боломж; жижиг бие даалтын хувьд бүх шүүлтүүрийг шууд нэмбэл интерфейс төвөгтэй болох тул зөвхөн genre ба текстэн хайлтыг сонгов. Энэ нь дизайны цар хүрээний шийдвэр юм. [4]",
        "Харьцуулалт: IMDb-ээс авч буй гол санаа нь хувийн цуглуулга ба review history; TMDb-ээс авч буй санаа нь search/discover-ийн ялгаа. Frame эдгээрийг нэгтгэж, кино олох → detail унших → хадгалах эсвэл review бичих гэсэн богино урсгалтай болгосон.",
        "Өөрийн визуал шийдэл: бараан фон, алтан accent, нэгэн жигд poster grid, товч metadata, тодорхой primary action. Эдгээрийг өнөөгийн IMDb/TMDb дэлгэцээс хуулбарласан гэж үзэхгүй. Frame нь тухайн үйлчилгээний API-тай live синк хийгээгүй; SQLite дахь demo өгөгдлөө ашигладаг.",
    ],
)
add(
    "5 Мэдээллийн бүтэц ба бүх дэлгэц",
    [
        "01 Home / — featured hero, Trending now, Top rated, Recent reviews. 02 Browse /movies/ — poster grid, текстэн хайлт, genre filter, үр дүнгүй төлөв. 03 Detail /movie/<pk>/ — synopsis, runtime, director, cast, editorial score, community score болон review жагсаалт.",
        "04 Review form /movie/<pk>/review/ — нэвтэрсэн хэрэглэгчийн 1–10 radio rating ба review text. 05 Profile /profile/ — зочинд account entry дэлгэц, нэвтэрсэн үед account summary, watchlist, review history. 06 Login /accounts/login/ — Django session authentication. 07 Register /accounts/register/ — username, password validation ба автоматаар нэвтрэх.",
        "08 Review picker /reviews/write/ — ямар кинонд сэтгэгдэл бичихээ сонгох, хайх. 09 Pages /pages/ — бүх дэлгэцийн зориулалтыг тайлбарласан шууд холбоосууд. Navbar-д Discover, Browse films, Film spotlight, Write a review, My watchlist, Pages байна; account холбоос нь нэвтрэх төлөвөөс хамаарна.",
        "Киноны картын зураг, нэр хоёул detail руу орно. Нэвтрээгүй үед review сонговол login руу next параметртэй очиж, амжилттай нэвтэрсний дараа сонгосон review form-д буцна. Detail ба review дэлгэц нь сонгосон киноны өгөгдөлтэй ажилладаг тул киноны ID шаарддаг.",
    ],
    source("movies/urls.py"),
    "movies/urls.py",
)
add(
    "6 Дизайны систем ба Figma шилжүүлэх материал",
    [
        "Өнгө: background #121212, surface #1e1e1e, үндсэн текст #f5f5f5, туслах текст #a0a0a0, accent #f5c518. Typography нь system-ui sans-serif; том гарчигт clamp ашиглаж дэлгэцийн өргөнтэй хамт өөрчлөгдөнө. Spacing нь голчлон 8, 16, 24, 32, 40 pixel хэмжээнд тулгуурлана.",
        "Reusable component: navbar, primary/secondary button, movie card, review card, score badge, form field, rating radio, empty state, notice. base.html нь global бүтэц; _card.html ба _review.html нь давхар кодыг багасгана. Нэг component өөрчлөгдөхөд ашигласан бүх дэлгэцэд нөлөөлнө.",
        "figma-kit хавтаст desktop 1440 px болон mobile 390 px хувилбарын засварлах боломжтой SVG дэлгэцүүд, token JSON, холбоостой prototype.html, Figma импортлох заавар орсон. SVG нь зураг хэлбэрийн screenshot биш; текст, дүрс тусдаа vector элементтэй. Эдгээр нь implementation-тэй тулгаж бэлтгэсэн дизайн материал юм.",
        "Figma file URL: ____________________. Prototype URL: ____________________. Figma account-д импорт хийж, Auto layout, components, interactive connections тохируулах болон Figma холбоосын нотолгоог нэмэх ажил тусдаа үлдэнэ. SVG багцыг native Figma файл эсвэл кодоос өмнө батлагдсан дизайн гэж тайлагнахгүй.",
    ],
    "\n".join(source("templates/base.html").splitlines()[8:12]),
    "templates/base.html",
)
add(
    "7 HTML5 семантик бүтэц ба template inheritance",
    [
        "base.html нь <!doctype html>, html lang, UTF-8 charset, viewport, header/nav/main/footer гэсэн семантик бүтцийг агуулна. viewport meta нь mobile browser-д layout-ийг төхөөрөмжийн өргөний дагуу тооцох нөхцөл болдог. Гол агуулгад очих Skip to content холбоос нь keyboard хэрэглээнд тусална.",
        "Хуудас бүр extends base.html ашиглаж title ба content block-оо бөглөнө. Ингэснээр sticky navbar, CSS, JavaScript, footer-ийг дэлгэц бүрт дахин бичихгүй. include нь movie/review card-ийн бүтцийг дахин ашиглана. url tag нь нэрлэсэн route-оос зөв URL гаргана.",
        "Киноны зураг alt тайлбартай, form field label-тай, interactive menu aria-controls болон aria-expanded төлөвтэй. Error message нь тухайн form-ын алдааг хэрэглэгчид харуулна. Урт user text-д overflow-wrap ашиглан card-ийн өргөнийг эвдэхээс сэргийлнэ.",
    ],
    "\n".join(source("templates/movies/home.html").splitlines()[:12]),
    "templates/movies/home.html",
)
add(
    "8 CSS variables ба Flexbox",
    [
        "CSS custom properties нь theme-ийн утгуудыг нэг газраас удирдана. Жишээлбэл --accent өөрчлөгдвөл buttons, rating, label-ийн алтан өнгө хамт шинэчлэгдэнэ. box-sizing:border-box нь padding ба border-ийг өргөний тооцоонд оруулж responsive хэмжээг ойлгомжтой болгоно.",
        "Flexbox нь нэг тэнхлэгийн эгнээ/баганын байрлалд хэрэглэгдсэн. .nav нь logo ба link group-ийг зайтай байрлуулна; .actions нь товчлууруудыг зэрэгцүүлж flex-wrap-аар багтаамж хүрэхгүй үед дараагийн мөрт шилжүүлнэ. .metadata нь release year, runtime, score-ийг багцалдаг.",
        "Desktop navbar нь урт холбоосуудыг багтаахын тулд дунд хэмжээний дэлгэц дээр мөрөө нугална. 700px-аас доош hamburger menu болж босоо navigation үзүүлнэ. Flexbox болон grid нь өөр өөр зорилгод хэрэглэгдсэн; бүх байрлалыг absolute position-оор зурж хийгээгүй.",
    ],
    css_rule(".nav{") + "\n\n" + css_rule(".actions{"),
    "static/css/style.css",
)
add(
    "9 CSS Grid ба responsive зохиомж",
    [
        "Movie grid нь repeat(6,minmax(0,1fr)) ашигласан зургаан тэнцүү баганатай. minmax(0,1fr) нь урт гарчигтай үед cell minimum width агуулгаар хэт томрох эрсдэлийг бууруулна. Gap нь card хоорондын жигд зайг өгнө.",
        "1100px-аас доош movie grid 3 багана, 700px-аас доош 2 багана болно. Detail-ийн poster ба текст хоёр баганаас нэг багана руу, reviews гурван баганаас нэг багана руу шилжинэ. Review picker ба page guide хоёр баганаас нэг рүү шилжинэ.",
        "shell нь width:min(1280px,90%) тул өргөн дэлгэц дээр хэт сунахгүй, жижиг дэлгэц дээр хоёр талын зайтай үлдэнэ. Poster-д aspect-ratio:2/3, object-fit:cover ашиглана. Hero гарчиг clamp-тай. Responsive гэдэг нь зөвхөн жижигрүүлэх бус агуулгын эрэмбэ, баганын тоо, navigation-ийн хэлбэрийг өөрчлөх юм.",
        "Гараар шалгах хэмжээ: 1440, 1024, 768, 390, 320px. Horizontal scrollbar гарахгүй, button ба input хүрэхэд тохиромжтой, poster/heading давхцахгүй, menu keyboard-аар ажиллах эсэхийг шалгана. Browser визуал QA энэ удаад автоматжуулалтын хязгаарлалтаар баталгаажаагүй тул энэ жагсаалтыг гараар гүйцээх ёстой.",
    ],
    css_rule(".movie-grid{") + "\n\n" + css_rule(".detail-layout{"),
    "static/css/style.css",
)
add(
    "10 Интерактив төлөв ба Vanilla JavaScript",
    [
        "app.js нь гаднын JavaScript framework ашиглахгүй. querySelector ба addEventListener-ээр UI элементүүдийг холбоно. Optional chaining нь тухайн control байхгүй дэлгэц дээр null reference алдаа гарахаас сэргийлнэ.",
        "Hamburger товч click хийхэд aria-expanded болон .is-open class-ийг зэрэг шинэчилнэ. Энэ нь дэлгэц уншигчид menu-ийн төлөв мэдэгдэх, CSS-д нээлттэй жагсаалтыг үзүүлэх хоёр үүрэгтэй.",
        "Quick filter нь server-ээс аль хэдийн ирсэн card-уудын data-title утгыг шүүж hidden төлөвийг солих client-side хайлт юм. Харин үндсэн search ба genre нь GET хүсэлтээр database query хийдэг. Quick filter бүх database-д хайлт хийж байгаа мэт тайлбарлахгүй.",
        "Rating picker нь native radio input-ийг хадгалж, сонгосон оноо хүртэл .filled class өгдөг. Form submission-ийн бодит утга input-оос ирнэ. Image error event нь эвдэрсэн poster-ийг title бүхий fallback card-аар солино. JavaScript унтарсан үед үндсэн server search, form, desktop navigation хэвээр; mobile menu-ийн toggle-д JavaScript шаардлагатай.",
    ],
    source("static/js/app.js"),
    "static/js/app.js",
)
add(
    "11 Django MVT ба request response урсгал",
    [
        "Model нь өгөгдлийн schema ба холбоог, View нь хүсэлтийн логик ба context-ийг, Template нь HTML дүрслэлийг хариуцна. Browser GET /movies/ хүсэлт илгээхэд config/urls.py нь movies/urls.py руу дамжуулж, browse view ORM query хийн render-ээр template ба context нэгтгэн response буцаана.",
        "settings.py дотор SQLite database, templates directory, static files directory болон middleware-ууд тохируулсан. AuthenticationMiddleware нь request.user өгдөг; CsrfViewMiddleware нь state-changing form хүсэлтийг шалгадаг; messages middleware нь амжилтын мэдэгдлийг дараагийн response-д дамжуулна.",
        "context_processors.navigation нь featured эсвэл эхний киног global context-д оруулна. Navbar-ийн Film spotlight холбоос ингэж бодит кино руу чиглэнэ. Өгөгдөлгүй үед уг холбоос нуугдана; seed_movies ажиллуулсны дараа бүх demo кино харагдана.",
    ],
    source("config/urls.py"),
    "config/urls.py",
)
add(
    "12 Өгөгдлийн загвар ба холбоос",
    [
        "Movie нь title, release_year, synopsis, runtime, genres, director, cast, artwork URL, editorial_rating, trending, featured талбаруудтай. genres ба cast-ийг энэ жижиг төсөлд comma-separated текстээр хадгалж property-оор жагсаалт болгодог. Том системд Genre, Person гэсэн тусдаа model, ManyToMany холбоо илүү тохиромжтой.",
        "Review нь Movie болон Django user руу ForeignKey-тай. Нэг movie олон review, нэг user олон review-тэй. rating талбарт 1–10 validator болон database check constraint хоёул бий. Нэг user нэг movie-д зөвхөн нэг review-тэй байх unique constraint нь дахин нийтлэх үед давхар өгөгдөл үүсгэхгүй.",
        "Watchlist нь user ба movie хоёрын холбоос бүхий завсрын model юм. added_at нь хадгалсан хугацааг өгнө. user/movie unique constraint нь нэг киног давхар хадгалахыг хориглоно. CASCADE нь холбогдох хэрэглэгч эсвэл кино устахад түүний review/watchlist entry-ийг хамт цэвэрлэнэ.",
        "ER холбоо: User 1 → N Review; Movie 1 → N Review; User 1 → N Watchlist; Movie 1 → N Watchlist. Review ба Watchlist нь хоёулаа эзэмшигч user-аа агуулдаг тул personal query-г request.user-аар хязгаарлах боломжтой.",
    ],
    source("movies/models.py")[source("movies/models.py").index("class Review") :],
    "movies/models.py",
)
add(
    "13 ORM хайлт ба контекст",
    [
        "rated_movies нь Avg(review rating), Count(review) annotation-аар кино бүрийн community score ба review count-ийг нэг query-д гаргана. Home нь featured, trending болон editorial_rating-аар эрэмбэлсэн жагсаалтыг context-д өгдөг. Recent reviews нь select_related-аар movie/user-тай хамт татагдана.",
        "browse-ийн q утга title, director, cast талбарт icontains хайлт хийдэг. Q объектуудыг OR холбоосоор нэгтгэсэн. genres нь comma-separated учраас сонгосон genre-г genre_list дотор яг тааруулж ID жагсаалтаар шүүдэг; энэ арга жижиг demo dataset-д тохиромжтой.",
        "Хайлтын input GET method-той тул URL-ийг bookmark/share хийж болно. request.GET-ийн утгыг template-д буцааж input/select-ийн одоогийн төлөв хадгална. Үр дүнгүй үед тайлбартай empty state үзүүлнэ. Django ORM нь query параметрүүдийг SQL string болгон гараар залгаж бичихээс зайлсхийдэг.",
    ],
    function("movies/views.py", "browse"),
    "movies/views.py",
)
add(
    "14 Community score ба rating breakdown",
    [
        "Editorial score нь seed/admin-аас өгсөн demo үнэлгээ. Community score нь бодит Review.rating утгуудын арифметик дундаж. Тэдгээрийг UI дээр тусад нь label хийсэн тул хэрэглэгч editorial score-ийг өөрийн өгсөн үнэлгээнүүдийн дундажтай андуурахгүй.",
        "Breakdown нь review-үүдийг rating-аар бүлэглэж Count тоолно. Тухайн онооны хувь = тэр онооны review count / нийт review count × 100. Review байхгүй үед хуваах үйлдлийг хийхгүй, хувь 0 ба score — үзүүлнэ. Нэг ширхэг 8 оноотой review байвал community score 8.0, 8-ын мөр 100 хувь байна.",
        "Энэ төсөл IMDb-ийн weighted эсвэл Bayesian алгоритмыг хэрэгжүүлээгүй. Meter элемент нь 0–100 утгатай бөгөөд aria-label нь хэдэн review байгааг тайлбарлана. Нэвтэрсэн хэрэглэгч тухайн киног хадгалсан эсэхийг тусдаа exists query тогтооно.",
    ],
    function("movies/views.py", "movie_detail"),
    "movies/views.py",
)
add(
    "15 Form validation ба review хадгалалт",
    [
        "ReviewForm нь ModelForm; rating нь TypedChoiceField бөгөөд coerce=int ашиглан POST string-ийг integer болгоно. Choices нь 1–10 утгыг л зөвшөөрнө. Textarea нь 5000 тэмдэгтийн maximum-тай; model validation нь server талд мөн хязгаарлана.",
        "GET үед тухайн user/movie review байгаа эсэхийг шалгаж instance өгнө. Өмнөх review байвал form-ыг тэр утгаар бөглөж edit болгоно. POST үед form.is_valid() амжилттай байвал commit=False-ээр object бэлтгэж user/movie-г request ба URL-аас оноогоод хадгална. Хэрэглэгчийн POST-оос owner ID авахгүй.",
        "Хадгалсны дараа detail руу redirect хийх нь browser refresh дээр дахин POST хийхээс хамгаалах Post/Redirect/Get урсгал юм. Алдаатай form-ыг ижил template-д error message-тэй буцаана. Empty POST-ыг ч bound form болгон validate хийдэг.",
    ],
    source("movies/forms.py") + "\n\n" + function("movies/views.py", "write_review"),
    "movies/forms.py ба movies/views.py",
)
add(
    "16 Authentication ба өгөгдлийн хамгаалалт",
    [
        "Registration нь Django UserCreationForm ашиглан password confirmation, урт, түгээмэл password зэрэг validator ажиллуулна. Django password-ийг plain text хадгалахгүй. Амжилттай бүртгэсний дараа login функц session үүсгэнэ. LoginView нь next URL-ийн зөвшөөрөгдсөн host-ийг Django-ийн стандарт механизмаар шалгана.",
        "Review submit болон watchlist toggle нь login_required хамгаалалттай. Profile-ийн public төлөв нь зөвхөн тайлбар бөгөөд user data харуулахгүй; authenticated query нь request.user.watchlist болон request.user.reviews-ээр хязгаарлагдана. Өөр хэрэглэгчийн account ID-г URL-аас авч profile үзүүлэхгүй.",
        "Өгөгдөл өөрчлөх watchlist ба logout нь POST-only. Form бүр csrf_token агуулна. Template autoescape нь review дотор оруулсан HTML/script-ийг ажиллуулахын оронд текстээр харуулна. Эдгээр нь authentication, authorization, CSRF, XSS гэсэн өөр өөр хамгаалалтууд юм.",
    ],
    function("movies/views.py", "toggle_watchlist")
    + "\n\n"
    + function("movies/views.py", "profile"),
    "movies/views.py",
)
add(
    "17 Admin migrations ба demo өгөгдөл",
    [
        "admin.py нь Movie, Review, Watchlist model-уудыг бүртгэн list_display, search_fields, list_filter тохируулдаг. Admin руу зөвхөн superuser/staff эрхтэй хэрэглэгч орно. createsuperuser командаар өөрийн account үүсгэнэ; кодод нийтэд мэдэгдэх default password байхгүй.",
        "makemigrations нь model schema-г migration Python файл болгоно. migrate нь түүнийг SQLite-д хэрэгжүүлнэ. 0001_initial.py төсөлд багтсан тул архивыг шинээр задлаад migrate хийхэд table-ууд үүснэ.",
        "seed_movies нь есөн киноны demo metadata оруулна. update_or_create нь title/year-ээр өмнөх киног олж update хийдэг тул дахин ажиллуулахад duplicate movie үүсгэхгүй. Command нь хэрэглэгчийн review/watchlist-ийг устгахгүй, зохиомол хэрэглэгч болон review үүсгэхгүй.",
        "Artwork нь external demo URL учраас интернет шаардана. Image fallback байгаа ч hero artwork ажиллахгүй үед фон бараан хэвээр байна. Нийтлэхээс өмнө зураг ашиглах эрх болон эх сурвалжийн шаардлагыг баталгаажуулах хэрэгтэй.",
    ],
    source("movies/admin.py"),
    "movies/admin.py",
)
add(
    "18 Ажиллуулах ба танилцуулах дараалал",
    [
        "Архивыг задлаад terminal-ийг manage.py байрлах хавтаст нээнэ. Python virtual environment үүсгэж requirements.txt суулгаад migrate, seed_movies ажиллуулна. Дараа runserver ажиллуулж http://127.0.0.1:8000/pages/ дээрээс бүх дэлгэцийг нээнэ.",
        "Хамгаалалтын танилцуулга: 1) Home hero ба grid үзүүлэх; 2) Browse дээр Drama genre эсвэл Nolan хайх; 3) Detail нээх; 4) Register хийх; 5) 8/10 review нийтлэх; 6) ижил review-г засаж нэг бичлэг хэвээр байгааг харуулах; 7) watchlist нэмээд Profile дээр үзүүлэх; 8) sign out хийгээд хувийн өгөгдөл харагдахгүйг шалгах.",
        "Responsive танилцуулгад browser DevTools ашиглан 1440px desktop, 768px tablet, 390px mobile хэмжээг харьцуулна. Navbar, film grid, detail layout, review picker, form-ийн rating control дээр flex/grid/media query-ийн үр нөлөөг тайлбарлана.",
    ],
    "python -m venv .venv\n.\\.venv\\Scripts\\Activate.ps1\npython -m pip install -r requirements.txt\npython manage.py migrate\npython manage.py seed_movies\npython manage.py createsuperuser\npython manage.py runserver",
    "PowerShell",
)
add(
    "19 Шалгалт ба нотолгооны хязгаар",
    [
        "Автомат тест нь public хуудас render хийх, search/filter, registration, review create/update, rating validation, POST-only watchlist, өөр хэрэглэгчийн watchlist тусгаарлалт, POST-only logout-ийг шалгана. Нэмэлтээр шинэ navigation холбоосууд, public profile entry, review picker, HTML escaping болон CSRF enforcement шалгасан.",
        "Гүйцэтгэсэн command: python manage.py check; python manage.py test; python manage.py makemigrations --check --dry-run. Үр дүнгийн бодит тэмдэглэлийг validation.txt файлд хадгална. Автомат тест нь browser-ийн бодит pixel layout, touch interaction эсвэл бүх browser-ийн нийцлийг батлахгүй.",
        "Browser automation нь идэвхтэй browser URL-ийг найдвартай тогтоож чадаагүй тул visual QA зогссон. Иймээс desktop/mobile харагдах байдал баталгаажсан гэж дүгнээгүй. Гараар хийх шалгалтыг HANDOFF.md-д жагсаасан. Figma URL ба багшийн topic approval мөн тусдаа нотолгоо шаардана.",
    ],
    function("movies/tests.py", "test_navigation_exposes_all_page_types")
    + "\n\n"
    + function("movies/tests.py", "test_review_text_is_escaped_and_csrf_enforced"),
    "movies/tests.py",
)
add(
    "20 Шаардлагын нийцэл ба цаашдын ажил",
    [
        "Кодын deliverable: Django MVT, SQLite, 7 үндсэн ба 2 нэмэлт дэлгэц, flexbox/grid, responsive CSS, Vanilla JS, auth, reviews, watchlist, admin, migrations, seed data, автомат тест болон ZIP бүтэц бэлтгэгдсэн. Bootstrap ашиглаагүй нь шаардлага зөрчихгүй; багш ашиглаж болно гэж заасан.",
        "Тайлан нь хоёр төстэй системийн албан ёсны баримт бичгийн судалгаа, санааг сонгосон шалтгаан, архитектур, HTML/CSS/JS/Django ойлголтуудыг бодит кодын хэсгүүдтэй тайлбарласан. Бүрэн эх код ZIP-д орно; тайланд сонгосон хэсгүүдийг тайлбарласан тул бүх мөрийг давтахгүй.",
        "Figma-д бэлтгэсэн SVG материалыг импортлоод components, auto layout, prototype connections тохируулж, file/prototype холбоосыг бөглөх ёстой. Зөвхөн SVG import kit байгааг Figma дээр зурж дууссан гэж үзэхгүй. Кодыг Figma-аас өмнө бэлтгэсэн ажлын дарааллыг буцаан өөрчилсөн мэтээр тайлагнахгүй.",
        "Багшийн сэдэв баталгаажуулалтыг оюутан авна. Production deployment нь энэ бие даалтын localhost хүрээнээс гадуур: secret key, DEBUG, HTTPS, static serving, secure cookies болон backup-ийг бодит орчинд тусад нь тохируулах шаардлагатай. Шинэ feature-ийн боломж: normalized Genre model, pagination, review moderation болон зөвшөөрөгдсөн API интеграц.",
    ],
)


def make_html_report():
    toc = "".join(
        f'<li><a href="#s{i}">{escape(s["title"])}</a></li>'
        for i, s in enumerate(SECTIONS)
    )
    content = []
    for i, s in enumerate(SECTIONS):
        body = "".join(f"<p>{escape(p)}</p>" for p in s["paragraphs"])
        code = (
            f'<p class="file">Кодын эх: {escape(s["file"])}</p><pre><code>{escape(s["code"])}</code></pre>'
            if s["code"]
            else ""
        )
        content.append(
            f'<section id="s{i}"><h2>{escape(s["title"])}</h2>{body}{code}</section>'
        )
    html = (
        """<!doctype html><html lang="mn"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Frame бие даалтын тайлан</title><style>
    *{box-sizing:border-box}body{font:16px/1.8 system-ui,sans-serif;color:#202020;background:#eee;margin:0}main{max-width:960px;margin:auto;padding:60px 64px;background:white}h1{font-size:38px;line-height:1.3;color:#000}h2{font-size:25px;line-height:1.4;color:#000;margin-top:60px}a{color:#795d00}pre{font:12px/1.65 Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere;background:#f4f4f4;border:1px solid #ddd;padding:20px}.file{font-size:13px;color:#555;margin-bottom:8px}.meta{color:#555;font-size:14px}li{margin:5px 0}p{overflow-wrap:anywhere}.print{border:0;padding:10px 18px;background:#222;color:white;cursor:pointer}@page{size:A4;margin:18mm}@media print{body{background:white;font-size:10.5pt}main{padding:0;max-width:none}.print{display:none}h2{break-before:page;margin-top:0}h1,h2{break-after:avoid}pre{font-size:8pt}a{color:inherit}li{margin:2px 0}}
    </style><main><p class="meta">ВЕБ ПРОГРАМЧЛАЛЫН БИЕ ДААЛТ • 2026 оны 11 сарын 11</p><h1>Frame киноны үнэлгээний веб системийн тайлан</h1><p>Судалгаа, дизайн, Django хэрэгжүүлэлт ба кодын тайлбар</p><p>Оюутны нэр, код: ____________________<br>Бүлэг: ____________________<br>Багш: ____________________</p><button class="print" onclick="window.print()">Хэвлэх эсвэл PDF хадгалах</button><h2>Агуулга</h2><ol>"""
        + toc
        + "</ol>"
        + "".join(content)
        + "</main></html>"
    )
    (OUT / "Frame_Report_MN.html").write_text(html, encoding="utf-8")


def render_pdf():
    sys.path.insert(0, str(ROOT / ".build-deps"))
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        PageBreak,
        Preformatted,
    )
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4

    fonts = Path("C:/Windows/Fonts")
    pdfmetrics.registerFont(TTFont("Report", str(fonts / "arial.ttf")))
    pdfmetrics.registerFont(TTFont("ReportBold", str(fonts / "arialbd.ttf")))
    pdfmetrics.registerFont(TTFont("Code", str(fonts / "consola.ttf")))
    pdfmetrics.registerFontFamily(
        "Report",
        normal="Report",
        bold="ReportBold",
        italic="Report",
        boldItalic="ReportBold",
    )
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="BodyMN", fontName="Report", fontSize=10, leading=15, spaceAfter=12
        )
    )
    styles.add(
        ParagraphStyle(
            name="TitleMN",
            fontName="ReportBold",
            fontSize=28,
            leading=36,
            spaceAfter=24,
            textColor=colors.black,
        )
    )
    styles.add(
        ParagraphStyle(
            name="HeadingMN",
            fontName="ReportBold",
            fontSize=18,
            leading=25,
            spaceAfter=18,
            keepWithNext=True,
            textColor=colors.black,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CodeMN",
            fontName="Code",
            fontSize=7.4,
            leading=10,
            leftIndent=7,
            rightIndent=7,
            backColor=colors.HexColor("#f4f4f4"),
            spaceAfter=15,
        )
    )
    story = [
        Spacer(1, 70),
        Paragraph("Frame киноны үнэлгээний веб системийн тайлан", styles["TitleMN"]),
        Paragraph(
            "Веб програмчлалын бие даалт<br/>Судалгаа, дизайн, Django хэрэгжүүлэлт ба кодын тайлбар",
            styles["BodyMN"],
        ),
        Spacer(1, 40),
        Paragraph(
            "Оюутны нэр, код: ____________________<br/>Бүлэг: ____________________<br/>Багш: ____________________<br/>Огноо: 2026 оны 11 сарын 11",
            styles["BodyMN"],
        ),
        PageBreak(),
        Paragraph("Агуулга", styles["HeadingMN"]),
    ]
    for s in SECTIONS:
        story.append(Paragraph(escape(s["title"]), styles["BodyMN"]))
    for s in SECTIONS:
        story.extend([PageBreak(), Paragraph(escape(s["title"]), styles["HeadingMN"])])
        for p in s["paragraphs"]:
            story.append(Paragraph(escape(p), styles["BodyMN"]))
        if s["code"]:
            story.append(Paragraph("Кодын эх: " + escape(s["file"]), styles["BodyMN"]))
            lines = []
            for line in s["code"].splitlines():
                lines.extend(
                    textwrap.wrap(
                        line, width=96, replace_whitespace=False, drop_whitespace=False
                    )
                    or [""]
                )
            story.append(Preformatted("\n".join(lines), styles["CodeMN"]))

    def footer(canvas, doc):
        canvas.setFont("Report", 8)
        canvas.setFillColor(colors.HexColor("#666666"))
        canvas.drawString(48, 28, "Frame | Веб програмчлалын бие даалт")
        canvas.drawRightString(A4[0] - 48, 28, str(doc.page))

    doc = SimpleDocTemplate(
        str(OUT / "Frame_Report_MN.pdf"),
        pagesize=A4,
        rightMargin=48,
        leftMargin=48,
        topMargin=44,
        bottomMargin=44,
        title="Frame киноны үнэлгээний веб систем",
        author="",
    )
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    import fitz

    qa = OUT / "qa"
    qa.mkdir(exist_ok=True)
    pdf = fitz.open(OUT / "Frame_Report_MN.pdf")
    for i, page in enumerate(pdf):
        page.get_pixmap(matrix=fitz.Matrix(1.3, 1.3)).save(qa / f"report-{i+1:02}.png")
    from PIL import Image, ImageOps, ImageDraw

    for batch in range(0, len(pdf), 6):
        thumbs = []
        for i in range(batch, min(batch + 6, len(pdf))):
            im = Image.open(qa / f"report-{i+1:02}.png").convert("RGB")
            im.thumbnail((430, 608))
            tile = Image.new("RGB", (450, 645), "#ddd")
            tile.paste(im, ((450 - im.width) // 2, 20))
            ImageDraw.Draw(tile).text((12, 625), f"Page {i+1}", fill="black")
            thumbs.append(tile)
        sheet = Image.new("RGB", (1350, 1290), "#ddd")
        for k, im in enumerate(thumbs):
            sheet.paste(im, ((k % 3) * 450, (k // 3) * 645))
        sheet.save(qa / f"contact-{batch//6+1}.png")
    print(f"PDF report: {len(pdf)} pages, rendered for QA")


PAGES = [
    ("home", "Discover"),
    ("browse", "Browse films"),
    ("detail", "Movie detail"),
    ("review-picker", "Choose a film"),
    ("review-form", "Write a review"),
    ("profile", "My watchlist"),
    ("login", "Sign in"),
    ("register", "Join Frame"),
    ("pages", "Pages guide"),
]


def make_design():
    # Each export consists of editable vector shapes/text and a semantic group name.
    for mode, width in [("desktop", 1440), ("mobile", 390)]:
        mobile = mode == "mobile"
        margin = 24 if mobile else 72
        gap = 16 if mobile else 24
        columns = 2 if mobile else 6
        cw = (width - 2 * margin - gap * (columns - 1)) / columns
        for key, title in PAGES:
            height = 2300 if mobile else 1700
            parts = [
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}"><title>Frame {escape(title)} {mode}</title><rect width="100%" height="100%" fill="#121212"/>'
            ]

            def rect(x, y, w, h, fill="#1e1e1e", r=6):
                parts.append(
                    f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>'
                )

            def txt(x, y, text, size=16, color="#f5f5f5", weight=400):
                parts.append(
                    f'<text x="{x}" y="{y}" fill="{color}" font-family="Arial, sans-serif" font-size="{size}" font-weight="{weight}">{escape(str(text))}</text>'
                )

            def lines(x, y, text, max_chars, size=16, color="#a0a0a0", leading=26):
                wrapped = textwrap.wrap(text, max_chars)
                for j, line in enumerate(wrapped):
                    txt(x, y + j * leading, line, size, color)
                return y + len(wrapped) * leading

            def button(x, y, label, primary=True, w=210):
                rect(x, y, w, 48, "#f5c518" if primary else "#303030", 4)
                txt(x + 16, y + 30, label, 13, "#121212" if primary else "#f5f5f5", 700)

            def field(x, y, label, w, value=""):
                txt(x, y, label, 13)
                rect(x, y + 12, w, 48, "#161616", 4)
                txt(x + 14, y + 42, value or "Enter " + label.lower(), 13, "#a0a0a0")

            def cards(y, count=6):
                names = [
                    "Interstellar",
                    "Dune: Part Two",
                    "The Batman",
                    "Everything Everywhere",
                    "Past Lives",
                    "Across the Spider-Verse",
                ]
                for j in range(count):
                    x = margin + (j % columns) * (cw + gap)
                    yy = y + (j // columns) * (cw * 1.5 + 82)
                    parts.append(f'<g id="Movie-card-{j+1}">')
                    rect(
                        x,
                        yy,
                        cw,
                        cw * 1.5,
                        [
                            "#343b3f",
                            "#5b4931",
                            "#242e35",
                            "#4b2932",
                            "#304b43",
                            "#3b2c55",
                        ][j % 6],
                    )
                    txt(
                        x + 12,
                        yy + 28,
                        "★ " + ["8.7", "8.5", "7.8", "7.8", "7.9", "8.6"][j % 6],
                        13,
                        "#f5c518",
                        700,
                    )
                    lines(
                        x + 12,
                        yy + cw * 0.8,
                        names[j % 6],
                        max(9, int(cw / 10)),
                        18,
                        "#f5f5f5",
                        24,
                    )
                    lines(
                        x,
                        yy + cw * 1.5 + 25,
                        names[j % 6],
                        max(15, int(cw / 8)),
                        14,
                        "#f5f5f5",
                        20,
                    )
                    txt(x, yy + cw * 1.5 + 65, "2024 · Drama", 11, "#a0a0a0")
                    parts.append("</g>")
                return y + ((count + columns - 1) // columns) * (cw * 1.5 + 82)

            rect(0, 0, width, 80, "#161616", 0)
            txt(margin, 49, "FRAME.", 24, "#f5c518", 700)
            if mobile:
                txt(width - 48, 48, "☰", 24)
            else:
                txt(
                    330,
                    46,
                    "Discover     Browse films     Film spotlight     Write a review     My watchlist     Pages     Sign in",
                    14,
                )
            y = 140
            txt(margin, y, "THE FRAME COLLECTION", 11, "#f5c518", 700)
            if key == "home":
                rect(margin, 180, width - 2 * margin, 380, "#252d31")
                txt(margin + 22, 230, "IN THE SPOTLIGHT", 11, "#f5c518", 700)
                txt(
                    margin + 22,
                    310,
                    "Interstellar",
                    40 if mobile else 76,
                    "#f5f5f5",
                    700,
                )
                txt(
                    margin + 22,
                    350,
                    "★ 8.7 editorial   ·   2014   ·   169 min",
                    12,
                    "#f5c518",
                )
                lines(
                    margin + 22,
                    390,
                    "A journey beyond this galaxy, and a promise that reaches across space and time.",
                    32 if mobile else 70,
                    15,
                )
                button(margin + 22, 475, "Explore film ↗")
                txt(margin, 625, "Trending now.", 28, "#f5f5f5", 700)
                end = cards(660)
                txt(margin, end + 45, "Top rated", 28, "#f5f5f5", 700)
            elif key == "browse":
                y = lines(
                    margin,
                    205,
                    "The film collection.",
                    16 if mobile else 60,
                    40,
                    "#f5f5f5",
                    48,
                )
                field(
                    margin,
                    y + 35,
                    "Search films",
                    width - 2 * margin,
                    "Title, director, or cast…",
                )
                button(margin, y + 125, "All genres", False, 150)
                txt(margin, y + 220, "9 films found", 13, "#a0a0a0")
                cards(y + 250)
            elif key == "detail":
                px = margin
                py = 190
                pw = 160 if mobile else 280
                rect(px, py, pw, pw * 1.5, "#343b3f")
                txt(px + 15, py + 80, "INTERSTELLAR", 16, "#f5f5f5", 700)
                x = margin if mobile else margin + 340
                y = py + pw * 1.5 + 55 if mobile else 225
                txt(x, y, "Interstellar", 40 if mobile else 64, "#f5f5f5", 700)
                txt(x, y + 44, "2014 · 169 min · ★ 8.7 editorial", 13, "#f5c518")
                y = (
                    lines(
                        x,
                        y + 100,
                        "A team of explorers travels beyond this galaxy to discover whether mankind has a future among the stars.",
                        35 if mobile else 80,
                        16,
                    )
                    + 20
                )
                txt(x, y, "Directed by Christopher Nolan", 14)
                y = (
                    lines(
                        x,
                        y + 40,
                        "Starring Matthew McConaughey, Anne Hathaway, Jessica Chastain",
                        35 if mobile else 75,
                        14,
                    )
                    + 25
                )
                button(x, y, "Write a review ↗")
                button(x, y + 65, "+ Add to watchlist", False)
                y += 180
                txt(margin, y, "Community reviews", 28, "#f5f5f5", 700)
                rect(margin, y + 30, width - 2 * margin, 180)
                txt(margin + 20, y + 75, "Community score  — / 10", 22, "#f5c518")
                txt(
                    margin + 20,
                    y + 120,
                    "No reviews yet. Share your perspective.",
                    12,
                    "#a0a0a0",
                )
            elif key == "review-picker":
                y = lines(
                    margin,
                    205,
                    "Every film starts a conversation.",
                    16 if mobile else 60,
                    40,
                    "#f5f5f5",
                    48,
                )
                field(
                    margin,
                    y + 35,
                    "Find the film you watched",
                    width - 2 * margin,
                    "Search by title…",
                )
                y += 160
                for j, name in enumerate(
                    ["Interstellar", "Dune: Part Two", "The Batman", "Past Lives"]
                ):
                    rect(margin, y, width - 2 * margin, 190)
                    rect(margin + 16, y + 20, 90, 135, "#343b3f")
                    txt(margin + 125, y + 45, "2014 · Drama", 11, "#f5c518")
                    lines(
                        margin + 125, y + 80, name, 18 if mobile else 70, 20, "#f5f5f5"
                    )
                    button(margin + 125, y + 120, "Review film ↗", False, 170)
                    y += 215
            elif key == "review-form":
                y = lines(
                    margin,
                    205,
                    "After the credits.",
                    16 if mobile else 60,
                    40,
                    "#f5f5f5",
                    48,
                )
                txt(margin, y + 30, "Your take on Interstellar (2014)", 15, "#a0a0a0")
                txt(margin, y + 90, "Your rating / 10", 16)
                for j in range(10):
                    cols = 5 if mobile else 10
                    bx = margin + (j % cols) * ((width - 2 * margin) / cols)
                    by = y + 115 + (j // cols) * 56
                    rect(
                        bx,
                        by,
                        (width - 2 * margin) / cols - 7,
                        44,
                        "#f5c518" if j < 8 else "#303030",
                    )
                    txt(
                        bx + 16,
                        by + 28,
                        j + 1,
                        14,
                        "#121212" if j < 8 else "#f5f5f5",
                        700,
                    )
                yy = y + 260 if mobile else y + 210
                txt(margin, yy, "Your review", 16)
                rect(margin, yy + 20, width - 2 * margin, 220, "#1e1e1e")
                lines(
                    margin + 16,
                    yy + 55,
                    "What stayed with you after the credits rolled?",
                    30 if mobile else 90,
                    14,
                )
                txt(margin, yy + 275, "Maximum 5,000 characters.", 12, "#a0a0a0")
                button(margin, yy + 305, "Publish review ↗")
            elif key == "profile":
                y = lines(
                    margin,
                    205,
                    "A collection that feels like you.",
                    16 if mobile else 50,
                    44,
                    "#f5f5f5",
                    54,
                )
                y = (
                    lines(
                        margin,
                        y + 28,
                        "Save the films you want to watch and revisit your own reviews in one place.",
                        35 if mobile else 80,
                        16,
                    )
                    + 30
                )
                button(margin, y, "Sign in to your watchlist ↗", True, 270)
                button(margin, y + 70, "Create an account", False, 270)
                y += 190
                rect(margin, y, width - 2 * margin, 260)
                for j, t in enumerate(
                    [
                        "01   Save films you want to watch",
                        "02   Find your past reviews",
                        "03   Revisit your ratings",
                    ]
                ):
                    txt(margin + 22, y + 65 + j * 65, t, 14, "#d4d4d4")
                txt(
                    margin,
                    y + 330,
                    "Signed-in state: personal watchlist + review history",
                    11,
                    "#a0a0a0",
                )
            elif key in ["login", "register"]:
                fw = width - 2 * margin if mobile else 460
                x = (width - fw) / 2
                rect(x - 16, 170, fw + 32, 820 if key == "register" else 600)
                y = lines(
                    x,
                    225,
                    "Back to the story." if key == "login" else "Start your story.",
                    15 if mobile else 24,
                    36,
                    "#f5f5f5",
                    45,
                )
                txt(x, y + 15, "Your next great film awaits.", 14, "#a0a0a0")
                y += 75
                fields = (
                    ["Username", "Password"]
                    if key == "login"
                    else ["Username", "Password", "Password confirmation"]
                )
                for label in fields:
                    field(x, y, label, fw)
                    y += 110
                if key == "register":
                    y = (
                        lines(
                            x,
                            y,
                            "Use a strong password with at least 8 characters.",
                            33 if mobile else 50,
                            12,
                        )
                        + 15
                    )
                button(
                    x,
                    y,
                    "Sign in ↗" if key == "login" else "Create account ↗",
                    True,
                    fw,
                )
                txt(
                    x,
                    y + 90,
                    (
                        "Create an account"
                        if key == "login"
                        else "Already a member? Sign in"
                    ),
                    13,
                    "#f5c518",
                )
            else:
                y = (
                    lines(
                        margin,
                        205,
                        "Your guide to Frame.",
                        16 if mobile else 50,
                        44,
                        "#f5f5f5",
                        54,
                    )
                    + 35
                )
                for j, (_, label) in enumerate(PAGES[:7]):
                    cols = 1 if mobile else 2
                    ww = (width - 2 * margin - gap * (cols - 1)) / cols
                    x = margin + (j % cols) * (ww + gap)
                    yy = y + (j // cols) * 160
                    rect(x, yy, ww, 140)
                    txt(x + 20, yy + 35, f"0{j+1} / EXPLORE", 11, "#f5c518")
                    txt(x + 20, yy + 90, label + " ↗", 24, "#f5f5f5", 700)
            rect(margin, height - 85, width - 2 * margin, 1, "#333333", 0)
            txt(
                margin,
                height - 42,
                "FRAME.    For the love of the frame.",
                12,
                "#a0a0a0",
            )
            parts.append("</svg>")
            (DESIGN / f"{key}-{mode}.svg").write_text("".join(parts), encoding="utf-8")
    tokens = {
        "colors": {
            "background": "#121212",
            "surface": "#1e1e1e",
            "text": "#f5f5f5",
            "muted": "#a0a0a0",
            "accent": "#f5c518",
        },
        "frames": {"desktop": 1440, "mobile": 390},
        "breakpoints": [700, 1100],
        "spacing": [8, 16, 24, 32, 40, 48, 64],
        "font": "system-ui",
        "posterRatio": "2:3",
    }
    (DESIGN / "tokens.json").write_text(json.dumps(tokens, indent=2), encoding="utf-8")
    nav = "".join(f'<button data-page="{key}">{label}</button>' for key, label in PAGES)
    proto = (
        """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Frame design prototype</title><style>body{margin:0;background:#090909;color:#f5f5f5;font:14px system-ui}header{padding:20px;background:#1e1e1e;position:sticky;top:0;z-index:2}nav{display:flex;flex-wrap:wrap;gap:8px;margin-top:15px}button,select{padding:10px;background:#303030;color:white;border:1px solid #555;border-radius:4px;cursor:pointer}button[aria-pressed=true]{background:#f5c518;color:#121212}main{display:grid;justify-items:center;padding:20px}img{max-width:100%;box-shadow:0 0 0 1px #444}p{color:#aaa}.flows{display:flex;gap:8px;flex-wrap:wrap;margin:15px 0}</style><header><strong>FRAME / DESIGN PROTOTYPE</strong><p>Editable SVG design reference. Import into Figma to create the native design file. This preview does not save reviews or accounts.</p><label>Viewport <select id="viewport"><option value="desktop">Desktop 1440</option><option value="mobile">Mobile 390</option></select></label><nav>"""
        + nav
        + """</nav></header><main><div class="flows"><button id="next">Continue main user flow ↗</button><a href="http://127.0.0.1:8000/pages/" style="color:#f5c518;padding:10px">Open working Django app ↗</a></div><img id="board" src="home-desktop.svg" alt="Frame home desktop design"></main><script>
let page='home';const pages=['home','browse','detail','review-picker','login','review-form','profile','register','pages'];function draw(){const mode=document.querySelector('#viewport').value;const img=document.querySelector('#board');img.src=page+'-'+mode+'.svg';img.alt='Frame '+page+' '+mode+' design';img.style.width=mode==='mobile'?'390px':'1440px';document.querySelectorAll('[data-page]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.page===page));}document.querySelectorAll('[data-page]').forEach(b=>b.onclick=()=>{page=b.dataset.page;draw();});document.querySelector('#viewport').onchange=draw;document.querySelector('#next').onclick=()=>{page=pages[(pages.indexOf(page)+1)%pages.length];draw();};draw();</script></html>"""
    )
    (DESIGN / "prototype.html").write_text(proto, encoding="utf-8")
    (DESIGN / "FIGMA_IMPORT_MN.md").write_text(
        """# Figma дизайныг дуусгах заавар

Энэ хавтас нь native .fig файл биш. 18 ширхэг засварлах боломжтой SVG дизайн (9 desktop, 9 mobile), token JSON ба локал prototype агуулна. Энэ нь кодтой тулгаж бэлтгэсэн дизайн reference; кодоос өмнө Figma-д батлагдсан гэж тайлагнахгүй.

1. Figma-д `Frame Movie Reviews` design file үүсгэ.
2. `01 Research`, `02 Design system`, `03 Desktop`, `04 Mobile`, `05 Prototype` pages үүсгэ.
3. Desktop SVG-үүдийг Desktop page рүү, Mobile SVG-үүдийг Mobile page рүү drag/drop хийнэ. Frame хэмжээг 1440 ба 390 pixel байлгана.
4. tokens.json-ы өнгөөр Figma local variables үүсгэ. Typography style: heading, body, caption.
5. Button, Movie card, Review card, Input, Rating picker, Navbar-ийг reusable component болго. Товчны default/hover/focus, input error, menu open, saved watchlist төлөвүүдийг variant болгон нэм.
6. Cards-д Auto layout, content container-д fill/fixed sizing ба constraints тохируул. Импортолсон SVG-д Auto layout автоматаар үүсэхгүй.
7. Prototype mode: Home Explore → Detail; Browse card → Detail; Detail Write review → Login (guest) эсвэл Review form; Review form Publish → Detail; Add to watchlist → signed-in Profile; Login → Profile; Join → Register; logo → Home. Overlay/mobile menu нээх, хаах холбоос нэм.
8. Profile guest ба signed-in states-ийг тусдаа frame болгож бодит Django дэлгэцтэй тулга. Review form error, empty search, saved watchlist states нэм.
9. Prototype flow starting point-ийг Home дээр тохируулж Present mode-д бүх холбоосыг турш.
10. Figma file болон prototype share link-ийг HANDOFF.md ба тайлангийн 6-р хэсэгт оруул. Зөвхөн багшдаа шаардлагатай хандалт өг; нийтэд нээлттэй болгох албагүй.

Figma file URL: ____________________
Prototype URL: ____________________

Бүх screen-д final implementation-ийг pixel түвшинд тулгаж, desktop/mobile screenshot нотолгоо нэм. SVG-д poster artwork-ийн оронд editable placeholder ашигласан; зөвшөөрөлтэй зургаар сольж болно.
""",
        encoding="utf-8",
    )


def package():
    archive = OUT / "Frame_Django_Submission.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        paths = []
        for directory, dirs, files in os.walk(ROOT):
            dirs[:] = [
                d
                for d in dirs
                if d
                not in {
                    ".git",
                    ".venv",
                    "__pycache__",
                    ".build-deps",
                    ".agents",
                    ".codex",
                    "qa",
                }
            ]
            paths.extend(Path(directory) / name for name in files)
        for path in paths:
            rel = path.relative_to(ROOT)
            if any(
                p
                in {
                    ".git",
                    ".venv",
                    "__pycache__",
                    ".build-deps",
                    ".agents",
                    ".codex",
                    "qa",
                }
                for p in rel.parts
            ):
                continue
            if path.suffix in {".pyc", ".zip"} or path.name in {"db.sqlite3", ".env"}:
                continue
            if rel.parts[0] == "scripts" and path.name == "update_navigation.py":
                continue
            z.write(path, Path("Frame") / rel)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for needed in [
            "manage.py",
            "movies/models.py",
            "templates/movies/pages.html",
            "artifacts/Frame_Report_MN.html",
            "artifacts/figma-kit/prototype.html",
        ]:
            assert "Frame/" + needed in z.namelist(), needed
        print(
            f"Archive verified: {len(z.namelist())} files; {archive.stat().st_size:,} bytes"
        )


if __name__ == "__main__":
    make_html_report()
    make_design()
    if "--pdf" in sys.argv:
        render_pdf()
    if "--zip" in sys.argv:
        package()
