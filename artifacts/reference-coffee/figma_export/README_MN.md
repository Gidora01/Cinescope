# coffee_bean → Figma

6 хуудсыг импортлох багц. Энэ багцыг үүсгэх үед Figma файлд шууд бичих хэрэгсэл чатад байгаагүй тул онлайн файлд автоматаар ороогүй.

## АРГА 1 — Хамгийн хурдан: SVG файлуудыг чирж оруулах

1. Өгсөн Figma файлаа нээнэ: https://www.figma.com/design/zukdySbCyFCkLtOOfhmxb1/Untitled
2. Энэ хавтасны `01-home.svg`–`06-contact.svg` зургаан файлыг сонгоод Figma canvas руу чирнэ.

6 хуудас тусдаа SVG group болж орно. Дүрс, зураг тусдаа элементтэй. SVG импортын текст нь Figma-аас шалтгаалан vector болж магадгүй; текстээ энгийн Text layer хэвээр хадгалах бол 2-р аргыг ашиглана.

## АРГА 2 — Засварлах боломжтой Text layer-тай импорт

Figma Desktop дээр:

1. Дээрх Figma файлаа нээнэ.
2. Figma menu → Plugins → Development → Import plugin from manifest…
3. `editable-importer/manifest.json` файлыг сонгоно.
4. Plugins → Development → coffee_bean — Import 6 screens ажиллуулна.
5. Нээгдсэн цонхны **Import 6 editable screens** товчийг дарна.

Импорт нь одоогийн Figma page дээрх загваруудын баруун талд 6 frame нэмнэ. Өмнөх загваруудыг өөрчлөхгүй. Зөвхөн тухайн импортын шинээр үүсгэсэн frame-үүд алдааны үед цэвэрлэгдэнэ. Интернэт, токен, төлбөртэй нэмэлт plugin шаардахгүй. Давтан дарвал шинэ хуулбар нэмэгдэх тул зөвхөн нэг удаа импортлоорой.

Импортын font тухайн орчинд байхгүй бол ойролцоо font ашиглана. CSS gradient, clip-path, rotation болон зарим pseudo-element Figma layer-д ойролцоогоор бууна; пиксел бүрийн яг ижил хуулбар биш. Auto-layout үүсгэхгүй; эх сайтын desktop байрлалыг editable layer болгож хөрвүүлсэн. Django backend болон товчны ажиллагаа нь Figma design дотор ажиллахгүй.

## Агуулга

- 01-home.svg — Нүүр
- 02-coffee.svg — Кофе
- 03-gifts.svg — Бэлгийн карт
- 04-about.svg — Бидний тухай
- 05-guide.svg — Кофе хөтөч
- 06-contact.svg — Холбоо барих
- screens.json — DOM-оос гаргасан байрлал, бичвэр, зураг, өнгө
- editable-importer/ — Бүх өгөгдөл дотроо агуулсан offline Figma importer

Дахин экспортлох: төслийн хавтаст `.venv\Scripts\python.exe export_figma.py` ажиллуулна. Энэ нь SVG болон screens.json-ыг шинэчилнэ. Plugin-ийн ui.html нь бэлдэх үеийн snapshot агуулдаг.