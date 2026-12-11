# Frame киноны үнэлгээний веб систем

Веб ба хиймэл оюун ухаан

Гүйцэтгэсэн: E. Khatanbold

Оюутны код: B241960012

Бүлэг: ____________________

Шалгасан багш: ____________________

Figma: https://www.figma.com/design/FT4aMWFnRsAyiN4wMuvUwM/CineScope?node-id=35-9793

## 1 Сэдэв сонгосон үндэслэл ба зорилго

Энэ бие даалтаар киноны мэдээлэл үзэх, үнэлгээ өгөх, сэтгэгдэл бичих боломжтой веб системийг сонголоо. Үзэх кино хайх үед зөвхөн нэр, зураг харахаас гадна агуулга, найруулагч, жүжигчид, бусдын сэтгэгдлийг нэг дор унших хэрэгцээ байдаг. Мөн сонирхсон киногоо дараа үзэхээр хадгалж болох нь энэ төрлийн сайтын хэрэгтэй боломж гэж үзсэн.

Төслийн веб дээрх нэр нь Frame. Figma дахь дизайны файлыг CineScope нэрээр хадгалсан. Хоёр нэр нь энэ тайланд тайлбарлаж буй нэг төслийн код болон дизайны материалыг заана.

Ажлын зорилго нь HTML, CSS, JavaScript-ээр хийсэн загварыг Django төсөлд нэгтгэж, кино хайх, мэдээлэл унших, хэрэглэгч бүртгэх, сэтгэгдэл хадгалах, хувийн жагсаалт үүсгэх үйлдлүүдтэй болгох юм. Үүний зэрэгцээ flexbox, grid, responsive зохиомж болон Django-ийн MVT бүтцийг бодит хуудсууд дээр ашигласан.

Тайланд эхлээд IMDb болон TMDb-ийн ямар боломжийг судалж, юуг өөрийн төсөлд сонгосноо тайлбарлав. Дараагийн хэсгүүдэд хуудасны бүтэц, өгөгдлийн загвар, frontend болон backend кодын гол шийдлүүдийг жишээгээр үзүүлсэн.

## 2 IMDb болон TMDb сайтын судалгаа

IMDb нь киноны мэдээлэл, хэрэглэгчийн үнэлгээ болон хувийн үзэх жагсаалттай холбоотой боломжуудаараа энэ сэдэвт тохирсон жишээ юм. Судалгаанд Watchlist FAQ, үнэлгээ өгөх заавар, Profile-ийн тайлбарыг ашиглав. Албан ёсны зааварт киноны дэлгэрэнгүй хуудаснаас үзэх жагсаалтдаа нэмэх, 1–10 оноогоор үнэлэх үйлдлийг тайлбарласан байна. [1–3]

TMDb буюу The Movie Database-ийг кино олох арга талаас нь харьцууллаа. Finding Data баримт бичигт текст бичиж хайх search, тодорхой нөхцөлөөр кино олох discover хоёрыг ялгасан байдаг. Discover Movie нь олон төрлийн шүүлтүүртэй. Миний төслийн хэмжээ жижиг учраас үүнээс текстэн хайлт болон киноны төрөл сонгох хэсгийг хэрэгжүүлэхээр сонгосон. [4–5]

Хоёр сайтыг судлахдаа бүх боломжийг нь хуулж оруулахыг зорьсонгүй. IMDb-ээс хэрэглэгчийн өөрийн жагсаалт, үнэлгээ гэсэн санаа; TMDb-ээс кино хайх болон нөхцөлөөр шүүх гэсэн санаа илүү хэрэгтэй байв. Дараах хүснэгтэд эдгээрийг төслийн зорилготой холбон харьцууллаа.

Энэ харьцуулалт нь албан ёсны тусламж, боломжийн тайлбарт тулгуурласан. Хэрэглэгчийн ярилцлага, ачааллын хэмжилт, хоёр сайтын бүх дэлгэцийн тусгай туршилт хийгээгүй.

