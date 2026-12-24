from pathlib import Path
import re
import reader1573 as m
V='医学_1';B=Path('电子版/export/books')/(V+'.html');P=lambda n:Path('电子版/export')/V/f'{n:03}.html'
def update(get,ms,gs):
 import html as ht
 out={};book=get(B).decode()
 assert {r['id'] for r in ms}=={48,67,73,76,83,85,88,92,135} and {r['key'] for r in ms}==set(gs)
 for r in ms:
  n=r['id'];g=gs[r['key']];name=f"review-{Path(r['path']).stem}-{r['sha256'][:12]}.webp"
  assert r['source']==g['source'] and r['source_label']==g['source_label'] and r.get('sources_additional')==g.get('sources_additional')
  tag='data-natural-physiology-note'
  extra=f'<br><span {tag}=""><strong>自然生理补充：</strong>{ht.escape(g["modern"],quote=False)}</span>'
  def add(s):
   hits=[x for x in re.finditer(r'<figure\b[^>]*data-mechanism-reviewed[^>]*>[\s\S]*?</figure>',s) if name in x[0]]
   assert len(hits)==1,(n,'approved figure')
   x=hits[0];f=x[0]
   if tag in f:assert f.count(extra)==1;return s
   assert f.count('</p></div><figcaption>')==1
   f2=f.replace('</p></div><figcaption>',extra+'</p></div><figcaption>',1)
   return s[:x.start()]+f2+s[x.end():]
  p=P(n);s=get(p).decode();z=add(s)
  if z!=s:out[p]=z.encode()
  book,k=re.subn(m.section(n),lambda z:add(z[0]),book,flags=re.S);assert k==1
 if book.encode()!=get(B):out[B]=book.encode()
 return out
