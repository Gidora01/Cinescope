# Frame → Figma editable export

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

- `01-home.svg` — Home / desktop (1440 × 2201)
- `02-browse.svg` — Browse films / desktop (1440 × 1538)
- `03-detail.svg` — Movie detail / desktop (1440 × 1304)
- `04-review-form.svg` — Write a review / desktop (1440 × 1161)
- `05-profile.svg` — Watchlist entry / desktop (1440 × 729)
- `06-login.svg` — Sign in / desktop (1440 × 924)
- `07-register.svg` — Register / desktop (1440 × 1184)
- `08-review-picker.svg` — Review picker / desktop (1440 × 2017)
- `09-pages.svg` — Pages guide / desktop (1440 × 1457)
- `10-profile-signed.svg` — Personal watchlist / desktop (1440 × 1377)

Figma file URL: ____________________
Prototype URL: ____________________