|Харьцуулах зүйл|IMDb|TMDb|Frame-д сонгосон шийдэл|
|---|---|---|---|
|Гол анхаарах боломж|Үнэлгээ, үзэх жагсаалт, хэрэглэгчийн үйлдэл [1–3]|Кино хайх, нөхцөлөөр олох [4–5]|Мэдээлэл уншаад хадгалах эсвэл review бичих богино урсгал|
|Хувийн жагсаалт|Үзэхийг хүссэн бүтээлээ Watchlist-д хадгална [1]|Энэ судалгаанд account жагсаалтыг харьцуулаагүй|Movie detail дээр нэмэх/хасах, Profile дээр харах|
|Үнэлгээ|Бүртгэлтэй хэрэглэгч 1–10 оноо өгнө [2]|Энэ судалгаанд үнэлгээний алгоритмыг харьцуулаагүй|1–10 radio rating ба өөрийн review-г засах|
|Кино олох|Кино олох, жагсаалтдаа нэмэх үйлдэл [1]|Search ба discover ялгаатай [4]|q хайлт, genre шүүлтүүр|
|Төслийн цар хүрээ|Эх сурвалжийн бүх боломжийг хэрэгжүүлээгүй|Олон шүүлтүүрээс цөөн сонголт авсан [5]|9 demo кинотой, ойлгомжтой жижиг систем|

## 3 Авсан санаа ба өөрийн төсөлд хийсэн өөрчлөлт

Судалгааны санаа төсөлд яг хаана орсныг дараах хүснэгтэд нэгтгэв. Энд эх сайтаас авсан боломжийг өөрийн нэмсэн интерфейсийн шийдвэртэй ялгаж бичсэн. Жишээлбэл, Watchlist гэсэн ойлголт нь IMDb-ийн жишээтэй холбоотой бол зочинд тусгай тайлбартай хуудас үзүүлэх нь Frame-ийн navigation-ийг ойлгомжтой болгох нэмэлт шийдвэр юм.

IMDb-ийн 1–10 үнэлгээний хэмжүүрийг ашигласан ч дундаж оноо бодох алгоритмыг нь хуулбарлаагүй. Frame-ийн community score нь тухайн киноны Review.rating утгуудын энгийн арифметик дундаж юм. Карт дээрх editorial score нь тусдаа жишээ өгөгдөл тул хоёр оноог дэлгэц дээр нэрээр нь ялгасан.

Бараан өнгө, алтан accent, hero хэсэг, poster grid зэргийг Frame-ийн нийтлэг загвар болгон сонгосон. Эдгээрийг судалсан хоёр сайтын тодорхой дэлгэцээс яг хуулбарласан гэж үзээгүй. Харин киноны зураг, нэр, он, үнэлгээг хурдан уншихад тохирсон байрлалыг баримталсан.

|Санааны эх|Авсан эсвэл нэмсэн санаа|Frame дээрх хэрэгжүүлэлт|Холбогдох файл|
|---|---|---|---|
|IMDb [1]|Дараа үзэх кино хадгалах|Add to watchlist; Profile-ийн хувийн жагсаалт|movies/models.py; movies/views.py; templates/movies/detail.html; profile.html|
|IMDb [2]|1–10 оноогоор үнэлэх|Radio rating; server validation; review-тэй хамт хадгална|movies/forms.py; models.py; templates/movies/review_form.html|
|IMDb [3]|Хувийн үйлдлийн түүхийг нэг дор харах|Profile дээр review history ба засах холбоос|movies/views.py; templates/movies/profile.html|
|TMDb [4]|Текстээр кино хайх|Нэр, найруулагч, жүжигчдээр хайдаг q input|movies/views.py — browse; templates/movies/browse.html|
|TMDb [4–5]|Нөхцөлөөр кино олох|Төрөл сонгох genre select; exact genre шалгалт|movies/views.py — browse; models.py — genre_list|
|Өөрийн нэмэлт|Бүх дэлгэцэд хүрэх замыг тодорхой болгох|Pages guide, Film spotlight, Review picker|templates/base.html; movies/urls.py; pages.html; review_picker.html|
|Өөрийн нэмэлт|Оноог андуурахгүй харуулах|Editorial/community гэсэн тусдаа label; rating breakdown|templates/movies/detail.html; movies/views.py|
|Өөрийн нэмэлт|Нэг review-г дараа нь шинэчлэх|Ижил user/movie review-г instance-аар засварлана|movies/views.py — write_review; movies/models.py|

## 4 Хуудасны бүтэц ба дизайн

Веб нь есөн үндсэн дэлгэцтэй. Нүүр, киноны жагсаалт, киноны дэлгэрэнгүй, review form, хувийн хуудас, нэвтрэх, бүртгүүлэх нь эхний долоон дэлгэц юм. Нэмэлтээр review бичих киногоо сонгох Review picker, бүх хуудсын холбоосыг харуулах Pages guide бий. Нэг ижил detail template-ийг өөр киноны ID-аар нээснийг олон өөр дизайн гэж тоолоогүй.

