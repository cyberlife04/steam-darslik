"""Convert LibreOffice HTML export of the book into clean chapter fragments (JSON)."""
import html, json, re, sys, shutil, os
from bs4 import BeautifulSoup, NavigableString, Tag

SRC, OUT = sys.argv[1], sys.argv[2]
srcdir = os.path.dirname(SRC)
os.makedirs(os.path.join(OUT, 'img'), exist_ok=True)

soup = BeautifulSoup(open(SRC, encoding='utf-8').read(), 'lxml')
used_imgs = {}

SYM = {0x2A: '*', 0x2D: '−', 0x3C: '<', 0x3E: '>', 0x44: 'Δ', 0x4A: 'ϑ', 0x62: 'β', 0x6C: 'λ', 0x72: 'ρ',
       0xA2: '′', 0xAE: '→', 0xB7: '•', 0xD7: '·', 0x61: 'α', 0x67: 'γ', 0x64: 'δ', 0x6D: 'μ', 0x70: 'π', 0x74: 'τ',
       0x77: 'ω', 0x68: 'η', 0x71: 'θ', 0x6E: 'ν', 0x73: 'σ', 0x65: 'ε', 0x53: 'Σ', 0xB1: '±', 0xB3: '≥', 0xA3: '≤',
       0xB4: '×', 0xB0: '°', 0xAB: '↔', 0xDE: '⇒', 0xBB: '≈', 0xB9: '≠', 0xA5: '∞', 0x2B: '+', 0x3D: '='}


def fixsym(t):
    return re.sub('[\uf000-\uf0ff]', lambda m: SYM.get(ord(m.group()) - 0xF000, m.group()), t)


INLINE_KEEP = {'b': 'b', 'strong': 'b', 'i': 'i', 'em': 'i', 'sup': 'sup', 'sub': 'sub', 'u': 'u'}


def img_html(t):
    src = t.get('src', '')
    if not src or src.startswith('data:'):
        return ''
    name = os.path.basename(src)
    used_imgs[name] = True
    w, h = t.get('width'), t.get('height')
    attrs = f' width="{w}" height="{h}"' if w and h else ''
    return f'<img src="img/{name}"{attrs} loading="lazy" alt="">'


