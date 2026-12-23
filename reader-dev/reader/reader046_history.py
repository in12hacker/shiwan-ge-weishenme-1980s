from pathlib import Path
import re
from reader1573 import decode,encode,sha,section,plain
V='物理_1';K='《十万个为什么》'+V;N=46
HIST='tumbler.webp';HIST_PATH=Path('电子版/assets/supplement-figures')/HIST;HIST_SHA='22efce112b8608cd90f1dffa099b58facbdd2c18c601eeb1fe3c4801b47adf22'
CAP='原书印79不倒翁的低重心和接触支点历史示意，非测量或玩具制作说明。'
FIG='<figure data-after-paragraph="4"><img src="../../assets/supplement-figures/'+HIST+'" width="520" height="330" loading="lazy" alt="'+CAP+'"><figcaption>'+CAP+' · 原页第 79 页</figcaption></figure>'
L=Path('电子版/data/vols')/(V+'.js');B=Path('电子版/export/books')/(V+'.html');P=Path('电子版/export')/V/'046.html';F=Path('电子版/data/illus.js')
def update(get):
 assert sha(get(HIST_PATH))==HIST_SHA
 out={}
 def save(p,b):
  if b!=get(p):out[p]=b
 q=next(x for x in decode(get(L))['articles'] if x['n']==N);assert len(q['paras'])==5
 def fix(s):
  old=[x[0] for x in re.finditer(r'<figure\b.*?</figure>',s,re.S) if HIST in x[0]];assert len(old)<=1
  if old:
   if old[0]!=FIG:
    assert 'data-new-illustration' in old[0] and 'data-after-paragraph="4"' in old[0];s=s.replace(old[0],FIG,1)
  else:
   ps=[x for x in re.finditer(r'<p\b[^>]*>.*?</p>',s,re.S) if plain(x[0])==q['paras'][3]]
   assert len(ps)==1;s=s[:ps[0].end()]+'\n'+FIG+s[ps[0].end():]
  assert s.count(FIG)==1 and s.count(HIST)==1
  return s
 save(P,fix(get(P).decode()).encode());b,n=re.subn(section(N),lambda x:fix(x[0]),get(B).decode(),flags=re.S);assert n==1;save(B,b.encode())
 b=get(F);reg=decode(b);figs=reg[K]['46'];entry={'src':'assets/supplement-figures/'+HIST,'page':79,'caption':CAP,'reviewedCaption':True}
 old=[x for x in figs if Path(x['src']).name==HIST];assert old in ([],[entry])
 assert len([x for x in figs if Path(x['src']).name=='physics1-046-paper-p079-tumbler-observation-historical.png'])==1
 if not old:figs.append(entry)
 save(F,encode(b,reg));return out