Хэрэглэгч нүүрээс кино сонгоод дэлгэрэнгүй мэдээлэл рүү орно. Тэндээс review бичихэд нэвтрэх шаардлагатай. Нэвтэрсний дараа сонгосон киноны form руу буцаж ордог. Watchlist холбоос нь зочинд ч харагдах бөгөөд хувийн өгөгдлийн оронд нэвтрэх тайлбар үзүүлнэ.

Өнгөний системд #121212 фон, #1e1e1e гадаргуу, #f5f5f5 үндсэн текст, #a0a0a0 туслах текст, #f5c518 алтан өнгө ашигласан. Алтан өнгийг гол товч, үнэлгээ болон жижиг гарчигт хэрэглэж, бүх агуулгыг ижил хүчтэй тодруулахгүй байхаар шийдсэн.

Figma холбоос: https://www.figma.com/design/FT4aMWFnRsAyiN4wMuvUwM/CineScope?node-id=35-9793

Импортлох дизайны багц нь desktop 1440px өргөнтэй 10 frame агуулна. Үүнд есөн дэлгэцээс гадна нэвтэрсэн хэрэглэгчийн watchlist-ийн жишээ төлөв орсон. Жишээ account нь зөвхөн дизайны төлөв; database-д шинээр үүсгэсэн хэрэглэгч биш. Mobile SVG-үүдийг багцаас хассан боловч вебийн responsive CSS хэвээр ажиллана.

Figma болон кодын загварыг шалгахдаа өнгө, card, navbar, товч, form-ын ижил байдлыг тулгах шаардлагатай. Импортын багцын байрлал нь template-д тулгуурлан бэлтгэсэн reference бөгөөд browser-ийн pixel бүрийн яг хуулбар биш. Components, Auto layout болон prototype-ийн эцсийн тохиргоог Figma файл дээр шалгана.

|Хуудас|URL|Зориулалт|
|---|---|---|
|Home|/|Hero, trending, top rated, recent reviews|
|Browse|/movies/|Кино хайх, төрөл сонгох|
|Movie detail|/movie/<pk>/|Киноны мэдээлэл, үнэлгээ, review|
|Review form|/movie/<pk>/review/|Оноо өгөх, сэтгэгдэл бичих/засах|
|Profile|/profile/|Watchlist ба review history|
|Login|/accounts/login/|Нэвтрэх|
|Register|/accounts/register/|Шинэ хэрэглэгч бүртгэх|
|Review picker|/reviews/write/|Review бичих кино сонгох|
|Pages guide|/pages/|Бүх хуудсын холбоос|

## 5 Django MVT ба өгөгдлийн загвар

Backend-ийг Django-ийн MVT бүтцээр хийсэн. Model нь өгөгдлийн талбар, холбоог тодорхойлно. View нь хүсэлтийг авч шаардлагатай өгөгдлөө бэлтгэнэ. Template нь view-ээс ирсэн context-ийг HTML болгон харуулна. Жишээлбэл /movies/ хүсэлт movies/urls.py дахь browse view рүү очиж, гарсан киноны жагсаалтыг browse.html-д өгдөг.

Movie model-д нэр, он, агуулга, үргэлжлэх хугацаа, төрөл, найруулагч, жүжигчид, poster/backdrop URL болон жишээ editorial score хадгалсан. genres ба cast-ийг энэ жижиг төсөлд таслалаар тусгаарласан текстээр хадгалдаг. genre_list, cast_list property нь тэдгээрийг template-д ашиглах жагсаалт болгоно.

Review нь movie болон user руу ForeignKey холбоотой. Нэг кино олон review-тэй, нэг хэрэглэгч олон кинонд review бичиж болно. Харин нэг хэрэглэгч нэг кинонд хоёр давхар review үүсгэхгүй байхаар unique constraint тавьсан. Rating-д 1–10 validator болон database check constraint хоёул ашигласан.

Watchlist нь user ба movie-ийг холбож, нэмсэн огноог хадгална. Энэ холбоонд мөн unique constraint бий. Эзэмшигч user нь бүртгэлд хадгалагддаг учраас Profile дээр зөвхөн request.user-ийн мэдээллийг шүүж харуулах боломжтой.

Кодын эх: movies/models.py — Review ба Watchlist-ийн холбоо болон constraint хэсэг

