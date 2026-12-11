# Frame бие даалтын хүлээлгэн өгөх заавар

## Багшид илгээх шинэчилсэн хувилбар

Одоо илгээх хоёр файл:

1. `artifacts/Frame_Report_MN.pdf` — E. Khatanbold, B241960012; Веб ба хиймэл оюун ухаан хичээлийн 18 хуудастай тайлан. IMDb/TMDb-ийн харьцуулалт, санаа → хэрэгжүүлэлт → кодын файл хүснэгт, frontend/backend тайлбар ба эх сурвалжтай.
2. `artifacts/Frame_Django_Submission.zip` — ажиллах Django source болон `design/figma_export/` доторх 10 desktop editable export. Доорх хуучин бүхнийг багтаасан ZIP тайлбарын оронд шинэ архивын `SUBMISSION_CONTENTS.txt` жагсаалтыг ашиглана.

Архив config/, movies/ (migrations, seed command орсон), templates/, static/, manage.py, requirements.txt, README_MN.md, Figma export болон холбоос агуулна. reference-coffee, db.sqlite3, .venv, __pycache__, .build-deps, QA зураг болон тайлангийн хуучин хувилбарууд ороогүй.

Figma холбоос (оюутны өгсөн): https://www.figma.com/design/FT4aMWFnRsAyiN4wMuvUwM/CineScope?node-id=35-9793

Тайлангийн бүлэг, багшийн нэр, сэдэв баталсан мэдээллийг бөглөх шаардлагатай. Нэр, код, хичээл болон Figma холбоосыг оруулсан. Figma файл хандах эрх болон prototype-ийг багшийн account-аас нээгдэх эсэхээр шалгана.

Бүх илгээх файлын тайлбар: `artifacts/SUBMISSION_FILES_MN.md`. Тайлангийн засварлах хувилбарууд: `artifacts/Frame_Report_MN.html`, `artifacts/Frame_Report_MN.md`. Шинэ тайлан ба архивыг дахин үүсгэх script: `python scripts/build_student_submission.py --pdf --zip`. Доорх тэмдэглэлүүд нь өмнөх ажлын явцын заавар болно.

## Шинэ editable Figma export

`artifacts/Frame_Figma_Editable.zip` нь coffee_bean жишээний адил `figma_export/` бүтэцтэй. 10 desktop SVG, `screens.json`, `assets.json`, artwork болон offline native-layer importer агуулна.

Figma Desktop → Plugins → Development → Import plugin from manifest… → ZIP-ээс задалсан `figma_export/editable-importer/manifest.json` сонгоно. Дараа **Frame — Import editable screens** ажиллуулна. Text layer-ийг vector болголгүй засахад энэ importer-ийг ашиглана. Нарийн заавар нь шинэ багцын `README_MN.md` файлд бий.

Энэ нь Figma-д импортлох багц; Figma account-д аль хэдийн импортлосон native .fig файл биш. Байрлалыг одоогийн Frame template ба design system-ээс сэргээсэн бөгөөд DOM-ийн pixel-exact snapshot биш. Доорх хуучин SVG kit-ийн заавраас илүү энэ шинэ importer багцыг ашиглана.

## Шууд нээж шалгах

`python manage.py runserver` ажиллаж байгаа бол browser-оо refresh хийнэ. CSS кэштэй байвал Ctrl+F5 дарна.

Бүх хуудсын guide: http://127.0.0.1:8000/pages/

Navbar нь Discover, Browse films, Film spotlight, Write a review, My watchlist, Pages гэсэн холбоосуудтай. Sign in ба Join Frame нь зочинд харагдана. 700px-аас доош menu товчийг нээнэ. Review picker нь нийтэд харагдах боловч бодит review form руу ороход нэвтрэх шаардлагатай. Watchlist-ийн public entry нь нэвтрэх тайлбар бөгөөд бусдын хувийн өгөгдөл үзүүлэхгүй.

## Файлууд

- `artifacts/Frame_Report_MN.pdf` — хэвлэхэд зориулсан монгол тайлан (үүссэн бол).
- `artifacts/Frame_Report_MN.html` — browser-т унших, хэвлэх боломжтой тайлан.
- `artifacts/Frame_Django_Submission.zip` — source, report, design kit бүхий нэг архив. ZIP нь local database, хэрэглэгч, password, .venv, dependency cache оруулахгүй.
- `artifacts/figma-kit/prototype.html` — local design preview, desktop/mobile солих ба дэлгэц хооронд navigation хийх боломжтой.
- `artifacts/figma-kit/FIGMA_IMPORT_MN.md` — Figma импорт, component, auto layout ба prototype тохируулах заавар.
- `artifacts/validation.txt` — автомат шалгалтын бодит үр дүн.

## Багшийн шаардлагын үлдсэн нотолгоо

Figma-д account холбогдоогүй үед native Figma файл үүсгэсэн гэж үзэхгүй. SVG-үүд нь editable import material бөгөөд .fig файл биш. 18 ширхэг дэлгэцийн board нь үндсэн кодтой тулгаж бэлтгэсэн reference юм. Кодын өмнө Figma design батлагдсан гэсэн дарааллыг нотлохгүй.

- [ ] Оюутны нэр, код, бүлэг ба багшийн мэдээллийг тайланд бөглөх.
- [ ] Сэдвийг багшаар батлуулах.
- [ ] Figma plugin холбох эсвэл Figma-д SVG-үүдийг импортлон design file үүсгэх.
- [ ] Native components, Auto layout, interactive prototype болон guest/signed-in/error states-ийг тохируулах.
- [ ] Figma file URL: ____________________
- [ ] Figma prototype URL: ____________________
- [ ] Figma ба ажиллаж буй Django дэлгэцийг тулгаж desktop/mobile screenshot нотолгоо нэмэх.

## Browser дээр гараар гүйцээх QA

Автомат browser хэрэгсэл active URL-ийг найдвартай тогтоож чадаагүй тул визуал баталгаажуулалт зогссон. Үүнийг бүрэн хийсэн гэж тайлагнаагүй.

- [ ] 1440, 1024, 768, 390, 320px өргөнд хэвтээ scrollbar, давхцал байгаа эсэх.
- [ ] Mobile menu нээх/хаах, keyboard focus, Enter/Space үйлдэл.
- [ ] Home → Browse → Detail → Write review → Login → form → Detail урсгал.
- [ ] Rating radio-г keyboard arrow key-ээр сонгох, хоосон form error, урт review text.
- [ ] Watchlist нэмэх/хасах, Profile дээр харагдах, өөр account-аас тусгаар байх.
- [ ] Broken artwork fallback, хоосон хайлт, empty watchlist, no-review төлөв.
- [ ] Figma prototype-ийн бүх холбоосыг Present mode-д шалгах.

## Шинээр задласан ZIP-ийг ажиллуулах

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_movies
python manage.py runserver
```

Admin хэрэгтэй бол `python manage.py createsuperuser` ажиллуул. Нийтэд мэдэгдэх demo password үүсгээгүй.

Архивыг шинэчлэхэд `python scripts/build_submission.py --zip` ашиглана. PDF үүсгэхэд optional `reportlab`, `pymupdf`, `Pillow` build dependencies шаардлагатай; веб апп өөрөө зөвхөн Django шаарддаг.
