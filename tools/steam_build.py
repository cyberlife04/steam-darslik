"""Insert the STEAM methodology part and per-chapter STEAM sections into the parts list."""
import html
from steam_data import INTRO_TITLE, INTRO, CH

e = html.escape
LETTERS = [('s', 'S', 'Табиий фанлар (Science)'), ('t', 'T', 'Технология (Technology)'),
           ('e', 'E', 'Муҳандислик (Engineering)'), ('a', 'A', 'Санъат ва дизайн (Art)'),
           ('m', 'M', 'Математика (Mathematics)')]


def intro_part():
    body, secs = [], []
    for sid, title, paras in INTRO:
        secs.append({'id': sid, 'title': title})
        body.append(f'<h3 id="{sid}">{e(title)}</h3>')
        body += [f'<p>{e(p)}</p>' for p in paras]
    body.insert(0, '<div class="steam-flag">' + ''.join(
        f'<span class="L-{L}"><b>{L}</b>{e(name.split(" (")[0])}</span>' for _, L, name in LETTERS) + '</div>')
    return {'id': 'steam', 'label': 'Методика', 'title': INTRO_TITLE, 'html': '\n'.join(body), 'secs': secs}


def chapter_block(n):
    d = CH[n]
    sid = f'st-{n}'
    h = [f'<div class="steam"><h3 id="{sid}">{n}.S–§. STEAM бўлими</h3>',
         '<h4>STEAM топшириқлари</h4><div class="tasks">']
    for k, L, name in LETTERS:
        h.append(f'<div class="task L-{L}"><b>{L}</b><div><small>{e(name)}</small>{e(d[k])}</div></div>')
    h.append('</div>')
    h.append(f'<h4>Мини лойиҳа</h4><p class="proj">{e(d["proj"])}</p>')
    h.append('<h4>Қиёсий таҳлил</h4><div class="scroll"><table class="tb cmp"><tr><td>Жиҳат</td><td>Анъанавий ёндашув</td><td>Хорижий тажриба (намуна)</td><td>STEAM ёндашуви</td></tr>')
    for row in d['cmp']:
        h.append('<tr>' + ''.join(f'<td>{e(c)}</td>' for c in row) + '</tr>')
    h.append('</table></div>')
    h.append(f'<h4>Ўз‑ўзини текшириш</h4><form class="quiz" data-keep-form>')
    for qi, (q, opts, ans) in enumerate(d['quiz']):
        r = (n + qi) % len(opts)
        order = list(range(len(opts)))[r:] + list(range(len(opts)))[:r]
        h.append(f'<fieldset><legend>{qi + 1}. {e(q)}</legend>')
        for oi in order:
            ok = ' data-ok' if oi == ans else ''
            h.append(f'<label><input type="radio" name="q{n}-{qi}"{ok}> {e(opts[oi])}</label>')
        h.append('</fieldset>')
    h.append('<div class="qbar"><button type="submit" class="btn">Текшириш</button><button type="reset" class="btn o">Қайтадан</button><span class="qres" aria-live="polite"></span></div></form></div>')
    return sid, '\n'.join(h)


def apply(parts):
    out = []
    for p in parts:
        if p['id'].startswith('bob-'):
            n = int(p['id'][4:])
            sid, block = chapter_block(n)
            p['html'] += '\n' + block
            p['secs'].append({'id': sid, 'title': f'{n}.S–§. STEAM бўлими'})
        out.append(p)
        if p['id'] == 'kirish':
            out.append(intro_part())
    return out