```
class Review(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reviews"
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)]
    )
    text = models.TextField(max_length=5000)
    MOOD_CHOICES = [
        ("positive", "Positive"),
        ("neutral", "Neutral"),
        ("negative", "Negative"),
    ]
    mood = models.CharField(
        max_length=10,
        choices=MOOD_CHOICES,
        default="neutral",
        help_text="Filled automatically by the AI sentiment analysis",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["movie", "user"], name="one_review_per_movie_user"
            ),
            models.CheckConstraint(
                condition=models.Q(rating__gte=1, rating__lte=10),
                name="review_rating_1_to_10",
            ),
        ]

    def save(self, *args, **kwargs):
        # AI module: detect the review's mood every time it is saved.
        from .ai import sentiment

        try:
            self.mood = sentiment(self.text)
        except Exception:
            self.mood = "neutral"
        super().save(*args, **kwargs)

class Watchlist(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="watchlist"
    )
    movie = models.ForeignKey(
        Movie, on_delete=models.CASCADE, related_name="watchlisted_by"
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "movie"], name="unique_watchlist_movie"
            )
        ]
```

## 6 HTML бүтэц ба template дахин ашиглах нь

base.html-д HTML5 document, UTF-8, viewport, header, nav, main, footer гэсэн ерөнхий бүтэц байрладаг. Бусад хуудас extends ашиглан энэ бүтцийг өвлөж, title болон content block-д өөрийн агуулгаа оруулна. Ингэснээр navbar эсвэл footer өөрчлөхөд хуудас бүрийн кодыг тусад нь засахгүй.

Киноны картыг _card.html, review картыг _review.html гэсэн хэсгүүдэд салгасан. Home, Browse, Profile нь movie card-аа include-аар дахин ашигладаг. Жишээлбэл poster-ийн badge эсвэл гарчгийн хэв маягийг нэг удаа өөрчлөхөд ашигласан бүх хуудсанд ижил харагдана.

url tag нь route-ийн нэрээр холбоос үүсгэдэг. static tag нь CSS, JavaScript файлын замыг гаргана. Зураг alt тайлбартай, form нь label-тай. Skip to content холбоос болон focus-visible style нь keyboard ашиглан үндсэн агуулгад хүрэхэд тусална.

Кодын эх: templates/movies/browse.html — гол бүтцийг хураангуйлсан жишээ

```
{% extends 'base.html' %}
{% block title %}Browse films · Frame{% endblock %}
{% block content %}
  <div class="movie-grid">
    {% for movie in movies %}
      {% include 'movies/_card.html' %}
    {% empty %}
      <p>No films match your search.</p>
    {% endfor %}
  </div>
{% endblock %}
```

## 7 CSS variables Flexbox ба Grid

Өнгөнүүдийг :root дотор CSS custom property болгон зарласан. Тухайлбал --accent-ийг button, rating болон eyebrow текстэд хэрэглэнэ. Өнгөний нэг утгыг өөрчлөхөд тухайн өнгө ашигласан элементүүд хамт шинэчлэгдэнэ. box-sizing:border-box нь padding, border-ийг элементийн нийт өргөнд багтаадаг.

Flexbox-ийг нэг мөрийн байрлалд ашигласан. Navbar нь logo болон links гэсэн хоёр хэсгийг justify-content:space-between-ээр зайтай байрлуулна. .actions нь товчлууруудыг зэрэгцүүлэх бөгөөд flex-wrap:wrap тул багтахгүй бол дараагийн мөрт орно. Metadata болон footer-т мөн энэ зарчмыг хэрэглэсэн.

Grid-ийг олон мөр, баганатай хэсэгт ашигласан. .movie-grid нь desktop дээр зургаан баганатай. minmax(0,1fr) нь баганын өргөнийг жигд хуваарилж, урт гарчиг card-ийг хэт сунгахаас сэргийлнэ. Detail-ийн poster ба тайлбар, review жагсаалт, page guide-ийн tiles мөн grid бүтэцтэй.

Hero-ийн backdrop, shade нь давхарласан байрлалтай. Navbar-д position:sticky, top:0, z-index ашигласнаар scroll хийхэд дээр үлдэнэ. Hover/focus төлөвөөр холбоос, товчийг ялгаж өгсөн. Motion багасгах тохиргоотой хэрэглэгчид transition-ийг унтраах media query бий.

Кодын эх: templates/base.html; static/css/style.css

