"""Rename images to short sequential PNG names (i/N.png)."""
import re, os, sys
from PIL import Image
OUT = sys.argv[1]
s = open(os.path.join(OUT, 'index.html'), encoding='utf-8').read()
names = []
def rep(m):
    n = m.group(1)
    if n not in names:
        names.append(n)
    return f'src="i/{names.index(n) + 1}.png"'
s = re.sub(r'src="img/([^"]+)"', rep, s)
os.makedirs(os.path.join(OUT, 'i'), exist_ok=True)
for k, n in enumerate(names, 1):
    im = Image.open(os.path.join(OUT, 'img', n))
    im = im.convert('RGBA') if ('transparency' in im.info or im.mode in ('RGBA', 'LA', 'P')) else im.convert('RGB')
    im.save(os.path.join(OUT, 'i', f'{k}.png'))
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(s)
print('images', len(names))
