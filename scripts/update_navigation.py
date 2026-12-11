from pathlib import Path

root = Path(__file__).resolve().parent.parent
p = root / "templates/movies/profile.html"
text = p.read_text(encoding="utf-8")
text = text.replace(
    "{% block content %}", "{% block content %}{% if user.is_authenticated %}", 1
)
guest = """{% else %}<div class="shell page"><section class="guest-profile"><div><p class="eyebrow">YOUR LIFE IN FILM</p><h1>A collection<br>that feels like you<span class="gold">.</span></h1><p class="lede">Keep your next great watch close. Your account brings saved films and everything you've reviewed together in one place.</p><div class="actions"><a class="button" href="{% url 'login' %}?next={% url 'profile' %}">Sign in to your watchlist ↗</a><a class="button secondary" href="{% url 'register' %}">Create an account</a></div></div><div class="collection-preview"><span class="eyebrow">YOUR PERSONAL COLLECTION</span><h2>One place for<br>every great story.</h2><ul><li><span>01</span> Save films you want to watch</li><li><span>02</span> Find your past reviews</li><li><span>03</span> Revisit and update your ratings</li></ul><p class="caption">Sign in to see your personal films and reviews.</p></div></section></div>{% endif %}"""
if "guest-profile" not in text:
    p.write_text(
        text.rsplit("{% endblock %}", 1)[0] + guest + "{% endblock %}", encoding="utf-8"
    )
text = p.read_text(encoding="utf-8")
p.write_text(
    "{% extends 'base.html' %}{% block title %}Your collection · Frame{% endblock %}\n"
    + text[text.index("{% block content %}") :],
    encoding="utf-8",
)

css = root / "static/css/style.css"
styles = """
/* Discoverable page navigation and account entry screens */
.nav-links { gap:18px; font-size:.76rem; }
.notice { padding:20px 24px; border:1px solid #61531d; background:#282416; color:#d8d3be; border-radius:6px; margin:28px 0; }
.notice a { color:var(--accent); margin-left:12px; white-space:nowrap; }
.page-map,.review-picker-grid { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:22px; margin-top:40px; }
.page-tile { padding:30px; background:var(--surface); border:1px solid #393939; border-radius:6px; transition:border-color .2s; }
.page-tile:hover { border-color:var(--accent); }
.page-tile>span { font-size:.65rem; letter-spacing:.14em; color:var(--accent); }
.page-tile h2 { margin:22px 0 15px; font-size:1.7rem; }
.page-tile p { color:var(--muted); margin:0; font-size:.9rem; }
.pick-card { display:grid; grid-template-columns:100px 1fr; gap:22px; align-items:center; padding:22px; border:1px solid var(--line); background:var(--surface); border-radius:6px; }
.pick-card img { border-radius:4px; aspect-ratio:2/3; height:auto; }
.pick-card .eyebrow { font-size:.6rem; margin-bottom:10px; }
.pick-card h2 { font-size:1.4rem; margin-bottom:10px; }
.pick-card p.muted { font-size:.75rem; }
.pick-card .button { padding:8px 12px; font-size:.7rem; }
.guest-profile { display:grid; grid-template-columns:1.2fr 1fr; gap:60px; padding-block:45px; align-items:center; }
.collection-preview { padding:40px; background:linear-gradient(135deg,#35301f,#1e1e1e 60%); border:1px solid #504629; border-radius:8px; }
.collection-preview h2 { margin-block:25px; font-size:2.3rem; }
.collection-preview ul { list-style:none; padding:0; margin:30px 0; }
.collection-preview li { border-top:1px solid #ffffff18; padding-block:18px; font-size:.85rem; }
.collection-preview li span { color:var(--accent); margin-right:14px; font-size:.65rem; }
@media (min-width:701px) and (max-width:1150px) { .nav { flex-wrap:wrap; justify-content:center; padding-block:15px; gap:15px; } .nav-links { flex-wrap:wrap; justify-content:center; gap:15px; } .detail-backdrop { top:130px; } }
@media (max-width:700px) { .page-map,.review-picker-grid,.guest-profile { grid-template-columns:1fr; } .guest-profile { gap:30px; padding-block:0; } .collection-preview { padding:25px; } .nav-links { font-size:.9rem; } .pick-card { padding:15px; grid-template-columns:80px 1fr; gap:15px; } .page-tile { padding:24px; } }
"""
if "Discoverable page navigation" not in css.read_text(encoding="utf-8"):
    with css.open("a", encoding="utf-8") as f:
        f.write(styles)
# Keep CSS readable for the code explanations and classroom review.
text = css.read_text(encoding="utf-8")
if len(text.splitlines()) < 80:
    css.write_text(
        text.replace("}", "}\n").replace("{", " {\n  ").replace(";", ";\n  "),
        encoding="utf-8",
    )