```
:root {
            color-scheme: dark;
            --bg: #121212;
            --surface: #1e1e1e;
            --text: #f5f5f5;
            --muted: #a0a0a0;
            --accent: #f5c518;
            --line: #333;
        }

        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            background: var(--bg);
            color: var(--text);
            font-family: Inter, system-ui, sans-serif;
            line-height: 1.6;
        }

.nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 84px;
  gap: 24px;
}

.actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.movie-grid {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 22px;
}
```

## 8 Responsive зохиомж

Responsive хэсгийг зөвхөн бүх зүйлийг жижигрүүлэх байдлаар хийгээгүй. Дэлгэц нарийсахад баганын тоо, агуулгын байрлал, navbar-ийн хэлбэр өөрчлөгдөнө. Өргөн нь 1100px-аас бага үед movie grid гурван багана, 700px-аас бага үед хоёр багана болно.

Mobile дээр detail-ийн poster ба тайлбар нэг баганад орно. Review grid, Review picker, Pages guide мөн нэг баганатай болно. Navbar-ийн холбоосууд hamburger menu дотор байрлана. Review form-ын арван rating сонголт таван баганатай хоёр мөр болдог.

shell нь width:min(1280px,90%) тул том дэлгэц дээр агуулга хэт сунахгүй, жижиг дэлгэц дээр хоёр талдаа зайтай үлдэнэ. Poster-д aspect-ratio:2/3 ба object-fit:cover хэрэглэсэн. Гарчгийн font-size-д clamp ашигласнаар өргөнтэй уялдуулан хэмжээ нь өөрчлөгдөнө.

Кодод responsive дүрмүүд байгаа ч submit хийхийн өмнө өөрийн browser дээр 1440, 1024, 768, 390, 320px өргөнд харагдах байдлыг шалгах хэрэгтэй. Шалгах зүйл нь хэвтээ scrollbar, давхцсан текст, card-ийн өндөр, menu нээгдэх эсэх болон form-ын товч дарахад хүрэлцэх зай юм.

Кодын эх: static/css/style.css — responsive дүрмийн хураангуй

```
/* Доорх нь style.css-ийн responsive дүрмүүдийн гол хэсэг. */
@media (max-width:1100px) {
  .movie-grid { grid-template-columns:repeat(3,minmax(0,1fr)); }
}
@media (max-width:700px) {
  .movie-grid { grid-template-columns:repeat(2,minmax(0,1fr)); }
  .detail-layout { grid-template-columns:1fr; }
  .review-grid { grid-template-columns:1fr; }
  .rating-picker { grid-template-columns:repeat(5,1fr); }
}

```

## 9 JavaScript ашигласан хэсгүүд

JavaScript-ийг mobile menu, ачаалсан картуудын quick filter, rating сонголтын өнгө болон зураг ачаалах алдааны fallback-д ашигласан. Гаднын frontend framework оруулаагүй. querySelector нь хэрэгтэй элементийг олж, addEventListener нь хэрэглэгчийн үйлдлийг сонсдог.

Menu товч дарахад aria-expanded утга болон is-open class зэрэг өөрчлөгдөнө. CSS нь энэ class-аар холбоосуудыг харуулдаг. aria-expanded нь menu нээлттэй эсэхийг туслах технологид мэдэгдэх үүрэгтэй.

Quick filter нь серверээс ирсэн картын data-title утгад тулгуурладаг. Иймээс энэ input нь database дахь бүх кинонд шинэ хайлт хийхгүй, дэлгэц дээр байгаа үр дүнг л шүүнэ. Үндсэн Search films form нь харин GET хүсэлтээр серверт хайлт хийдэг.

Rating control нь radio input хэвээр тул form-д бодит утга илгээнэ. JavaScript нь сонгосон оноо хүртэл filled class өгч, онооны текстийг шинэчилдэг. Тухайн control байхгүй хуудсанд алдаа гарахгүй байхаар optional chaining ашигласан. Poster татагдахгүй бол error event-ийн үед title-тай fallback элементээр солино.

Кодын эх: static/js/app.js

