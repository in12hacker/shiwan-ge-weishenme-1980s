from pathlib import Path
import re,html
from reader1573 import decode,encode,sha,section
V='物理_1';K='《十万个为什么》'+V
B=Path('电子版/export/books')/(V+'.html');P=lambda n:Path('电子版/export')/V/f'{n:03}.html';F=Path('电子版/data/illus.js');PHOTO=lambda n:Path('电子版/assets/illus')/V/n
BLOCKS={'p158_0.jpg':'fb1914c06952c6fcd3b9255892812c9d67f6aa59443a4efa370ab0143c13cd24','p158_1.jpg':'b96699fb0c5f0f347176ab116d1ea746f99ccdb760c9a8c0954310f1540cd7e7'}
OLD='p156_0.jpg';OLD_SHA='2a79bba5ec66bf470c67097215a84fdf128b792e733386ff8a2a749efbd7f901'
CAP='原书历史鸟类碰撞风险示意，非实际事件照片，不作为任何操作指导。'
def update(get):
 assert sha(get(PHOTO(OLD)))==OLD_SHA
 out={}
 def save(p,b):
  if get(p)!=b:out[p]=b
 b=get(F);reg=decode(b);pics=reg[K];assert len(pics['81'])==1 and Path(pics['81'][0]['src']).name==OLD
 pics['81'][0].update(caption=CAP,reviewedCaption=True)
 before=pics['82'];assert all(Path(x['src']).name in BLOCKS for x in before);pics['82']=[]
 save(F,encode(b,reg));book=get(B).decode()
 def fix(s,n):
  panel=re.search(r'<div class="figs"><h2>本篇插图 · (\d+) 幅</h2>([\s\S]*?)</div>',s)
  if n==81:
   assert panel and int(panel[1])==1 and panel[2].count(OLD)==1
   p=re.sub(r' alt="[^"]*"',' alt="'+html.escape(CAP,quote=True)+'"',panel[0],count=1)
   p=re.sub(r'<figcaption>.*?</figcaption>','<figcaption>'+CAP+' · 原页第 156 页</figcaption>',p,flags=re.S)
   s=s[:panel.start()]+p+s[panel.end():]
  elif panel:
   figs=re.findall(r'<figure\b.*?</figure>',panel[2],re.S);assert len(figs)==int(panel[1]) and all(any(x in f for x in BLOCKS) for f in figs)
   s=s[:panel.start()]+s[panel.end():]
  if n==82:assert not any(x in s for x in BLOCKS)
  return s
 for n in (81,82):
  p=P(n);save(p,fix(get(p).decode(),n).encode());book,c=re.subn(section(n),lambda x:fix(x[0],n),book,flags=re.S);assert c==1
 save(B,book.encode())
 for name,sig in BLOCKS.items():
  p=PHOTO(name);b=get(p);assert b is None or sha(b)==sig
  if b is not None:out[p]=None
 return out
