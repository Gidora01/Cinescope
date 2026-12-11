# Багшид илгээх хоёр файл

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
