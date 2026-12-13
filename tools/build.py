"""Assemble index.html from parts.json + template."""
import json, html, os, sys, re

OUT = sys.argv[1]
parts = json.load(open(os.path.join(OUT, 'parts.json'), encoding='utf-8'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import steam_build
parts = steam_build.apply(parts)

TITLE = "Oliy ta’lim muassasalarida komparativistik yondashuv asosida talabalarda STEAM kompetensiyalarini rivojlantirish metodikasi"
SUB = "(Neft va gaz kimyosi fani misolida)"
AUTHORS = [
    "Fozilov Sadriddin Fayzulloyevich",
    "Fayzulloyeva Sadoqat Furqat qizi",
    "Hamidov Bosit Nabiyevich",
    "Saydaxmedov Shamshiddinxo‘ja Muxtorovich",
    "Mavlanov Boboxon Arashevich",
]
YEAR = "2026"

toc = [{'id': p['id'], 'label': p['label'], 'title': p['title'], 'secs': p['secs']} for p in parts]
n_ch = sum(1 for p in parts if p['id'].startswith('bob'))
n_sec = sum(len(p['secs']) for p in parts)
n_img = len(set(re.findall(r'src="img/([^"]+)"', ''.join(p['html'] for p in parts))))
n_tab = sum(p['html'].count('<table') for p in parts)
n_quiz = sum(p['html'].count('<fieldset>') for p in parts)
n_task = sum(p['html'].count('class="task ') for p in parts)
words = sum(len(re.sub(r'<[^>]+>', ' ', p['html']).split()) for p in parts)

def card(p):
    num = p['label'].split('–')[0] if p['label'] and p['label'] != 'Методика' else ('STEAM' if p['id'] == 'steam' else '')
    cls = ' hl' if p['id'] == 'steam' else ''
    cnt = f'<small>{len(p["secs"])} ta mavzu</small>' if p['secs'] else ''
    return f'<a class="card{cls}" href="#{p["id"]}"><i>{html.escape(num)}</i><span>{html.escape(p["title"])}</span>{cnt}</a>'
cards = ''.join(card(p) for p in parts)
sections = '\n'.join(f'<section class="ch" id="c-{p["id"]}" hidden>\n{p["html"]}\n</section>' for p in parts)
e = html.escape

COVER_SVG = '''<svg viewBox="0 0 600 640" preserveAspectRatio="xMidYMin slice" role="img" aria-label="Rektifikatsiya kolonnasi, alanga va benzol halqasi">
<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a2f2e"/><stop offset="1" stop-color="#114846"/></linearGradient>
<linearGradient id="steel" x1="0" x2="1"><stop offset="0" stop-color="#cfd9d7"/><stop offset=".55" stop-color="#f4f7f6"/><stop offset="1" stop-color="#9fb0ad"/></linearGradient>
<linearGradient id="steel2" x1="0" x2="1"><stop offset="0" stop-color="#aebdba"/><stop offset=".5" stop-color="#e6eceb"/><stop offset="1" stop-color="#8a9c99"/></linearGradient>
<linearGradient id="fl" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#f0641e"/><stop offset="1" stop-color="#ffd166"/></linearGradient>
</defs>
<rect width="600" height="640" fill="url(#sky)"/>
<g fill="none" stroke="#2f6e69" stroke-width="2" opacity=".55">
<polygon points="470,80 518,108 518,164 470,192 422,164 422,108"/>
<circle cx="470" cy="136" r="30"/>
<line x1="518" y1="108" x2="560" y2="84"/><line x1="470" y1="80" x2="470" y2="36"/><line x1="422" y1="164" x2="380" y2="188"/>
<polygon points="110,150 140,167 140,202 110,219 80,202 80,167"/>
<line x1="140" y1="167" x2="170" y2="150"/><line x1="170" y1="150" x2="200" y2="167"/>
</g>
<g opacity=".35" fill="#0a2826"><rect x="0" y="470" width="600" height="170"/><rect x="40" y="420" width="60" height="60"/><rect x="500" y="400" width="70" height="80"/></g>
<rect x="0" y="560" width="600" height="80" fill="#082322"/>
<g>
<ellipse cx="470" cy="540" rx="72" ry="16" fill="#08201f"/>
<rect x="404" y="430" width="132" height="110" rx="10" fill="url(#steel2)"/>
<ellipse cx="470" cy="430" rx="66" ry="14" fill="#eef3f2"/>
<rect x="404" y="470" width="132" height="6" fill="#8a9c99"/>
</g>
<g>
<rect x="180" y="572" width="200" height="12" fill="#061a19"/>
<rect x="230" y="128" width="100" height="444" rx="14" fill="url(#steel)"/>
<ellipse cx="280" cy="130" rx="50" ry="14" fill="#f4f7f6"/>
<g stroke="#8a9c99" stroke-width="3">
<line x1="230" y1="190" x2="330" y2="190"/><line x1="230" y1="250" x2="330" y2="250"/><line x1="230" y1="310" x2="330" y2="310"/><line x1="230" y1="370" x2="330" y2="370"/><line x1="230" y1="430" x2="330" y2="430"/><line x1="230" y1="490" x2="330" y2="490"/>
</g>
<rect x="306" y="140" width="10" height="420" fill="#ffffff" opacity=".35"/>
<g fill="none" stroke="#cfd9d7" stroke-width="8" stroke-linecap="round">
<path d="M330 220 H390 V430"/><path d="M330 340 H372 Q380 340 380 350"/><path d="M230 460 H160 V560"/><path d="M230 280 H150 V200"/>
</g>
<g fill="#f0641e"><rect x="384" y="300" width="12" height="18" rx="2"/><rect x="144" y="232" width="12" height="18" rx="2"/></g>
<rect x="270" y="72" width="20" height="60" fill="url(#steel)"/>
<path d="M280 70 C262 46 286 34 276 8 C300 26 304 48 292 70 Z" fill="url(#fl)"/>
<path d="M280 70 C274 58 284 52 281 40 C291 50 290 62 286 70 Z" fill="#fff3d1"/>
</g>
<g fill="#d8e6e3" font-family="PT Sans,Arial,sans-serif" font-size="15" font-weight="700">
<text x="344" y="186">Benzin</text><text x="344" y="306">Kerosin</text><text x="344" y="426">Dizel</text><text x="120" y="598">Mazut</text><text x="452" y="510" fill="#0c3b3a">Neft</text>
</g>
</svg>'''

LOGO = '<svg width="28" height="28" viewBox="0 0 28 28" aria-hidden="true"><polygon points="14,2 25,8.5 25,19.5 14,26 3,19.5 3,8.5" fill="none" stroke="#fff" stroke-width="2.2"/><circle cx="14" cy="14" r="5.5" fill="none" stroke="#f0641e" stroke-width="2.2"/></svg>'

authors_li = ''.join(f'<li>{e(a)}</li>' for a in AUTHORS)
authors_dd = ''.join(f'{e(a)}<br>' for a in AUTHORS)

page = f'''<!DOCTYPE html>
<html lang="uz">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>STEAM kompetensiyalari: elektron darslik</title>
<meta name="claude:search" content="Elektron darslik: neft va gaz kimyosi fani misolida STEAM kompetensiyalarini rivojlantirish metodikasi. Muqova, boblar bo‘yicha mundarija, to‘liq matn bo‘yicha qidiruv, kirill va lotin yozuvi almashtirgichi hamda shrift o‘lchamini sozlash bor. Neft rektifikatsiya kolonnasi tasvirlangan to‘q yashil muqovali onlayn kitob o‘quvchisi.">
<meta name="description" content="{e(TITLE)} {e(SUB)}. Elektron darslik.">
<meta name="author" content="{e('; '.join(AUTHORS))}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=PT+Sans:wght@400;700&family=PT+Serif:ital,wght@0,400;0,700;1,400&display=swap">
<link rel="stylesheet" href="css/style.css">
</head>
<body>
<div class="prog"></div>
<header class="bar">
  <button class="ib" id="menuBtn" aria-label="Mundarija">☰</button>
  <button class="home" id="homeBtn" aria-label="Muqova">{LOGO}<span>STEAM kompetensiyalari · Neft va gaz kimyosi</span></button>
  <div class="sp"></div>
  <form class="srch" id="searchForm" role="search">
    <svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><circle cx="10" cy="10" r="7" fill="none" stroke="#fff" stroke-width="2.4"/><line x1="15.5" y1="15.5" x2="22" y2="22" stroke="#fff" stroke-width="2.4"/></svg>
    <input id="q" type="search" placeholder="Matndan qidirish" aria-label="Matndan qidirish" autocomplete="off">
  </form>
  <button class="ib fs" id="fsDown" aria-label="Shriftni kichraytirish">A−</button>
  <button class="ib fs" id="fsUp" aria-label="Shriftni kattalashtirish">A+</button>
  <button class="ib" id="scrBtn" data-keep>Lot</button>
</header>
<div class="wrap">
<nav class="toc" aria-label="Mundarija">
  <a href="#cover" data-keep>Muqova</a>
  <a href="#about" data-keep>Dastur haqida</a>
  <h2 data-keep>Mundarija</h2>
  <div id="tocList"></div>
</nav>
<div class="scrim"></div>
<main>
<div data-view="cover">
  <section class="hero">
    <div class="htxt">
      <div class="kind">Elektron darslik · Oliy ta’lim muassasalari uchun</div>
      <h1>{e(TITLE)}</h1>
      <p class="sub">{e(SUB)}</p>
      <div class="auth"><div class="meta">Mualliflar</div><ul>{authors_li}</ul></div>
      <div class="btns"><button class="btn" id="startBtn">O‘qishni boshlash</button><a class="btn o" href="#steam">STEAM metodikasi</a><a class="btn o" href="#about">Dastur haqida</a></div>
    </div>
    <div class="art">{COVER_SVG}</div>
  </section>
  <section class="nums">
    <div><b>{n_ch}</b><span>bob</span></div>
    <div><b>{n_sec}</b><span>mavzu</span></div>
    <div><b>{n_img}</b><span>formula va rasm</span></div>
    <div><b>{n_task}</b><span>STEAM topshirig‘i</span></div>
    <div><b>{n_quiz}</b><span>test savoli</span></div>
  </section>
  <section class="steamband">
    <h2>Har bir bobda STEAM bo‘limi</h2>
    <div class="letters">
      <div class="L-S"><b>S</b><span>Tabiiy fanlar</span><small>Kimyoviy qonuniyatlar va xossalarni qiyoslash</small></div>
      <div class="L-T"><b>T</b><span>Texnologiya</span><small>Simulyatsiya, raqamli vositalar va jarayonlar</small></div>
      <div class="L-E"><b>E</b><span>Muhandislik</span><small>Qurilma va texnologik sxemalarni loyihalash</small></div>
      <div class="L-A"><b>A</b><span>San’at va dizayn</span><small>Infografika, model va taqdimot</small></div>
      <div class="L-M"><b>M</b><span>Matematika</span><small>Hisob‑kitob, grafik va statistik baholash</small></div>
    </div>
  </section>
  <section class="chgrid">
    <h2>Mundarija</h2>
    <div class="cards">{cards}</div>
  </section>
  <footer class="cfoot">© {YEAR} {e(', '.join(AUTHORS))}</footer>
</div>

<div class="page about" data-view="about" hidden data-keep>
  <h1>Dastur haqida</h1>
  <p>“{e(TITLE)} {e(SUB)}” elektron darsligi oliy ta’lim muassasalari talabalari uchun mo‘ljallangan. Darslik neft va gaz kimyosi fanining nazariy asoslarini, neft va gazning kimyoviy tarkibi, fizik‑kimyoviy xossalari, qayta ishlash jarayonlari va ekologik masalalarini o‘z ichiga oladi Kitob boshida komparativistik yondashuv va STEAM metodikasi bayon qilingan, har bir bob oxirida esa STEAM bo‘limi berilgan: beshta yo‘nalish (S, T, E, A, M) bo‘yicha topshiriqlar, mini loyiha, xorijiy tajriba bilan qiyosiy jadval va o‘z‑o‘zini tekshirish testi.</p>
  <div class="stats">
    <div><b>{n_ch}</b><span>bob</span></div>
    <div><b>{n_sec}</b><span>mavzu (paragraf)</span></div>
    <div><b>{n_img}</b><span>formula va rasm</span></div>
    <div><b>{n_tab}</b><span>jadval</span></div>
    <div><b>{n_task}</b><span>STEAM topshirig‘i</span></div>
    <div><b>{n_quiz}</b><span>test savoli</span></div>
  </div>
  <h2>Imkoniyatlar</h2>
  <p>Boblar va paragraflar bo‘yicha interaktiv mundarija; har bir bob uchun STEAM topshiriqlari, mini loyiha, qiyosiy tahlil jadvali va natijasi darhol ko‘rsatiladigan interaktiv test; butun matn bo‘yicha tezkor qidiruv (kirill yoki lotin yozuvida yozilgan so‘rov bilan); matnni kirill va lotin yozuvida ko‘rsatish; shrift o‘lchamini sozlash; o‘qishni to‘xtagan joydan davom ettirish; kompyuter, planshet va telefon ekranlariga moslashuvchan dizayn; yorug‘ va qorong‘i rejim. Klaviatura: ← va → boblar orasida o‘tish, / qidiruv.</p>
  <h2>Ma’lumotlar</h2>
  <dl>
    <dt>Nomi</dt><dd>{e(TITLE)} {e(SUB)}</dd>
    <dt>Mualliflar</dt><dd>{authors_dd}</dd>
    <dt>Turi</dt><dd>Elektron darslik (veb‑ilova)</dd>
    <dt>Dasturlash tillari</dt><dd>HTML5, CSS3, JavaScript (ES2020)</dd>
    <dt>Ishlash muhiti</dt><dd>Istalgan zamonaviy veb‑brauzer (Chrome, Firefox, Edge, Safari); Internet talab qilinmaydi</dd>
    <dt>Hajmi</dt><dd>taxminan {words:,} so‘z</dd>
    <dt>Yil</dt><dd>{YEAR}</dd>
  </dl>
  <footer>© {YEAR} {e(', '.join(AUTHORS))}</footer>
</div>

<div class="page" id="reader" data-view="reader" hidden>
  <div class="chead"><small id="chLabel"></small><h1 id="chTitle"></h1></div>
  {sections}
  <div class="pn"><button id="prevBtn"></button><button class="nx" id="nextBtn"></button></div>
</div>

<div class="page res" id="results" data-view="search" hidden></div>
</main>
</div>
<script type="application/json" id="toc-data">{json.dumps(toc, ensure_ascii=False).replace('</', '<\\/')}</script>
<script src="js/app.js"></script>
</body>
</html>
'''
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(page)
print('ok', len(page), n_ch, n_sec, n_img, n_tab, words)
