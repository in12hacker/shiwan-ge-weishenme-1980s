from pathlib import Path
import re
import reader1573 as m
sha=m.sha
V='物理_2';K='《十万个为什么》'+V;F=Path('电子版/data/illus.js');B=Path('电子版/export/books')/(V+'.html');P=lambda n:Path('电子版/export')/V/f'{n:03}.html'
def update(get):
 raw=get(F);reg=m.decode(raw);rows=reg[K]['39'];fn='p056_0.jpg';hit=[x for x in rows if Path(x['src']).name==fn]
 assert sha(get(Path('电子版/assets/illus')/V/fn))=='e7f9bbb161d8bf606655200c9bbd2858f47b30c4999c3e502c314f13ac1b2a2f'
 def remove(t):
  if not hit:assert fn not in t;return t
  z=re.search(r'<div class="figs"><h2>本篇插图 · (\d+) 幅</h2>([\s\S]*?)</div>',t);assert z
  pat=r'<figure\b[^>]*>\s*<img\b[^>]*'+re.escape(fn)+r'"[^>]*>\s*<figcaption>.*?</figcaption>\s*</figure>'
  assert len(hit)==1 and int(z[1])==len(rows)==1
  rest,k=re.subn(pat,'',z[2],flags=re.S);assert k==1 and not rest.strip()
  return t[:z.start()]+t[z.end():]
 s=remove(get(P(39)).decode());book,k=re.subn(m.section(39),lambda z:remove(z[0]),get(B).decode(),flags=re.S);assert k==1
 if not hit:return {}
 rows.remove(hit[0]);return {P(39):s.encode(),B:book.encode(),F:m.encode(raw,reg)}
