"""Build the student report and a curated, reproducible teacher submission ZIP."""

from pathlib import Path
from html import escape
import ast
import json
import sys
import textwrap
import zipfile

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "artifacts"
FIGMA = "https://www.figma.com/design/FT4aMWFnRsAyiN4wMuvUwM/CineScope?node-id=35-9793"
AUTHOR = "E. Khatanbold"
STUDENT = "B241960012"
COURSE = "Веб ба хиймэл оюун ухаан"


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def function(path, name):
    text = read(path)
    n = next(
        n
        for n in ast.walk(ast.parse(text))
        if isinstance(n, ast.FunctionDef) and n.name == name
    )
    start = min([n.lineno] + [d.lineno for d in n.decorator_list])
    return "\n".join(text.splitlines()[start - 1 : n.end_lineno])


def rule(selector):
    text = read("static/css/style.css")
    start = text.index(selector)
    return text[start : text.index("}", start) + 1]


S = []


def add(title, paragraphs, code="", file="", table=None):
    S.append(dict(title=title, p=paragraphs, code=code, file=file, table=table))


add(
    "1 Сэдэв сонгосон үндэслэл ба зорилго",
    [
        "Энэ бие даалтаар киноны мэдээлэл үзэх, үнэлгээ өгөх, сэтгэгдэл бичих боломжтой веб системийг сонголоо. Үзэх кино хайх үед зөвхөн нэр, зураг харахаас гадна агуулга, найруулагч, жүжигчид, бусдын сэтгэгдлийг нэг дор унших хэрэгцээ байдаг. Мөн сонирхсон киногоо дараа үзэхээр хадгалж болох нь энэ төрлийн сайтын хэрэгтэй боломж гэж үзсэн.",
        "Төслийн веб дээрх нэр нь Frame. Figma дахь дизайны файлыг CineScope нэрээр хадгалсан. Хоёр нэр нь энэ тайланд тайлбарлаж буй нэг төслийн код болон дизайны материалыг заана.",
        "Ажлын зорилго нь HTML, CSS, JavaScript-ээр хийсэн загварыг Django төсөлд нэгтгэж, кино хайх, мэдээлэл унших, хэрэглэгч бүртгэх, сэтгэгдэл хадгалах, хувийн жагсаалт үүсгэх үйлдлүүдтэй болгох юм. Үүний зэрэгцээ flexbox, grid, responsive зохиомж болон Django-ийн MVT бүтцийг бодит хуудсууд дээр ашигласан.",
        "Тайланд эхлээд IMDb болон TMDb-ийн ямар боломжийг судалж, юуг өөрийн төсөлд сонгосноо тайлбарлав. Дараагийн хэсгүүдэд хуудасны бүтэц, өгөгдлийн загвар, frontend болон backend кодын гол шийдлүүдийг жишээгээр үзүүлсэн.",
    ],
)
add(
    "2 IMDb болон TMDb сайтын судалгаа",
    [
        "IMDb нь киноны мэдээлэл, хэрэглэгчийн үнэлгээ болон хувийн үзэх жагсаалттай холбоотой боломжуудаараа энэ сэдэвт тохирсон жишээ юм. Судалгаанд Watchlist FAQ, үнэлгээ өгөх заавар, Profile-ийн тайлбарыг ашиглав. Албан ёсны зааварт киноны дэлгэрэнгүй хуудаснаас үзэх жагсаалтдаа нэмэх, 1–10 оноогоор үнэлэх үйлдлийг тайлбарласан байна. [1–3]",
        "TMDb буюу The Movie Database-ийг кино олох арга талаас нь харьцууллаа. Finding Data баримт бичигт текст бичиж хайх search, тодорхой нөхцөлөөр кино олох discover хоёрыг ялгасан байдаг. Discover Movie нь олон төрлийн шүүлтүүртэй. Миний төслийн хэмжээ жижиг учраас үүнээс текстэн хайлт болон киноны төрөл сонгох хэсгийг хэрэгжүүлэхээр сонгосон. [4–5]",
        "Хоёр сайтыг судлахдаа бүх боломжийг нь хуулж оруулахыг зорьсонгүй. IMDb-ээс хэрэглэгчийн өөрийн жагсаалт, үнэлгээ гэсэн санаа; TMDb-ээс кино хайх болон нөхцөлөөр шүүх гэсэн санаа илүү хэрэгтэй байв. Дараах хүснэгтэд эдгээрийг төслийн зорилготой холбон харьцууллаа.",
        "Энэ харьцуулалт нь албан ёсны тусламж, боломжийн тайлбарт тулгуурласан. Хэрэглэгчийн ярилцлага, ачааллын хэмжилт, хоёр сайтын бүх дэлгэцийн тусгай туршилт хийгээгүй.",
    ],
    table=[
        ["Харьцуулах зүйл", "IMDb", "TMDb", "Frame-д сонгосон шийдэл"],
        [
            "Гол анхаарах боломж",
            "Үнэлгээ, үзэх жагсаалт, хэрэглэгчийн үйлдэл [1–3]",
            "Кино хайх, нөхцөлөөр олох [4–5]",
            "Мэдээлэл уншаад хадгалах эсвэл review бичих богино урсгал",
        ],
        [
            "Хувийн жагсаалт",
            "Үзэхийг хүссэн бүтээлээ Watchlist-д хадгална [1]",
            "Энэ судалгаанд account жагсаалтыг харьцуулаагүй",
            "Movie detail дээр нэмэх/хасах, Profile дээр харах",
        ],
        [
            "Үнэлгээ",
            "Бүртгэлтэй хэрэглэгч 1–10 оноо өгнө [2]",
            "Энэ судалгаанд үнэлгээний алгоритмыг харьцуулаагүй",
            "1–10 radio rating ба өөрийн review-г засах",
        ],
        [
            "Кино олох",
            "Кино олох, жагсаалтдаа нэмэх үйлдэл [1]",
            "Search ба discover ялгаатай [4]",
            "q хайлт, genre шүүлтүүр",
        ],
        [
            "Төслийн цар хүрээ",
            "Эх сурвалжийн бүх боломжийг хэрэгжүүлээгүй",
            "Олон шүүлтүүрээс цөөн сонголт авсан [5]",
            "9 demo кинотой, ойлгомжтой жижиг систем",
        ],
    ],
)
add(
    "3 Авсан санаа ба өөрийн төсөлд хийсэн өөрчлөлт",
    [
        "Судалгааны санаа төсөлд яг хаана орсныг дараах хүснэгтэд нэгтгэв. Энд эх сайтаас авсан боломжийг өөрийн нэмсэн интерфейсийн шийдвэртэй ялгаж бичсэн. Жишээлбэл, Watchlist гэсэн ойлголт нь IMDb-ийн жишээтэй холбоотой бол зочинд тусгай тайлбартай хуудас үзүүлэх нь Frame-ийн navigation-ийг ойлгомжтой болгох нэмэлт шийдвэр юм.",
        "IMDb-ийн 1–10 үнэлгээний хэмжүүрийг ашигласан ч дундаж оноо бодох алгоритмыг нь хуулбарлаагүй. Frame-ийн community score нь тухайн киноны Review.rating утгуудын энгийн арифметик дундаж юм. Карт дээрх editorial score нь тусдаа жишээ өгөгдөл тул хоёр оноог дэлгэц дээр нэрээр нь ялгасан.",
        "Бараан өнгө, алтан accent, hero хэсэг, poster grid зэргийг Frame-ийн нийтлэг загвар болгон сонгосон. Эдгээрийг судалсан хоёр сайтын тодорхой дэлгэцээс яг хуулбарласан гэж үзээгүй. Харин киноны зураг, нэр, он, үнэлгээг хурдан уншихад тохирсон байрлалыг баримталсан.",
    ],
    table=[
        [
            "Санааны эх",
            "Авсан эсвэл нэмсэн санаа",
            "Frame дээрх хэрэгжүүлэлт",
            "Холбогдох файл",
        ],
        [
            "IMDb [1]",
            "Дараа үзэх кино хадгалах",
            "Add to watchlist; Profile-ийн хувийн жагсаалт",
            "movies/models.py; movies/views.py; templates/movies/detail.html; profile.html",
        ],
        [
            "IMDb [2]",
            "1–10 оноогоор үнэлэх",
            "Radio rating; server validation; review-тэй хамт хадгална",
            "movies/forms.py; models.py; templates/movies/review_form.html",
        ],
        [
            "IMDb [3]",
            "Хувийн үйлдлийн түүхийг нэг дор харах",
            "Profile дээр review history ба засах холбоос",
            "movies/views.py; templates/movies/profile.html",
        ],
        [
            "TMDb [4]",
            "Текстээр кино хайх",
            "Нэр, найруулагч, жүжигчдээр хайдаг q input",
            "movies/views.py — browse; templates/movies/browse.html",
        ],
        [
            "TMDb [4–5]",
            "Нөхцөлөөр кино олох",
            "Төрөл сонгох genre select; exact genre шалгалт",
            "movies/views.py — browse; models.py — genre_list",
        ],
        [
            "Өөрийн нэмэлт",
            "Бүх дэлгэцэд хүрэх замыг тодорхой болгох",
            "Pages guide, Film spotlight, Review picker",
            "templates/base.html; movies/urls.py; pages.html; review_picker.html",
        ],
        [
            "Өөрийн нэмэлт",
            "Оноог андуурахгүй харуулах",
            "Editorial/community гэсэн тусдаа label; rating breakdown",
            "templates/movies/detail.html; movies/views.py",
        ],
        [
            "Өөрийн нэмэлт",
            "Нэг review-г дараа нь шинэчлэх",
            "Ижил user/movie review-г instance-аар засварлана",
            "movies/views.py — write_review; movies/models.py",
        ],
    ],
)
add(
    "4 Хуудасны бүтэц ба дизайн",
    [
        "Веб нь есөн үндсэн дэлгэцтэй. Нүүр, киноны жагсаалт, киноны дэлгэрэнгүй, review form, хувийн хуудас, нэвтрэх, бүртгүүлэх нь эхний долоон дэлгэц юм. Нэмэлтээр review бичих киногоо сонгох Review picker, бүх хуудсын холбоосыг харуулах Pages guide бий. Нэг ижил detail template-ийг өөр киноны ID-аар нээснийг олон өөр дизайн гэж тоолоогүй.",
        "Хэрэглэгч нүүрээс кино сонгоод дэлгэрэнгүй мэдээлэл рүү орно. Тэндээс review бичихэд нэвтрэх шаардлагатай. Нэвтэрсний дараа сонгосон киноны form руу буцаж ордог. Watchlist холбоос нь зочинд ч харагдах бөгөөд хувийн өгөгдлийн оронд нэвтрэх тайлбар үзүүлнэ.",
        "Өнгөний системд #121212 фон, #1e1e1e гадаргуу, #f5f5f5 үндсэн текст, #a0a0a0 туслах текст, #f5c518 алтан өнгө ашигласан. Алтан өнгийг гол товч, үнэлгээ болон жижиг гарчигт хэрэглэж, бүх агуулгыг ижил хүчтэй тодруулахгүй байхаар шийдсэн.",
        "Figma холбоос: " + FIGMA,
        "Импортлох дизайны багц нь desktop 1440px өргөнтэй 10 frame агуулна. Үүнд есөн дэлгэцээс гадна нэвтэрсэн хэрэглэгчийн watchlist-ийн жишээ төлөв орсон. Жишээ account нь зөвхөн дизайны төлөв; database-д шинээр үүсгэсэн хэрэглэгч биш. Mobile SVG-үүдийг багцаас хассан боловч вебийн responsive CSS хэвээр ажиллана.",
        "Figma болон кодын загварыг шалгахдаа өнгө, card, navbar, товч, form-ын ижил байдлыг тулгах шаардлагатай. Импортын багцын байрлал нь template-д тулгуурлан бэлтгэсэн reference бөгөөд browser-ийн pixel бүрийн яг хуулбар биш. Components, Auto layout болон prototype-ийн эцсийн тохиргоог Figma файл дээр шалгана.",
    ],
    read("movies/urls.py"),
    "movies/urls.py",
    table=[
        ["Хуудас", "URL", "Зориулалт"],
        ["Home", "/", "Hero, trending, top rated, recent reviews"],
        ["Browse", "/movies/", "Кино хайх, төрөл сонгох"],
        ["Movie detail", "/movie/<pk>/", "Киноны мэдээлэл, үнэлгээ, review"],
        ["Review form", "/movie/<pk>/review/", "Оноо өгөх, сэтгэгдэл бичих/засах"],
        ["Profile", "/profile/", "Watchlist ба review history"],
        ["Login", "/accounts/login/", "Нэвтрэх"],
        ["Register", "/accounts/register/", "Шинэ хэрэглэгч бүртгэх"],
        ["Review picker", "/reviews/write/", "Review бичих кино сонгох"],
        ["Pages guide", "/pages/", "Бүх хуудсын холбоос"],
    ],
)
add(
    "5 Django MVT ба өгөгдлийн загвар",
    [
        "Backend-ийг Django-ийн MVT бүтцээр хийсэн. Model нь өгөгдлийн талбар, холбоог тодорхойлно. View нь хүсэлтийг авч шаардлагатай өгөгдлөө бэлтгэнэ. Template нь view-ээс ирсэн context-ийг HTML болгон харуулна. Жишээлбэл /movies/ хүсэлт movies/urls.py дахь browse view рүү очиж, гарсан киноны жагсаалтыг browse.html-д өгдөг.",
        "Movie model-д нэр, он, агуулга, үргэлжлэх хугацаа, төрөл, найруулагч, жүжигчид, poster/backdrop URL болон жишээ editorial score хадгалсан. genres ба cast-ийг энэ жижиг төсөлд таслалаар тусгаарласан текстээр хадгалдаг. genre_list, cast_list property нь тэдгээрийг template-д ашиглах жагсаалт болгоно.",
        "Review нь movie болон user руу ForeignKey холбоотой. Нэг кино олон review-тэй, нэг хэрэглэгч олон кинонд review бичиж болно. Харин нэг хэрэглэгч нэг кинонд хоёр давхар review үүсгэхгүй байхаар unique constraint тавьсан. Rating-д 1–10 validator болон database check constraint хоёул ашигласан.",
        "Watchlist нь user ба movie-ийг холбож, нэмсэн огноог хадгална. Энэ холбоонд мөн unique constraint бий. Эзэмшигч user нь бүртгэлд хадгалагддаг учраас Profile дээр зөвхөн request.user-ийн мэдээллийг шүүж харуулах боломжтой.",
    ],
    read("movies/models.py")[read("movies/models.py").index("class Review") :],
    "movies/models.py",
)
add(
    "6 HTML бүтэц ба template дахин ашиглах нь",
    [
        "base.html-д HTML5 document, UTF-8, viewport, header, nav, main, footer гэсэн ерөнхий бүтэц байрладаг. Бусад хуудас extends ашиглан энэ бүтцийг өвлөж, title болон content block-д өөрийн агуулгаа оруулна. Ингэснээр navbar эсвэл footer өөрчлөхөд хуудас бүрийн кодыг тусад нь засахгүй.",
        "Киноны картыг _card.html, review картыг _review.html гэсэн хэсгүүдэд салгасан. Home, Browse, Profile нь movie card-аа include-аар дахин ашигладаг. Жишээлбэл poster-ийн badge эсвэл гарчгийн хэв маягийг нэг удаа өөрчлөхөд ашигласан бүх хуудсанд ижил харагдана.",
        "url tag нь route-ийн нэрээр холбоос үүсгэдэг. static tag нь CSS, JavaScript файлын замыг гаргана. Зураг alt тайлбартай, form нь label-тай. Skip to content холбоос болон focus-visible style нь keyboard ашиглан үндсэн агуулгад хүрэхэд тусална.",
    ],
    "{% extends 'base.html' %}\n{% block title %}Browse films · Frame{% endblock %}\n{% block content %}\n  <div class=\"movie-grid\">\n    {% for movie in movies %}\n      {% include 'movies/_card.html' %}\n    {% empty %}\n      <p>No films match your search.</p>\n    {% endfor %}\n  </div>\n{% endblock %}",
    "templates/movies/browse.html — гол бүтцийг хураангуйлсан жишээ",
)
add(
    "7 CSS variables Flexbox ба Grid",
    [
        "Өнгөнүүдийг :root дотор CSS custom property болгон зарласан. Тухайлбал --accent-ийг button, rating болон eyebrow текстэд хэрэглэнэ. Өнгөний нэг утгыг өөрчлөхөд тухайн өнгө ашигласан элементүүд хамт шинэчлэгдэнэ. box-sizing:border-box нь padding, border-ийг элементийн нийт өргөнд багтаадаг.",
        "Flexbox-ийг нэг мөрийн байрлалд ашигласан. Navbar нь logo болон links гэсэн хоёр хэсгийг justify-content:space-between-ээр зайтай байрлуулна. .actions нь товчлууруудыг зэрэгцүүлэх бөгөөд flex-wrap:wrap тул багтахгүй бол дараагийн мөрт орно. Metadata болон footer-т мөн энэ зарчмыг хэрэглэсэн.",
        "Grid-ийг олон мөр, баганатай хэсэгт ашигласан. .movie-grid нь desktop дээр зургаан баганатай. minmax(0,1fr) нь баганын өргөнийг жигд хуваарилж, урт гарчиг card-ийг хэт сунгахаас сэргийлнэ. Detail-ийн poster ба тайлбар, review жагсаалт, page guide-ийн tiles мөн grid бүтэцтэй.",
        "Hero-ийн backdrop, shade нь давхарласан байрлалтай. Navbar-д position:sticky, top:0, z-index ашигласнаар scroll хийхэд дээр үлдэнэ. Hover/focus төлөвөөр холбоос, товчийг ялгаж өгсөн. Motion багасгах тохиргоотой хэрэглэгчид transition-ийг унтраах media query бий.",
    ],
    read("templates/base.html").split("<style>")[1].split("</style>")[0].strip()
    + "\n\n"
    + rule(".nav {")
    + "\n\n"
    + rule(".actions {")
    + "\n\n"
    + rule(".movie-grid {"),
    "templates/base.html; static/css/style.css",
)
add(
    "8 Responsive зохиомж",
    [
        "Responsive хэсгийг зөвхөн бүх зүйлийг жижигрүүлэх байдлаар хийгээгүй. Дэлгэц нарийсахад баганын тоо, агуулгын байрлал, navbar-ийн хэлбэр өөрчлөгдөнө. Өргөн нь 1100px-аас бага үед movie grid гурван багана, 700px-аас бага үед хоёр багана болно.",
        "Mobile дээр detail-ийн poster ба тайлбар нэг баганад орно. Review grid, Review picker, Pages guide мөн нэг баганатай болно. Navbar-ийн холбоосууд hamburger menu дотор байрлана. Review form-ын арван rating сонголт таван баганатай хоёр мөр болдог.",
        "shell нь width:min(1280px,90%) тул том дэлгэц дээр агуулга хэт сунахгүй, жижиг дэлгэц дээр хоёр талдаа зайтай үлдэнэ. Poster-д aspect-ratio:2/3 ба object-fit:cover хэрэглэсэн. Гарчгийн font-size-д clamp ашигласнаар өргөнтэй уялдуулан хэмжээ нь өөрчлөгдөнө.",
        "Кодод responsive дүрмүүд байгаа ч submit хийхийн өмнө өөрийн browser дээр 1440, 1024, 768, 390, 320px өргөнд харагдах байдлыг шалгах хэрэгтэй. Шалгах зүйл нь хэвтээ scrollbar, давхцсан текст, card-ийн өндөр, menu нээгдэх эсэх болон form-ын товч дарахад хүрэлцэх зай юм.",
    ],
    """/* Доорх нь style.css-ийн responsive дүрмүүдийн гол хэсэг. */
@media (max-width:1100px) {
  .movie-grid { grid-template-columns:repeat(3,minmax(0,1fr)); }
}
@media (max-width:700px) {
  .movie-grid { grid-template-columns:repeat(2,minmax(0,1fr)); }
  .detail-layout { grid-template-columns:1fr; }
  .review-grid { grid-template-columns:1fr; }
  .rating-picker { grid-template-columns:repeat(5,1fr); }
}
""",
    "static/css/style.css — responsive дүрмийн хураангуй",
)
add(
    "9 JavaScript ашигласан хэсгүүд",
    [
        "JavaScript-ийг mobile menu, ачаалсан картуудын quick filter, rating сонголтын өнгө болон зураг ачаалах алдааны fallback-д ашигласан. Гаднын frontend framework оруулаагүй. querySelector нь хэрэгтэй элементийг олж, addEventListener нь хэрэглэгчийн үйлдлийг сонсдог.",
        "Menu товч дарахад aria-expanded утга болон is-open class зэрэг өөрчлөгдөнө. CSS нь энэ class-аар холбоосуудыг харуулдаг. aria-expanded нь menu нээлттэй эсэхийг туслах технологид мэдэгдэх үүрэгтэй.",
        "Quick filter нь серверээс ирсэн картын data-title утгад тулгуурладаг. Иймээс энэ input нь database дахь бүх кинонд шинэ хайлт хийхгүй, дэлгэц дээр байгаа үр дүнг л шүүнэ. Үндсэн Search films form нь харин GET хүсэлтээр серверт хайлт хийдэг.",
        "Rating control нь radio input хэвээр тул form-д бодит утга илгээнэ. JavaScript нь сонгосон оноо хүртэл filled class өгч, онооны текстийг шинэчилдэг. Тухайн control байхгүй хуудсанд алдаа гарахгүй байхаар optional chaining ашигласан. Poster татагдахгүй бол error event-ийн үед title-тай fallback элементээр солино.",
    ],
    read("static/js/app.js"),
    "static/js/app.js",
)
add(
    "10 Кино хайлт ба төрөл шүүх үйлдэл",
    [
        "Browse view нь q болон genre утгыг request.GET-ээс авдаг. q байвал title, director, cast талбарт icontains хайлт хийнэ. Q объектуудыг OR нөхцөлөөр нэгтгэсэн тул гурван талбарын аль нэг нь таарвал кино үр дүнд орно.",
        "Жишээлбэл q=Nolan гэж хайвал нэрэндээ Nolan агуулаагүй ч найруулагчийн талбарт нь таарсан кино гарч болно. Genre сонгосон бол genre_list дотор яг тухайн төрөл байгаа эсэхээр шүүнэ. Текст ба genre хоёул байвал хоёр нөхцөлийг хамтад нь хэрэглэнэ.",
        "Form GET method-той учраас хайлтын утга URL-д харагдана. Тэр URL-ийг дахин нээхэд ижил нөхцөлөөр хайлт хийнэ. query, selected_genre-г context-д буцааж өгснөөр input/select өмнөх утгаа хадгална. Үр дүнгүй үед тайлбартай empty state үзүүлдэг.",
        "genres-ийг одоогоор таслалаар тусгаарласан текстээр хадгалж байгаа тул төрөл шүүх хэсэг жижиг өгөгдөлд тохирсон. Киноны тоо ихэсвэл Genre гэсэн тусдаа model ба ManyToMany холбоо болгож өөрчлөх нь илүү зөв шийдэл болно.",
    ],
    function("movies/views.py", "browse"),
    "movies/views.py — browse",
)
add(
    "11 Review form ба оноо бодох нь",
    [
        "ReviewForm нь ModelForm тул model-ийн validation-тай холбогдоно. Rating нь 1–10 сонголттой TypedChoiceField. coerce=int нь form-оос ирсэн string утгыг integer болгодог. Text талбар 5000 тэмдэгт хүртэл урттай; хязгаарлалтыг зөвхөн browser-т найдаагүй.",
        "write_review view нь тухайн user/movie review байгаа эсэхийг эхлээд хайдаг. Байвал instance болгон form-д өгөх тул хэрэглэгч өөрийн өмнөх сэтгэгдлээ засаж чадна. POST үед is_valid() амжилттай бол commit=False-ээр object авч, user болон movie-г серверийн талаас оноогоод хадгална.",
        "Хадгалсны дараа detail руу redirect хийдэг. Ингэснээр refresh хийхэд form-ын POST-ыг дахин илгээх эрсдэлийг бууруулна. Алдаатай form нь оруулсан утга, error message-тэйгээ буцаж харагдана.",
        "Community score нь Avg(reviews__rating), review count нь Count(reviews) annotation-аар гарна. Breakdown-ийн хувь нь тухайн онооны review count-ийг нийт review count-д хувааж 100-аар үржүүлсэн утга юм. Review байхгүй үед 0-д хуваахгүй, score-ийн оронд зураас үзүүлнэ. Editorial score нь энэ тооцоонд ордоггүй.",
    ],
    read("movies/forms.py")
    + "\n\n"
    + function("movies/views.py", "write_review")
    + "\n\n"
    + function("movies/views.py", "rated_movies"),
    "movies/forms.py; movies/views.py",
)
add(
    "12 Хэрэглэгчийн эрх ба watchlist",
    [
        "Бүртгэлд Django UserCreationForm, нэвтрэхэд LoginView ашигласан. UserCreationForm нь password confirmation болон тохируулсан password validator-уудыг ажиллуулна. Review бичих, watchlist өөрчлөх үйлдлүүд login_required хамгаалалттай.",
        "Watchlist товч POST хүсэлт илгээнэ. get_or_create нь тухайн user/movie entry байгааг шалгаж, шинээр үүсгэсэн бол хадгална. Өмнө нь байсан бол устгана. Profile нь request.user.watchlist, request.user.reviews гэсэн query ашигладаг тул бусдын хувийн жагсаалтыг дуудахгүй.",
        "State өөрчилдөг form-уудад csrf_token тавьсан. CSRF нь хэрэглэгчийн session ашиглан гаднын хуудаснаас хүсээгүй POST хийхээс хамгаалахад хэрэглэгдэнэ. Template-ийн autoescape нь review дотор HTML оруулсан ч шууд ажиллуулахгүй текстээр харуулдаг. Нэвтрэх эрх шалгах, CSRF, HTML escaping нь тус тусдаа зорилготой хамгаалалтууд юм.",
        "Өгөгдлийг request.POST-оос ирсэн user ID-аар эзэмшүүлэхгүй, request.user-оос оноодог. Database unique constraint нь нэг киног давхар watchlist-д нэмэхгүй. Logout болон watchlist toggle-ийг GET-ээр ажиллуулахгүй болгосон.",
    ],
    function("movies/views.py", "toggle_watchlist")
    + "\n\n"
    + function("movies/views.py", "profile"),
    "movies/views.py",
)
add(
    "13 Admin өгөгдлийн сан ба ажиллуулах заавар",
    [
        "Өгөгдлийн сангаар SQLite ашигласан. Django migration нь model-ийн бүтцийг database table болгон үүсгэнэ. migrations/0001_initial.py эх кодтой хамт байгаа учраас багш ZIP-ийг шинээр задлаад migrate ажиллуулахад table-ууд үүсэх боломжтой.",
        "Movie, Review, Watchlist model-уудыг admin.py-д бүртгэсэн. list_display нь жагсаалт дээр харагдах багана, search_fields нь хайх талбар, list_filter нь шүүх сонголтыг тодорхойлно. Admin хэрэгтэй бол createsuperuser командаар өөрийн account үүсгэнэ.",
        "seed_movies command нь есөн киноны жишээ өгөгдөл оруулдаг. update_or_create ашигладаг учраас дахин ажиллуулахад ижил нэр, онтой кино давхардахгүй. Хэрэглэгчийн review болон watchlist-ийг seed command устгахгүй. Киноны poster/backdrop нь гадаад URL тул веб дээр харуулахад интернет шаардлагатай.",
        "Доорх дарааллаар төслийг ажиллуулна. ZIP-д хувийн account агуулж болох db.sqlite3 болон .venv оруулаагүй. Database-ийг migrate, seed_movies командаар шинээр бүрдүүлнэ.",
    ],
    """python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_movies
python manage.py createsuperuser
python manage.py runserver
""",
    "PowerShell; admin тохиргоо нь movies/admin.py-д бий",
)
add(
    "14 Шалгалт ба үр дүн",
    [
        "Төсөл дээр python manage.py check, python manage.py test, python manage.py makemigrations --check --dry-run командууд амжилттай болсон. Зургаан автомат тест нь public хуудас, хайлт, registration, review create/update, буруу rating, watchlist тусгаарлалт, POST-only үйлдэл болон CSRF/escaping-ийг шалгадаг.",
        "Жишээлбэл 11 оноотой review илгээхэд хадгалахгүй, нэг кинонд review-ээ дахин илгээхэд шинэ мөр үүсгэхгүй засдаг эсэхийг тестээр шалгасан. Мөн өөр хэрэглэгчийн Profile дээр эхний хэрэглэгчийн watchlist харагдахгүй эсэхийг шалгасан.",
        "Архивыг тусдаа хавтаст задлаад migrate, seed_movies ажиллуулах шалгалт бий. Энэ нь зөвхөн хөгжүүлж байсан database-д найдаагүйг шалгахад хэрэгтэй. Гэхдээ автомат тест амжилттай болсон нь бүх browser, mobile хэмжээний харагдах байдлыг баталсан гэсэн үг биш.",
        "Илгээхийн өмнө өөрийн browser дээр desktop/mobile хэмжээгээр шалгаж screenshot-оо нэмж болно. Figma файлын prototype холбоос, text layer засварлах боломж болон товчны холбоосыг мөн Figma дотор туршиж баталгаажуулна. Figma export багцын mock тест нь бодит Figma дээрх гүйцэтгэлийг орлохгүй.",
    ],
    function(
        "movies/tests.py", "test_authenticated_review_create_update_and_validation"
    )
    + "\n\n"
    + function("movies/tests.py", "test_watchlist_is_post_only_and_private"),
    "movies/tests.py",
)
add(
    "15 Дүгнэлт ба сайжруулах боломж",
    [
        "Энэ ажлаар киноны загварыг зөвхөн статик HTML байлгахгүйгээр Django-ийн өгөгдөл, form болон хэрэглэгчийн session-тэй холбосон. Кино олох, дэлгэрэнгүй мэдээлэл унших, review бичих, үзэх жагсаалтдаа хадгалах гэсэн гол үйлдлүүд нэг урсгалд орсон.",
        "IMDb-ээс сонгосон watchlist, 1–10 үнэлгээ, хувийн түүхийн санаа болон TMDb-ээс сонгосон search/discover-ийн ялгааг жижиг төсөлд тохируулан хэрэгжүүлсэн. Өөрийн нэмэлтээр бүх хуудсын guide, review picker, зочинд зориулсан watchlist entry, онооны хоёр төрлийн label хийсэн. Ингэснээр боломжуудыг цэснээс олоход илүү ойлгомжтой болсон.",
        "Цаашид кино олшрох үед pagination, normalized Genre model нэмэх боломжтой. Мөн review moderation, зурагтай ажиллах илүү найдвартай хадгалалт, зөвшөөрөгдсөн API интеграцыг тусдаа ажлаар хийх шаардлагатай. Одоогийн төсөл нь localhost дээр ажиллуулах сургалтын хувилбар юм.",
        "Сэдэв баталгаажуулсан багш: ____________________. Баталгаажуулсан огноо: ____________________. Эдгээр мэдээллийг багштай тохирсон бодит мэдээллээр бөглөнө.",
    ],
)
REFS = [
    (
        "IMDb Watchlist FAQ",
        "https://help.imdb.com/article/imdb/track-movies-tv/watchlist-faq/G9PA556494DM8YBA",
    ),
    (
        "IMDb How do I submit my rating",
        "https://help.imdb.com/article/imdb/track-movies-tv/how-do-i-submit-my-rating-on-imdb/G9R8NF943K39DQDT",
    ),
    (
        "IMDb Your Profile FAQ",
        "https://help.imdb.com/article/imdb/general-information/faq-for-the-your-profile-feature/GJSRJTR7G24USEPC",
    ),
    ("TMDb Finding Data", "https://developer.themoviedb.org/docs/finding-data"),
    (
        "TMDb Discover Movie",
        "https://developer.themoviedb.org/reference/discover-movie",
    ),
]
add(
    "16 Ашигласан материал",
    [f"[{i+1}] {name}. {url}" for i, (name, url) in enumerate(REFS)]
    + [
        "Судалгааны эх сурвалжид хандсан огноо: 2026 оны 11 сарын 11.",
        "Өөрийн төслийн эх код: config/, movies/, templates/, static/. Кодын жишээ бүрийн доор тухайн файл болон тайлбарыг тэмдэглэсэн. Хураангуйлсан HTML/CSS жишээг тусгайлан нэрлэсэн.",
        "Figma дизайн файл CineScope: " + FIGMA,
    ],
)