```
const menuButton = document.querySelector('.menu-toggle');
menuButton?.addEventListener('click', () => {
  const expanded = menuButton.getAttribute('aria-expanded') === 'true';
  menuButton.setAttribute('aria-expanded', String(!expanded));
  document.querySelector('#nav-links').classList.toggle('is-open', !expanded);
});
document.querySelector('[data-card-search]')?.addEventListener('input', (event) => {
  const query = event.target.value.trim().toLocaleLowerCase();
  const cards = [...document.querySelectorAll('[data-title]')];
  cards.forEach(card => {
    card.hidden = !card.dataset.title.includes(query);
  });
  document.querySelector('[data-no-results]').hidden =
    cards.some(card => !card.hidden) || !cards.length;
});
document.querySelectorAll('.rating-picker input').forEach(input => {
  const update = () => {
    const selected = document.querySelector('.rating-picker input:checked');
    document.querySelectorAll('.rating-choice').forEach(label => {
      label.classList.toggle(
        'filled',
        selected && Number(label.querySelector('input').value) <= Number(selected.value)
      );
    });

    if (selected) {
      document.querySelector('[data-rating-output]').textContent =
        `Your rating: ${selected.value} / 10`;
    }
  };
  input.addEventListener('change', update);
  update();
});
document.querySelectorAll('img').forEach(img => {
  img.addEventListener('error', () => {
    const placeholder = document.createElement('div');
    placeholder.className = 'poster-placeholder';
    placeholder.textContent = img.alt.replace(/ poster$/, '');
    img.replaceWith(placeholder);
  });
});

```

## 10 Кино хайлт ба төрөл шүүх үйлдэл

Browse view нь q болон genre утгыг request.GET-ээс авдаг. q байвал title, director, cast талбарт icontains хайлт хийнэ. Q объектуудыг OR нөхцөлөөр нэгтгэсэн тул гурван талбарын аль нэг нь таарвал кино үр дүнд орно.

Жишээлбэл q=Nolan гэж хайвал нэрэндээ Nolan агуулаагүй ч найруулагчийн талбарт нь таарсан кино гарч болно. Genre сонгосон бол genre_list дотор яг тухайн төрөл байгаа эсэхээр шүүнэ. Текст ба genre хоёул байвал хоёр нөхцөлийг хамтад нь хэрэглэнэ.

Form GET method-той учраас хайлтын утга URL-д харагдана. Тэр URL-ийг дахин нээхэд ижил нөхцөлөөр хайлт хийнэ. query, selected_genre-г context-д буцааж өгснөөр input/select өмнөх утгаа хадгална. Үр дүнгүй үед тайлбартай empty state үзүүлдэг.

genres-ийг одоогоор таслалаар тусгаарласан текстээр хадгалж байгаа тул төрөл шүүх хэсэг жижиг өгөгдөлд тохирсон. Киноны тоо ихэсвэл Genre гэсэн тусдаа model ба ManyToMany холбоо болгож өөрчлөх нь илүү зөв шийдэл болно.

Кодын эх: movies/views.py — browse

```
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
```

## 11 Review form ба оноо бодох нь

ReviewForm нь ModelForm тул model-ийн validation-тай холбогдоно. Rating нь 1–10 сонголттой TypedChoiceField. coerce=int нь form-оос ирсэн string утгыг integer болгодог. Text талбар 5000 тэмдэгт хүртэл урттай; хязгаарлалтыг зөвхөн browser-т найдаагүй.

write_review view нь тухайн user/movie review байгаа эсэхийг эхлээд хайдаг. Байвал instance болгон form-д өгөх тул хэрэглэгч өөрийн өмнөх сэтгэгдлээ засаж чадна. POST үед is_valid() амжилттай бол commit=False-ээр object авч, user болон movie-г серверийн талаас оноогоод хадгална.

Хадгалсны дараа detail руу redirect хийдэг. Ингэснээр refresh хийхэд form-ын POST-ыг дахин илгээх эрсдэлийг бууруулна. Алдаатай form нь оруулсан утга, error message-тэйгээ буцаж харагдана.

Community score нь Avg(reviews__rating), review count нь Count(reviews) annotation-аар гарна. Breakdown-ийн хувь нь тухайн онооны review count-ийг нийт review count-д хувааж 100-аар үржүүлсэн утга юм. Review байхгүй үед 0-д хуваахгүй, score-ийн оронд зураас үзүүлнэ. Editorial score нь энэ тооцоонд ордоггүй.

Кодын эх: movies/forms.py; movies/views.py

```
from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):
    rating = forms.TypedChoiceField(
        coerce=int,
        choices=[(i, str(i)) for i in range(1, 11)],
        widget=forms.RadioSelect,
    )

    class Meta:
        model = Review
        fields = ["rating", "text"]
        widgets = {
            "text": forms.Textarea(
                attrs={
                    "rows": 7,
                    "placeholder": "What stayed with you after the credits rolled?",
                    "maxlength": 5000,
                }
            )
        }
        labels = {"text": "Your review"}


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

def rated_movies():
    return Movie.objects.annotate(
        user_rating=Avg("reviews__rating"), review_count=Count("reviews")
    )
```

