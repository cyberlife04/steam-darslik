"""Pack chapter images into per-chapter JS files (p/<chapter>.js) and point <img> tags at them."""
import re, os, sys, base64, shutil

SRC, DST = sys.argv[1], sys.argv[2]
os.makedirs(os.path.join(DST, 'p'))
shutil.copytree(os.path.join(SRC, 'css'), os.path.join(DST, 'css'))
shutil.copytree(os.path.join(SRC, 'js'), os.path.join(DST, 'js'))
s = open(os.path.join(SRC, 'index.html'), encoding='utf-8').read()


def pack(m):
    cid, body = m.group(1), m.group(2)
    ids = list(dict.fromkeys(re.findall(r'src="i/(\d+)\.png"', body)))
    if ids:
        entries = []
        for i in ids:
            b = base64.b64encode(open(os.path.join(SRC, 'i', f'{i}.png'), 'rb').read()).decode()
            entries.append(f'"{i}":"data:image/png;base64,{b}"')
        open(os.path.join(DST, 'p', f'{cid}.js'), 'w').write('window.IMG({' + ',\n'.join(entries) + '});\n')
    body = re.sub(r'src="i/(\d+)\.png"', r'data-i="\1"', body)
    attr = ' data-pack' if ids else ''
    return f'<section class="ch" id="c-{cid}"{attr} hidden>{body}</section>'


s = re.sub(r'<section class="ch" id="c-([^"]+)" hidden>(.*?)</section>', pack, s, flags=re.S)
open(os.path.join(DST, 'index.html'), 'w', encoding='utf-8').write(s)
print('packs', len(os.listdir(os.path.join(DST, 'p'))))
