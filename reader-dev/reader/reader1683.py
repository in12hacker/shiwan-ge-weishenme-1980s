from pathlib import Path
import re,html
from reader1573 import decode,encode,sha,section,plain
V='物理_1';K='《十万个为什么》'+V
L=Path('电子版/data/vols')/(V+'.js');B=Path('电子版/export/books')/(V+'.html');P=lambda n:Path('电子版/export')/V/f'{n:03}.html';S=Path('电子版/data/search.js')
SPEC={
95:[(5,'8ba3b54e987203d71fff1dbb1525a13202ec93257683ab06d82749a55ce89447','编钟用不同钟体发出不同音调。观察专业乐器的声音或科学示意就能理解振动频率，不必敲击易碎杯碗做实验。普通容器的音调会受形状、材料、振动方式和其中液体的影响。'),(6,'a352fb238242cc0018b7e5d02d690b9ebe40b2939e9caa82bffdc6196ab2bf06','杯壁振动时会带动一部分水一起运动；同样杯子的敲击音随水量增加通常变低，而不是变高。共鸣空气发出的音调则可能有不同变化。两种发声方式不能混为一谈，也不能把理想规律当作所有器物的精确音高公式。'),(8,'92578bef47f52516cd2ec4985d1c960d8072552455aeaa9f2f384a03a9c8de9b','欣赏编钟、音乐演奏或科学示意，就能体会不同振动频率带来的丰富音调。不要自行敲击易碎杯碗。')],
99:[(0,'454e9abbd768bdfa91b0917441c968ffafed5d1dc5e1911358b4431540fb156a','一件物体突然破裂或空气突然振动时，可能发出短促的响声。这类声音可以从自然现象或录音了解，不要比赛吹气球至破裂。')],
100:[(0,'970eedf5f41f9856164c128d3c24053036229a354288cdc6affe2c4830f91fd1','不同的空腔可以突出周围声音中的某些频率，让原本很轻的声音变得容易听见。容器本身未必是发声源，也不需要把耳朵靠近热水瓶或玻璃器具。'),(5,'9750a09089896290645c088c91a5741ef9e256bffdb2bd083a88365670418d9f','空腔可以对某些声音频率产生较强的共鸣。细长空气柱和具有大腔、窄口的容器可能适用不同的声学模型；实际结果还与形状、开口及边界条件有关，不能用单一长度公式解释所有容器的音调。'),(7,'0e62f5c4f04ccd7fbda1b8a704e58431e7d9bfa56aedcb2e79e2fe27bb1ca7fd','共鸣会随空腔形状及周围声音变化，却不能单凭听到的声音判断容器是否破损或安全。怀疑热水瓶或玻璃容器受损时，不要靠近耳朵检查，由成人按正规方法处理。')]}
def update(get):
 out={}
 def save(p,b):
  if b!=get(p):out[p]=b
 b=get(L);obj=decode(b);sr=decode(get(S));assert len(sr)==1918;book=get(B).decode()
 pool=decode(get(Path('kids-stage-pool.js')));legacy=decode(get(Path('kids-article-pool.js')))
 for n,targets in SPEC.items():
  q=next(q for q in obj['articles'] if q['n']==n);maps={}
  assert not q.get('publicArchiveOnly') and not q.get('publicSafeView') and not any(t.get('speakOnly') for t in q['notes'])
  assert len(q['paras'])=={95:9,99:3,100:8}[n]
  assert [k for k,v in pool.items() if any(x[1:3]==[K,n] for x in v)]==(['school','teen'] if n==99 else [])
  assert not any(x[1:3]==[K,n] for x in legacy)
  row=[t for t in sr if t[0]==K and t[4]==n];assert len(row)==1;row=row[0]
  for i,sig,safe in targets:
   old=q['paras'][i];assert old==safe or sha(old.encode())==sig,(n,i)
   if old!=safe:
    assert row[3].count(old)==1;row[3]=row[3].replace(old,safe,1);q['paras'][i]=safe;q['chars']+=len(safe)-len(old);q['anchors'][i]={};q['py'][i]=''
   maps[sig]=safe
  def fix(s):
   s=re.sub(r'<p\b[^>]*>.*?</p>',lambda m:'<p data-modern-science-projection="modern-reading">'+html.escape(maps[sha(plain(m[0]).encode())])+'</p>' if sha(plain(m[0]).encode()) in maps else m[0],s,flags=re.S)
   assert all(s.count(x)==1 for x in maps.values())
   return s
  p=P(n);save(p,fix(get(p).decode()).encode());book,c=re.subn(section(n),lambda x:fix(x[0]),book,flags=re.S);assert c==1
 save(L,encode(b,obj));save(B,book.encode());save(S,encode(get(S),sr));return out
