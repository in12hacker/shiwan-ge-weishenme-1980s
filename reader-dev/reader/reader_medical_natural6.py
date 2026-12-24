from pathlib import Path
import re,html as ht
import reader1573 as m
spec={'医学_1':(59,90,94,108,136),'医学_2':(61,)}
B=lambda v:Path('电子版/export/books')/(v+'.html')
P=lambda v,n:Path('电子版/export')/v/f'{n:03}.html'
def update(get,ms,gs):
 allowed={f'{v}/{n:03}' for v,ids in spec.items() for n in ids}
 assert len(ms)==6 and {r['key'] for r in ms}==allowed==set(gs)
 out={};books={v:get(B(v)).decode() for v in spec}
 for r in ms:
  n=r['id'];v=r['volume'];g=gs[r['key']];name=f"review-{Path(r['path']).stem}-{r['sha256'][:12]}.webp"
  assert r['source']==g['source'] and r['source_label']==g['source_label'] and r.get('sources_additional')==g.get('sources_additional')
  tag='data-natural-physiology-note'
  extra=f'<br><span {tag}=""><strong>自然生理补充：</strong>{ht.escape(g["modern"],quote=False)}</span>'
  def add(s):
   hits=[x for x in re.finditer(r'<figure\b[^>]*data-mechanism-reviewed[^>]*>[\s\S]*?</figure>',s) if name in x[0]];assert len(hits)==1,(v,n,'approved figure')
   x=hits[0];f=x[0]
   if tag in f:assert f.count(extra)==1;return s
   assert f.count('</p></div><figcaption>')==1
   f2=f.replace('</p></div><figcaption>',extra+'</p></div><figcaption>',1)
   return s[:x.start()]+f2+s[x.end():]
  p=P(v,n);s=get(p).decode();z=add(s)
  if z!=s:out[p]=z.encode()
  books[v],k=re.subn(m.section(n),lambda z:add(z[0]),books[v],flags=re.S);assert k==1
 for v,book in books.items():
  if book.encode()!=get(B(v)):out[B(v)]=book.encode()
 return out
