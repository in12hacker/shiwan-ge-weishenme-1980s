from pathlib import Path
import re,html
from reader1573 import decode,encode,sha,section,plain
V='物理_1';K='《十万个为什么》'+V
L=Path('电子版/data/vols')/(V+'.js');B=Path('电子版/export/books')/(V+'.html');P=lambda n:Path('电子版/export')/V/f'{n:03}.html';F=Path('电子版/data/illus.js')
HIST={
63:('physics1-063-hollow-stem-original.webp','5efc235927942b815ebec90ebd524a001985caa2bbc27bc0f699c3058cbe05de',251,547,110,7,'原书印110竹秆与麦秆的空心组织历史形态示意，非定量力学试验。'),
71:('physics1-071-bubbles-original.webp','0fdf1da387370b02d66296bca377c340579975aab23afa8f2c52d5a8fe8d8e0e',573,468,126,4,'原书普通泡泡历史场景，非制作说明，泡泡液不要入口。')}
def update(get):
 out={}
 def save(p,b):
  if b!=get(p):out[p]=b
 b=get(F);reg=decode(b);vol=decode(get(L));book=get(B).decode()
 for n,(name,sig,w,h,page,anchor,cap) in HIST.items():
  assert sha(get(Path('电子版/assets/supplement-figures')/name))==sig
  q=next(x for x in vol['articles'] if x['n']==n);assert len(q['paras'])==(7 if n==63 else 6)
  fig=f'<figure data-after-paragraph="{anchor}"><img src="../../assets/supplement-figures/{name}" width="{w}" height="{h}" loading="lazy" alt="{html.escape(cap,quote=True)}"><figcaption>{html.escape(cap)} · 原页第 {page} 页</figcaption></figure>'
  def fix(s):
   old=[x[0] for x in re.finditer(r'<figure\b.*?</figure>',s,re.S) if name in x[0]];assert len(old)<=1
   if old:
    if old[0]!=fig:
     assert 'data-new-illustration' in old[0] and ('data-after-paragraph="'+str(anchor)+'"' in old[0] or (n==63 and 'data-after-paragraph="6"' in old[0]))
     s=s.replace(old[0],fig,1)
   else:
    ps=[x for x in re.finditer(r'<p\b[^>]*>.*?</p>',s,re.S) if plain(x[0])==q['paras'][anchor-1]]
    assert len(ps)==1;s=s[:ps[0].end()]+'\n'+fig+s[ps[0].end():]
   assert s.count(fig)==1 and s.count(name)==1
   return s
  p=P(n);save(p,fix(get(p).decode()).encode());book,c=re.subn(section(n),lambda x:fix(x[0]),book,flags=re.S);assert c==1
  entry={'src':'assets/supplement-figures/'+name,'page':page,'caption':cap,'reviewedCaption':True}
  figs=reg[K].setdefault(str(n),[]);old=[x for x in figs if Path(x['src']).name==name];assert old in ([],[entry])
  if not old:figs.append(entry)
 save(F,encode(b,reg));save(B,book.encode());return out
