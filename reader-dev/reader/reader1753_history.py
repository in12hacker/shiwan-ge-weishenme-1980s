from pathlib import Path
import re
import reader1573 as m
sha=m.sha
V='物理_2';K='《十万个为什么》'+V;F=Path('电子版/data/illus.js');B=Path('电子版/export/books')/(V+'.html');L=Path('电子版/data/vols')/(V+'.js');P=lambda n:Path('电子版/export')/V/f'{n:03}.html'
def update(get):
 import html as ht
 out={}
 def save(p,b):
  if b!=get(p):out[p]=b
 raw=get(F);reg=m.decode(raw);book=get(B).decode()
 volraw=get(L);vol=m.decode(volraw);q49=next(q for q in vol['articles'] if q['n']==49)
 assert q49['author'] in ('山边石》','张秉德')
 q49['author']='张秉德';save(L,m.encode(volraw,vol))
 def fix49(s):
  old='<div class="author">（山边石》）</div>';new='<div class="author">（张秉德）</div>'
  assert s.count(old)+s.count(new)==1;return s.replace(old,new,1)
 save(P(49),fix49(get(P(49)).decode()).encode());book,k=re.subn(m.section(49),lambda z:fix49(z[0]),book,flags=re.S);assert k==1
 name='physics2-046-basin-original.webp';cap='原书印68历史盆与水面光学示意，非实测或进行水边观察的建议。'
 assert sha(get(Path('电子版/assets/supplement-figures')/name))=='5028be816f9a4f37b40bca9334017e5ef5f2fe3425bcda31c4f7a8bec1f42037'
 q=next(x for x in vol['articles'] if x['n']==46);assert len(q['paras'])==7
 fig=f'<figure data-after-paragraph="6"><img src="../../assets/supplement-figures/{name}" width="572" height="341" loading="lazy" alt="{ht.escape(cap)}"><figcaption>{ht.escape(cap)} · 原页第 68 页</figcaption></figure>'
 def restore(s):
  old=[x[0] for x in re.finditer(r'<figure\b.*?</figure>',s,re.S) if name in x[0]];assert len(old)<=1
  if old:
   if old[0]!=fig:
    assert 'data-new-illustration' in old[0] and 'data-after-paragraph="6"' in old[0];s=s.replace(old[0],fig,1)
  else:
   ps=[x for x in re.finditer(r'<p\b[^>]*>.*?</p>',s,re.S) if m.plain(x[0])==q['paras'][5]];assert len(ps)==1;s=s[:ps[0].end()]+'\n'+fig+s[ps[0].end():]
  assert s.count(name)==1 and s.count(fig)==1;return s
 save(P(46),restore(get(P(46)).decode()).encode());book,k=re.subn(m.section(46),lambda z:restore(z[0]),book,flags=re.S);assert k==1
 entry={'src':'assets/supplement-figures/'+name,'page':68,'caption':cap,'reviewedCaption':True};figs=reg[K].setdefault('46',[]);old=[x for x in figs if Path(x['src']).name==name];assert old in ([],[entry])
 if not old:figs.append(entry)
 save(F,m.encode(raw,reg));save(B,book.encode());return out
