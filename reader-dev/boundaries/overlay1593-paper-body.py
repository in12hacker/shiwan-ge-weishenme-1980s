#!/usr/bin/env python3
"""Pure stored-overlay refinement for 1593. Use after review images are composed."""
from pathlib import Path
import runpy,re,json,hashlib
H=Path(__file__).resolve().parent
P=runpy.run_path(str(H/'apply-confirmed-body-1593-1603.py'),run_name='book_boundary1593')
# Reader projection paragraphs are untouched by the three specific paper operations; permit that known attr and then prove byte identity.
P['process_paras'].__globals__['ORN']=re.compile(r'<p((?: data-anchors="[^"]*")?)(?: data-modern-science-projection="modern-reading")?>(.*?)</p>',re.S)
V='物理_1'; IDS=(3,5,8); EXPECTED={3:(5,6),5:(8,9),8:(8,9)}
BOOK=Path(f'电子版/export/books/{V}.html'); VOL=Path(f'电子版/data/vols/{V}.js');SEARCH=Path('电子版/data/search.js')
KIDS=Path('电子版/assets/kids-answer.js')
def single(n):return Path(f'电子版/export/{V}/{n:03}.html')
def sha(b):return hashlib.sha256(b).hexdigest()
def approved_figure(z):
 return list(re.finditer(r'<figure(?=[^>]*\bdata-mechanism-reviewed\b)(?=[^>]*\bdata-new-illustration\b)[^>]*>.*?</figure>',z,re.S))
def adjust(z,n,required):
 old,new=EXPECTED[n];ms=approved_figure(z)
 if not ms:
  assert not required,('reviewed image not present',n)
  return z
 assert len(ms)==1,(n,len(ms));m=ms[0];fig=m.group(0)
 a=re.search(r'data-after-paragraph="(\d+)"',fig);assert a and int(a[1]) in (old,new)
 assert fig.count('data-after-paragraph=')==1
 newfig=fig[:a.start(1)]+str(new)+fig[a.end(1):]
 assert re.sub(r'data-after-paragraph="\d+"','',newfig,1)==re.sub(r'data-after-paragraph="\d+"','',fig,1)
 return z[:m.start()]+newfig+z[m.end():]
def update(base,require_reviewed=True):
 """base(Path)->bytes; output only {Path:bytes} changed. No filesystem mutation."""
 keys=[VOL,BOOK,SEARCH,*[single(n) for n in IDS]]
 b={p:base(p) for p in keys};assert all(isinstance(x,bytes) for x in b.values())
 f={str(p):v.decode() for p,v in b.items()}
 # Existing helper reuses original ruby/pinyin and body search. No scientific asset or source metadata touched.
 out=P['transform'](f,1593,lambda n:str(single(n)),str(VOL),str(BOOK),str(SEARCH))
 _,a,_=P['jsread'](f[str(VOL)]);_,z,_=P['jsread'](out[str(VOL)])
 aa={x['n']:x for x in a['articles']};zz={x['n']:x for x in z['articles']}
 for n in IDS:
  old,new=EXPECTED[n];assert len(aa[n]['paras']) in (old,new) and len(zz[n]['paras'])==new
  k=str(single(n));out[k]=adjust(out[k],n,require_reviewed)
  bk=str(BOOK);i,j,s=P['section'](out[bk],n);out[bk]=out[bk][:i]+adjust(s,n,require_reviewed)+out[bk][j:]
  bsec=P['section'](f[bk],n)[2];asec=P['section'](out[bk],n)[2]
  for previous,later in [(f[k],out[k]),(bsec,asec)]:
   # Full reviewed figure content/credit/image remains byte equal after excluding the single placement number.
   f1,f2=approved_figure(previous),approved_figure(later);assert len(f1)==len(f2)
   if f1:assert re.sub(r'data-after-paragraph="\d+"','',f1[0][0],1)==re.sub(r'data-after-paragraph="\d+"','',f2[0][0],1)
   assert re.findall(r'<p data-modern-science-projection="modern-reading">.*?</p>',previous,re.S)==re.findall(r'<p data-modern-science-projection="modern-reading">.*?</p>',later,re.S)
   # Keep all historical/source image paths and page safety markers intact.
   assert re.findall(r'<img\b[^>]*src="([^"]+)"',previous)==re.findall(r'<img\b[^>]*src="([^"]+)"',later)
   assert re.findall(r'<div class="body"[^>]*>',previous)==re.findall(r'<div class="body"[^>]*>',later)
 return {p:s.encode() for p in keys if (s:=out[str(p)]).encode()!=b[p]}