## 12 Хэрэглэгчийн эрх ба watchlist

Бүртгэлд Django UserCreationForm, нэвтрэхэд LoginView ашигласан. UserCreationForm нь password confirmation болон тохируулсан password validator-уудыг ажиллуулна. Review бичих, watchlist өөрчлөх үйлдлүүд login_required хамгаалалттай.

Watchlist товч POST хүсэлт илгээнэ. get_or_create нь тухайн user/movie entry байгааг шалгаж, шинээр үүсгэсэн бол хадгална. Өмнө нь байсан бол устгана. Profile нь request.user.watchlist, request.user.reviews гэсэн query ашигладаг тул бусдын хувийн жагсаалтыг дуудахгүй.

State өөрчилдөг form-уудад csrf_token тавьсан. CSRF нь хэрэглэгчийн session ашиглан гаднын хуудаснаас хүсээгүй POST хийхээс хамгаалахад хэрэглэгдэнэ. Template-ийн autoescape нь review дотор HTML оруулсан ч шууд ажиллуулахгүй текстээр харуулдаг. Нэвтрэх эрх шалгах, CSRF, HTML escaping нь тус тусдаа зорилготой хамгаалалтууд юм.

Өгөгдлийг request.POST-оос ирсэн user ID-аар эзэмшүүлэхгүй, request.user-оос оноодог. Database unique constraint нь нэг киног давхар watchlist-д нэмэхгүй. Logout болон watchlist toggle-ийг GET-ээр ажиллуулахгүй болгосон.

Кодын эх: movies/views.py

```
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
```

## 13 Admin өгөгдлийн сан ба ажиллуулах заавар

Өгөгдлийн сангаар SQLite ашигласан. Django migration нь model-ийн бүтцийг database table болгон үүсгэнэ. migrations/0001_initial.py эх кодтой хамт байгаа учраас багш ZIP-ийг шинээр задлаад migrate ажиллуулахад table-ууд үүсэх боломжтой.

Movie, Review, Watchlist model-уудыг admin.py-д бүртгэсэн. list_display нь жагсаалт дээр харагдах багана, search_fields нь хайх талбар, list_filter нь шүүх сонголтыг тодорхойлно. Admin хэрэгтэй бол createsuperuser командаар өөрийн account үүсгэнэ.

seed_movies command нь есөн киноны жишээ өгөгдөл оруулдаг. update_or_create ашигладаг учраас дахин ажиллуулахад ижил нэр, онтой кино давхардахгүй. Хэрэглэгчийн review болон watchlist-ийг seed command устгахгүй. Киноны poster/backdrop нь гадаад URL тул веб дээр харуулахад интернет шаардлагатай.

Доорх дарааллаар төслийг ажиллуулна. ZIP-д хувийн account агуулж болох db.sqlite3 болон .venv оруулаагүй. Database-ийг migrate, seed_movies командаар шинээр бүрдүүлнэ.

Кодын эх: PowerShell; admin тохиргоо нь movies/admin.py-д бий

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_movies
python manage.py createsuperuser
python manage.py runserver