# The page/route table already documents the URL structure; avoid repeating it.
S[3]["code"] = ""
# Show the relationship/constraint excerpt; the complete models are in the ZIP.
model_lines = S[4]["code"].splitlines()
excerpt = []
skip = False
for line in model_lines:
    if line.startswith("    def __str__"):
        skip = True
        continue
    if skip:
        if line and not line.startswith(" "):
            skip = False
        else:
            continue
    if any(
        value in line
        for value in ["created_at =", "updated_at =", "added_at =", "ordering ="]
    ):
        continue
    excerpt.append(line)
S[4]["code"] = "\n".join(excerpt).strip()
S[4][
    "file"
] = "movies/models.py — Review ба Watchlist-ийн холбоо болон constraint хэсэг"


def html_report():
    body = []
    for i, s in enumerate(S):
        t = ""
        if s["table"]:
            for j, row in enumerate(s["table"]):
                tag = "th" if j == 0 else "td"
                t += (
                    "<tr>"
                    + "".join(f"<{tag}>{escape(c)}</{tag}>" for c in row)
                    + "</tr>"
                )
            t = "<table>" + t + "</table>"
        code = (
            f'<p class="file">Кодын эх: {escape(s["file"])}</p><pre>{escape(s["code"])}</pre>'
            if s["code"]
            else ""
        )
        body.append(
            f'<section id="s{i}"><h2>{escape(s["title"])}</h2>'
            + "".join("<p>" + escape(p) + "</p>" for p in s["p"])
            + t
            + code
            + "</section>"
        )
    toc = (
        "<ol>"
        + "".join(
            f'<li><a href="#s{i}">{escape(s["title"])}</a></li>'
            for i, s in enumerate(S)
        )
        + "</ol>"
    )
    html = """<!doctype html><html lang="mn"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Frame бие даалтын тайлан</title><style>body{font:16px/1.8 Arial,sans-serif;background:#eee;color:#222;margin:0}main{max-width:960px;background:white;padding:56px;margin:auto}h1{font-size:34px;line-height:1.4}h2{font-size:24px;line-height:1.4;margin-top:50px}p{overflow-wrap:anywhere}table{border-collapse:collapse;width:100%;font-size:13px;margin:24px 0}td,th{padding:12px;border:1px solid #ccc;text-align:left;vertical-align:top;overflow-wrap:anywhere}th{background:#eee}pre{background:#f4f4f4;border:1px solid #ddd;padding:16px;white-space:pre-wrap;overflow-wrap:anywhere;font:12px/1.6 Consolas,monospace}.file{font-size:12px;color:#555}a{color:#765800}button{padding:10px 18px;background:#222;color:white;border:0;cursor:pointer}@page{size:A4;margin:18mm}@media print{body{background:white;font-size:10.5pt}main{padding:0}button{display:none}h2{break-before:page}thead{display:table-header-group}tr{break-inside:avoid}pre{font-size:8pt}}</style><main>"""
    html += (
        f'<p>{COURSE}</p><h1>Frame киноны үнэлгээний веб систем</h1><p>Бие даалтын тайлан</p><p>Гүйцэтгэсэн: {AUTHOR}<br>Оюутны код: {STUDENT}<br>Бүлэг: ____________________<br>Шалгасан багш: ____________________<br>Огноо: 2026 оны 11 сарын 11</p><p>Figma файл: <a href="{FIGMA}">CineScope</a></p><button onclick="window.print()">Хэвлэх эсвэл PDF хадгалах</button><h2>Агуулга</h2>'
        + toc
        + "".join(body)
        + "</main></html>"
    )
    (OUT / "Frame_Report_MN.html").write_text(html, encoding="utf-8")
    md = f"# Frame киноны үнэлгээний веб систем\n\n{COURSE}\n\nГүйцэтгэсэн: {AUTHOR}\n\nОюутны код: {STUDENT}\n\nБүлэг: ____________________\n\nШалгасан багш: ____________________\n\nFigma: {FIGMA}\n"
    for s in S:
        md += "\n## " + s["title"] + "\n\n" + "\n\n".join(s["p"]) + "\n"
        if s["table"]:
            rows = s["table"]
            md += (
                "\n|"
                + "|".join(rows[0])
                + "|\n|"
                + "|".join("---" for _ in rows[0])
                + "|\n"
            )
            md += "".join("|" + "|".join(row) + "|\n" for row in rows[1:])
        if s["code"]:
            md += "\nКодын эх: " + s["file"] + "\n\n```\n" + s["code"] + "\n```\n"
    (OUT / "Frame_Report_MN.md").write_text(md, encoding="utf-8")