def inline(node):
    out = []
    for c in node.children:
        if isinstance(c, NavigableString):
            if c.__class__.__name__ in ('Comment', 'Doctype'):
                continue
            out.append(html.escape(fixsym(re.sub(r'\s+', ' ', str(c))), quote=False))
        elif isinstance(c, Tag):
            n = c.name
            if n == 'img':
                out.append(img_html(c))
            elif n == 'br':
                out.append('<br>')
            elif n in INLINE_KEEP:
                inner = inline(c)
                if inner.strip():
                    k = INLINE_KEEP[n]
                    out.append(f'<{k}>{inner}</{k}>')
                else:
                    out.append(inner)
            elif n in ('table',):
                out.append(table(c))
            elif n in ('p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'div', 'center', 'dl', 'dd', 'ol', 'ul', 'li'):
                out.append(inline(c) + ' ')
            elif n in ('col', 'colgroup', 'style', 'script', 'title', 'meta'):
                continue
            else:
                out.append(inline(c))
    s = ''.join(out)
    for k in ('b', 'i', 'sup', 'sub', 'u'):  # merge adjacent same tags
        s = s.replace(f'</{k}><{k}>', '')
    return s


def table(t):
    rows = []
    bordered = False
    for tr in t.find_all('tr'):
        if tr.find_parent('table') is not t:
            continue
        cells = []
        for td in tr.find_all(['td', 'th'], recursive=False):
            st = td.get('style', '')
            if 'border' in st and 'none' not in st.split('border')[1][:12]:
                bordered = True
            span = ''
            if td.get('colspan'):
                span += f' colspan="{td["colspan"]}"'
            if td.get('rowspan'):
                span += f' rowspan="{td["rowspan"]}"'
            paras = []
            for p in td.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6'], recursive=False) or [td]:
                paras.append(inline(p).strip())
            body = '<br>'.join(x for x in paras if x) if len(paras) > 1 else (paras[0] if paras else '')
            # nested tables directly inside td
            for nt in td.find_all('table', recursive=False):
                body += table(nt)
            cells.append(f'<td{span}>{body}</td>')
        if cells:
            rows.append('<tr>' + ''.join(cells) + '</tr>')
    cls = 'tb' if bordered else 'tf'
    return f'<div class="scroll"><table class="{cls}">' + ''.join(rows) + '</table></div>'


# Flatten body into blocks
blocks = []


def walk(node):
    for c in node.children:
        if not isinstance(c, Tag):
            continue
        n = c.name
        if n in ('center', 'div', 'dl', 'dd', 'font', 'span') and not c.name == 'table':
            if c.find(['p', 'table', 'h1', 'h2', 'h3', 'ol', 'ul']):
                walk(c)
            else:
                h = inline(c).strip()
                if h:
                    blocks.append(('p', h, c))
        elif n == 'table':
            blocks.append(('table', table(c), c))
        elif n in ('ol', 'ul'):
            items = [inline(li).strip() for li in c.find_all('li', recursive=False)]
            # LO exports numbered list items; keep as paragraphs inside a list
            tag = n
            start = f' start="{c["start"]}"' if c.get('start') else ''
            blocks.append(('list', f'<{tag}{start}>' + ''.join(f'<li>{i}</li>' for i in items) + f'</{tag}>', c))
        elif n in ('p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
            h = inline(c).strip()
            if re.fullmatch(r'(\s|<br>)*', h):
                continue
            align = (c.get('align') or '').lower()
            blocks.append(('p', h, c, align))


walk(soup.body)


def text_of(h):
    return html.unescape(re.sub(r'<[^>]+>', '', h)).strip()


def squash(s):
    return re.sub(r'[\s\.]', '', s).upper()


CH_RE = re.compile(r'^([IVXХІ]+)\s*[–\-—]?\s*БОБ$')
SEC_RE = re.compile(r'^(\d+\.\d+)\s*[–\-—]?\s*§')

ROMAN = {'I': 1, 'V': 5, 'X': 10}


def roman(s):
    s = s.replace('Х', 'X').replace('І', 'I')
    tot = 0
    for i, ch in enumerate(s):
        v = ROMAN[ch]
        nxt = ROMAN[s[i + 1]] if i + 1 < len(s) else 0
        tot += -v if v < nxt else v
    return tot


parts = []
cur = None
started = False
i = 0
sec_n = 0
while i < len(blocks):
    b = blocks[i]
    kind, h = b[0], b[1]
    t = text_of(h)
    sq = squash(t)
    if not started:
        if sq == 'СЎЗБОШИ':
            started = True
        else:
            i += 1
            continue
    if kind == 'p' and sq in ('МУНДАРИЖА',):
        break
    if kind == 'p' and sq in ('СЎЗБОШИ', 'КИРИШ', 'ФОЙДАЛАНИЛГАНАДАБИЁТЛАР'):
        ids = {'СЎЗБОШИ': 'suzboshi', 'КИРИШ': 'kirish', 'ФОЙДАЛАНИЛГАНАДАБИЁТЛАР': 'adabiyotlar'}
        titles = {'СЎЗБОШИ': 'Сўзбоши', 'КИРИШ': 'Кириш', 'ФОЙДАЛАНИЛГАНАДАБИЁТЛАР': 'Фойдаланилган адабиётлар'}
        cur = {'id': ids[sq], 'label': '', 'title': titles[sq], 'html': [], 'secs': []}
        parts.append(cur)
        i += 1
        continue
    m = CH_RE.match(t.replace(' ', ' ').strip()) if kind == 'p' else None
    if m:
        n = roman(m.group(1))
        # collect title paragraphs: following uppercase short paragraphs
        title_parts = []
        j = i + 1
        while j < len(blocks) and blocks[j][0] == 'p':
            tt = text_of(blocks[j][1])
            if SEC_RE.match(tt) or len(tt) > 160 or tt != tt.upper() or not tt:
                break
            title_parts.append(tt)
            j += 1
        title = ' '.join(title_parts).strip()
        title = title[0] + title[1:].lower() if title else f'{n}-боб'
        cur = {'id': f'bob-{n}', 'label': f'{m.group(1).replace("Х", "X")}–БОБ', 'title': title, 'html': [], 'secs': []}
        parts.append(cur)
        i = j
        continue
    sm = SEC_RE.match(t) if kind == 'p' else None
    if sm and cur is not None and len(t) < 300:
        sec_n += 1
        sid = 's' + sm.group(1).replace('.', '-')
        if any(s['id'] == sid for s in cur['secs']):
            sid += f'-{sec_n}'
        cur['secs'].append({'id': sid, 'title': t})
        cur['html'].append(f'<h3 id="{sid}">{h}</h3>')
        i += 1
        continue
    if cur is None:
        i += 1
        continue
    if kind == 'p':
        align = b[3] if len(b) > 3 else ''
        cls = ''
        if align == 'center':
            cls = ' class="c"'
        # Short bold-only paragraphs become sub-headings
        if re.fullmatch(r'<b>[^<]{3,140}</b>', h) and align != 'justify':
            cur['html'].append(f'<h4>{h[3:-4]}</h4>')
        else:
            cur['html'].append(f'<p{cls}>{h}</p>')
    else:
        cur['html'].append(h)
    i += 1

for p in parts:
    p['html'] = '\n'.join(p['html'])

# copy used images
used = set(re.findall(r'src="img/([^"]+)"', ''.join(p['html'] for p in parts)))
for name in used:
    shutil.copy(os.path.join(srcdir, name), os.path.join(OUT, 'img', name))

json.dump(parts, open(os.path.join(OUT, 'parts.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('parts', len(parts), 'images', len(used))
for p in parts:
    print(p['id'], p['label'], p['title'][:70], len(p['secs']), len(p['html']))