```

## 14 Шалгалт ба үр дүн

Төсөл дээр python manage.py check, python manage.py test, python manage.py makemigrations --check --dry-run командууд амжилттай болсон. Зургаан автомат тест нь public хуудас, хайлт, registration, review create/update, буруу rating, watchlist тусгаарлалт, POST-only үйлдэл болон CSRF/escaping-ийг шалгадаг.

Жишээлбэл 11 оноотой review илгээхэд хадгалахгүй, нэг кинонд review-ээ дахин илгээхэд шинэ мөр үүсгэхгүй засдаг эсэхийг тестээр шалгасан. Мөн өөр хэрэглэгчийн Profile дээр эхний хэрэглэгчийн watchlist харагдахгүй эсэхийг шалгасан.

Архивыг тусдаа хавтаст задлаад migrate, seed_movies ажиллуулах шалгалт бий. Энэ нь зөвхөн хөгжүүлж байсан database-д найдаагүйг шалгахад хэрэгтэй. Гэхдээ автомат тест амжилттай болсон нь бүх browser, mobile хэмжээний харагдах байдлыг баталсан гэсэн үг биш.

Илгээхийн өмнө өөрийн browser дээр desktop/mobile хэмжээгээр шалгаж screenshot-оо нэмж болно. Figma файлын prototype холбоос, text layer засварлах боломж болон товчны холбоосыг мөн Figma дотор туршиж баталгаажуулна. Figma export багцын mock тест нь бодит Figma дээрх гүйцэтгэлийг орлохгүй.

Кодын эх: movies/tests.py

```
    def test_authenticated_review_create_update_and_validation(self):
        url = reverse("write_review", args=[self.movie.pk])
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(url).status_code, 200)
        self.client.post(url, {"rating": 11, "text": "Invalid"})
        self.assertFalse(Review.objects.exists())
        self.client.post(url, {"rating": 9, "text": "A beautiful film."})
        self.client.post(url, {"rating": 8, "text": "Updated thoughts."})
        self.assertEqual(Review.objects.count(), 1)
        self.assertEqual(Review.objects.get().rating, 8)
        self.assertContains(
            self.client.get(self.movie.get_absolute_url()), "Updated thoughts."
        )
        self.assertContains(self.client.get("/profile/"), "Updated thoughts.")

    def test_watchlist_is_post_only_and_private(self):
        self.client.force_login(self.user)
        url = reverse("toggle_watchlist", args=[self.movie.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.client.post(url)
        self.assertEqual(Watchlist.objects.filter(user=self.user).count(), 1)
        other = get_user_model().objects.create_user(
            "other", password="UsefulPassword914!"
        )
        self.client.force_login(other)
        self.assertNotContains(self.client.get("/profile/"), "Test Film")
        self.client.force_login(self.user)
        self.client.post(url)
        self.assertFalse(Watchlist.objects.exists())
```

## 15 Дүгнэлт ба сайжруулах боломж

Энэ ажлаар киноны загварыг зөвхөн статик HTML байлгахгүйгээр Django-ийн өгөгдөл, form болон хэрэглэгчийн session-тэй холбосон. Кино олох, дэлгэрэнгүй мэдээлэл унших, review бичих, үзэх жагсаалтдаа хадгалах гэсэн гол үйлдлүүд нэг урсгалд орсон.

IMDb-ээс сонгосон watchlist, 1–10 үнэлгээ, хувийн түүхийн санаа болон TMDb-ээс сонгосон search/discover-ийн ялгааг жижиг төсөлд тохируулан хэрэгжүүлсэн. Өөрийн нэмэлтээр бүх хуудсын guide, review picker, зочинд зориулсан watchlist entry, онооны хоёр төрлийн label хийсэн. Ингэснээр боломжуудыг цэснээс олоход илүү ойлгомжтой болсон.

Цаашид кино олшрох үед pagination, normalized Genre model нэмэх боломжтой. Мөн review moderation, зурагтай ажиллах илүү найдвартай хадгалалт, зөвшөөрөгдсөн API интеграцыг тусдаа ажлаар хийх шаардлагатай. Одоогийн төсөл нь localhost дээр ажиллуулах сургалтын хувилбар юм.

Сэдэв баталгаажуулсан багш: ____________________. Баталгаажуулсан огноо: ____________________. Эдгээр мэдээллийг багштай тохирсон бодит мэдээллээр бөглөнө.

## 16 Ашигласан материал

[1] IMDb Watchlist FAQ. https://help.imdb.com/article/imdb/track-movies-tv/watchlist-faq/G9PA556494DM8YBA

[2] IMDb How do I submit my rating. https://help.imdb.com/article/imdb/track-movies-tv/how-do-i-submit-my-rating-on-imdb/G9R8NF943K39DQDT

[3] IMDb Your Profile FAQ. https://help.imdb.com/article/imdb/general-information/faq-for-the-your-profile-feature/GJSRJTR7G24USEPC

[4] TMDb Finding Data. https://developer.themoviedb.org/docs/finding-data

[5] TMDb Discover Movie. https://developer.themoviedb.org/reference/discover-movie

Судалгааны эх сурвалжид хандсан огноо: 2026 оны 11 сарын 11.

Өөрийн төслийн эх код: config/, movies/, templates/, static/. Кодын жишээ бүрийн доор тухайн файл болон тайлбарыг тэмдэглэсэн. Хураангуйлсан HTML/CSS жишээг тусгайлан нэрлэсэн.

Figma дизайн файл CineScope: https://www.figma.com/design/FT4aMWFnRsAyiN4wMuvUwM/CineScope?node-id=35-9793