def pdf_report():
    sys.path.insert(0, str(ROOT / ".build-deps"))
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        PageBreak,
        Preformatted,
        Table,
        TableStyle,
    )
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4

    for name, filename in [
        ("Body", "arial.ttf"),
        ("Bold", "arialbd.ttf"),
        ("Mono", "consola.ttf"),
    ]:
        pdfmetrics.registerFont(TTFont(name, "C:/Windows/Fonts/" + filename))
    body = ParagraphStyle(
        "Body", fontName="Body", fontSize=10.5, leading=16, spaceAfter=12
    )
    heading = ParagraphStyle(
        "Heading",
        fontName="Bold",
        fontSize=18,
        leading=25,
        spaceAfter=18,
        keepWithNext=True,
    )
    title = ParagraphStyle(
        "Title", fontName="Bold", fontSize=28, leading=37, spaceAfter=25
    )
    code = ParagraphStyle(
        "Code",
        fontName="Mono",
        fontSize=8.2,
        leading=11.5,
        leftIndent=8,
        rightIndent=8,
        backColor=colors.HexColor("#f5f5f5"),
        spaceAfter=16,
    )
    small = ParagraphStyle(
        "Small", fontName="Body", fontSize=8.5, leading=12, spaceAfter=4, wordWrap="CJK"
    )
    tablehead = ParagraphStyle("TableHead", parent=small, fontName="Bold")
    story = [
        Spacer(1, 55),
        Paragraph(COURSE, body),
        Spacer(1, 30),
        Paragraph("Frame киноны үнэлгээний веб систем", title),
        Paragraph("Бие даалтын тайлан", body),
        Spacer(1, 35),
        Paragraph(
            f"Гүйцэтгэсэн: {AUTHOR}<br/>Оюутны код: {STUDENT}<br/>Бүлэг: ____________________<br/>Шалгасан багш: ____________________<br/>Огноо: 2026 оны 11 сарын 11",
            body,
        ),
        Spacer(1, 18),
        Paragraph(
            f'Figma файл <link href="{FIGMA}" color="#000000">CineScope</link>', body
        ),
        PageBreak(),
        Paragraph("Агуулга", heading),
    ]
    for s in S:
        story.append(Paragraph(escape(s["title"]), body))
    for s in S:
        story.extend([PageBreak(), Paragraph(escape(s["title"]), heading)])
        for p in s["p"]:
            if p.endswith(FIGMA):
                p = (
                    escape(p[: -len(FIGMA)])
                    + f'<link href="{FIGMA}">CineScope дизайныг нээх</link>'
                )
            else:
                p = escape(p)
            story.append(Paragraph(p, body))
        if s["table"]:
            n = len(s["table"][0])
            widths = [85, 115, 140, 159] if n == 4 else [100, 145, 254]
            data = [
                [Paragraph(escape(c), tablehead if i == 0 else small) for c in row]
                for i, row in enumerate(s["table"])
            ]
            table = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
            table.setStyle(
                TableStyle(
                    [
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eaeaea")),
                        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
                        ("LEFTPADDING", (0, 0), (-1, -1), 7),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                        ("TOPPADDING", (0, 0), (-1, -1), 8),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                    ]
                )
            )
            story.extend([Spacer(1, 10), table, Spacer(1, 18)])
        if s["code"]:
            story.append(Paragraph("Кодын эх: " + escape(s["file"]), small))
            lines = []
            for line in s["code"].splitlines():
                lines.extend(
                    textwrap.wrap(
                        line, width=89, replace_whitespace=False, drop_whitespace=False
                    )
                    or [""]
                )
            story.append(Preformatted("\n".join(lines), code))

    def footer(canvas, doc):
        canvas.setFont("Body", 8)
        canvas.setFillColor(colors.HexColor("#666666"))
        canvas.drawString(48, 27, STUDENT + " | " + COURSE)
        canvas.drawRightString(A4[0] - 48, 27, str(doc.page))

    doc = SimpleDocTemplate(
        str(OUT / "Frame_Report_MN.pdf"),
        pagesize=A4,
        leftMargin=48,
        rightMargin=48,
        topMargin=44,
        bottomMargin=44,
        title="Frame киноны үнэлгээний веб систем",
        author=AUTHOR,
    )
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    import pymupdf
    from PIL import Image, ImageDraw

    qa = OUT / "qa/student-report"
    qa.mkdir(parents=True, exist_ok=True)
    pdf = pymupdf.open(OUT / "Frame_Report_MN.pdf")
    for i, page in enumerate(pdf):
        page.get_pixmap(matrix=pymupdf.Matrix(1.4, 1.4)).save(qa / f"page-{i+1:02}.png")
    for start in range(0, len(pdf), 6):
        sheet = Image.new("RGB", (1350, 1300), "#ddd")
        for j in range(start, min(start + 6, len(pdf))):
            im = Image.open(qa / f"page-{j+1:02}.png")
            im.thumbnail((430, 608))
            x = ((j - start) % 3) * 450
            y = ((j - start) // 3) * 650
            sheet.paste(im, (x + 10, y + 10))
            ImageDraw.Draw(sheet).text((x + 10, y + 625), f"Page {j+1}", fill="black")
        sheet.save(qa / f"contact-{start//6+1}.png")
    print("PDF pages:", len(pdf))


def package():
    design = ROOT / "artifacts/frame-figma/figma_export"
    linktext = f"Figma design file (CineScope)\n{FIGMA}\n\nStudent: {AUTHOR}\nID: {STUDENT}\nCourse: {COURSE}\n\nPrototype URL (add if shared separately): ____________________\n"
    quick = """# Frame төслийг ажиллуулах

Оюутан: E. Khatanbold — B241960012
Хичээл: Веб ба хиймэл оюун ухаан

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_movies
python manage.py runserver
```

http://127.0.0.1:8000/pages/ дээрээс бүх дэлгэцийг нээнэ. Admin хэрэгтэй бол `python manage.py createsuperuser` ажиллуулна. Database болон хувийн account архивт оруулаагүй.

design/figma_export/ нь 10 desktop SVG, offline Figma importer ба artwork-тай. design/FIGMA_LINKS.txt-д Figma холбоос байна. Веб нь static/css/style.css дотор responsive дүрмүүдтэй; mobile SVG байхгүй нь эдгээрийг устгасан гэсэн үг биш.
"""
    archive = OUT / "Frame_Django_Submission.zip"
    entries = []
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for directory in ["config", "movies", "templates", "static"]:
            for path in sorted((ROOT / directory).rglob("*")):
                if (
                    not path.is_file()
                    or "__pycache__" in path.parts
                    or path.suffix == ".pyc"
                ):
                    continue
                name = "Frame/" + path.relative_to(ROOT).as_posix()
                z.write(path, name)
                entries.append(name)
        for name in ["manage.py", "requirements.txt"]:
            z.write(ROOT / name, "Frame/" + name)
            entries.append("Frame/" + name)
        z.writestr("Frame/README_MN.md", quick)
        entries.append("Frame/README_MN.md")
        z.writestr("Frame/design/FIGMA_LINKS.txt", linktext)
        entries.append("Frame/design/FIGMA_LINKS.txt")
        for path in sorted(design.rglob("*")):
            if path.is_file():
                name = (
                    "Frame/design/figma_export/" + path.relative_to(design).as_posix()
                )
                z.write(path, name)
                entries.append(name)
        z.writestr("Frame/SUBMISSION_CONTENTS.txt", "\n".join(entries) + "\n")
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert not any(
            "reference-coffee" in n
            or "__pycache__" in n
            or n.endswith("db.sqlite3")
            or "-mobile.svg" in n
            for n in z.namelist()
        )
    (OUT / "SUBMISSION_FILES_MN.md").write_text(
        """# Багшид илгээх хоёр файл

1. Frame_Report_MN.pdf — тайлан.
2. Frame_Django_Submission.zip — Django төсөл ба desktop Figma export.

ZIP доторх бүтэц:

```
Frame/
  manage.py
  requirements.txt
  README_MN.md
  SUBMISSION_CONTENTS.txt
  config/          # settings, root urls, ASGI/WSGI
  movies/          # models, views, forms, urls, admin, tests
    migrations/    # database schema
    management/commands/seed_movies.py
  templates/       # base, movie pages, login/register
  static/css/      # responsive CSS
  static/js/       # vanilla JS
  design/
    FIGMA_LINKS.txt
    figma_export/  # 10 desktop SVG + JSON + images + importer
```

db.sqlite3, .venv, __pycache__, .build-deps, .git, reference-coffee, QA screenshots, хуучин архивууд ороогүй. Зөвхөн template HTML-үүдийг дангаар нь zip хийж болохгүй — Django ажиллахад config, views, models, migrations, static файлууд хамт хэрэгтэй.

Frame_Figma_Editable.zip-ийг тусдаа гурав дахь файл болгох шаардлагагүй: түүний задарсан экспортын агуулга submission ZIP-ийн design/ дотор орсон. Тайлангийн HTML/Markdown нь өөрөө засах хувилбар; PDF-ийг илгээхэд хангалттай. Багш Word шаардсан бол тусад нь зөвшилцөнө.

Илгээхийн өмнө тайлангийн бүлэг, багшийн нэр, сэдэв баталсан мэдээллийг бөглө. Figma файл багшийн account-аас нээгдэх эрхтэй эсэх, prototype-оо Present mode-д шалга. Баталгаажаагүй туршилтыг хийсэн мэт тайлагнахгүй.
""",
        encoding="utf-8",
    )
    print("Submission ZIP:", len(entries), "files,", archive.stat().st_size, "bytes")


if __name__ == "__main__":
    html_report()
    if "--pdf" in sys.argv:
        pdf_report()
    if "--zip" in sys.argv:
        package()
