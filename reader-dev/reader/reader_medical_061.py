from pathlib import Path
import re
import reader1573 as m,apply_reviewed_batch as h
V='医学_1';P=Path('电子版/export')/V/'061.html';B=Path('电子版/export/books')/(V+'.html');L=Path('电子版/data/vols')/(V+'.js')
def update(get,main,guide,review):
 assert main['key']==guide['key']=='医学_1/061' and len(review)==1 and review[0]['sha256']==main['sha256'] and review[0]['verdict']=='PASS'
 q=next(x for x in m.decode(get(L))['articles'] if x['n']==61);assert len(q['paras'])==5 and q['title']==main['title']==guide['title']
 assert main['source']==guide['source'] and main['source_label']==guide['source_label'] and main.get('sources_additional')==guide.get('sources_additional')
 out={};name=f"review-{Path(main['path']).stem}-{main['sha256'][:12]}.webp"
 extra='<br><span data-natural-physiology-note=""><strong>自然生理补充：</strong>'+h.esc(guide['modern'])+'</span>'
 def edit(s):
  hits=[x for x in re.finditer(r'<figure\b[^>]*data-mechanism-reviewed[^>]*>[\s\S]*?</figure>',s) if name in x[0]];assert len(hits)==1
  x=hits[0];f=x[0];assert f.count('data-after-paragraph="5"')==1
  if 'data-natural-physiology-note' in f:assert f.count(extra)==1;return s
  assert f.count('</p></div><figcaption>')==1
  f=f.replace('</p></div><figcaption>',extra+'</p></div><figcaption>',1)
  return s[:x.start()]+f+s[x.end():]
 s=get(P).decode();z=edit(s)
 if z!=s:out[P]=z.encode()
 bk=get(B).decode();z,k=re.subn(m.section(61),lambda x:edit(x[0]),bk,flags=re.S);assert k==1
 if z!=bk:out[B]=z.encode()
 return out
