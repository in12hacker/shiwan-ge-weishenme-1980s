import re,html
from pathlib import Path
from reader1573 import decode,encode,sha,section,plain
V='物理_1';K='《十万个为什么》'+V
L=Path('电子版/data/vols')/(V+'.js');B=Path('电子版/export/books')/(V+'.html');P=lambda n:Path('电子版/export')/V/f'{n:03}.html'
S=Path('电子版/data/search.js');F=Path('电子版/data/illus.js')
BLOCK='p023_0.jpg';PHOTO=Path('电子版/assets/illus')/V/BLOCK;SHA='0085a7abc4b9ef9409a81840bd486c001c8b45eb1c8c7fec681898f884d6cc58'
SPEC={5:[(5,'4362359ac16795418d1c9053a3697ff7af37afc3511bbe22fa9fe99ad40e60b7','提高摄影机的拍摄速度，就能在同一段真实时间里留下更多画面。按照普通播放速度呈现这些画面，原本很快的动作就好像慢了下来。科学研究可借高速影像观察水滴碰到表面后的变化、飞虫的翅膀等现象。慢镜头拉长的是播放时间，并没有改变真实时间。原书涉及的专业高危影像研究案例只作历史档案，不需要模仿。')],
12:[(1,'22f79911e05e1706fec50d508227e59eea67e9aac75d087b51f6e09a75f982ba','原书的问题与回答来自当时的车辆背景，不能当作现代车辆的制动知识。现代普通汽车的行车制动系统作用于所有车轮，而不是只制动某一组车轮。'),(3,'ba573ec17327f00f11de7729615351e1ffa2e697b899734fd9f3b3afc96775bd','车辆减速时有惯性，轮胎与地面的作用力使它减速，车辆前后的载荷也会发生变化。制动系统与车辆安全相关，需要根据整体系统设计，而不能只看哪个轮子是驱动轮。'),(4,'233cc644a8787007c8fabc55e6cee1cbac32e32a07b13e8e59e87b9876e3a6cd','现代车辆的行车制动由多个车轮共同承担，和停车后使用的驻车制动不是一个概念。不同车辆的结构和道路情况各有差别。'),(5,'1efeb4e20d4c2dc90095ba7725cd673e240cdd63f2c182926462fc5f29ed2555','因此不能套用旧书只制动后轮的说法。这里学习的是惯性、摩擦与受力；儿童不要骑车或乘车进行任何制动试验。')]}
def update(get):
 out={}
 def save(p,b):
  if b!=get(p):out[p]=b
 b=get(L);obj=decode(b);sr=decode(get(S));assert len(sr)==1918;book=get(B).decode()
 for n,spec in SPEC.items():
  q=next(q for q in obj['articles'] if q['n']==n);assert not any(x.get('speakOnly') for x in q['notes']);row=[x for x in sr if x[0]==K and x[4]==n];assert len(row)==1;row=row[0];maps={}
  for i,sig,safe in spec:
   old=q['paras'][i];assert old==safe or sha(old.encode())==sig
   if old!=safe:
    assert row[3].count(old)==1;row[3]=row[3].replace(old,safe,1);q['paras'][i]=safe;q['chars']+=len(safe)-len(old);q['anchors'][i]={};q['py'][i]=''
   maps[sig]=safe
  def fix(s):
   s=re.sub(r'<p\b[^>]*>.*?</p>',lambda m:'<p data-modern-science-projection="modern-reading">'+html.escape(maps[sha(plain(m[0]).encode())])+'</p>' if sha(plain(m[0]).encode()) in maps else m[0],s,flags=re.S)
   assert all(s.count(x)==1 for x in maps.values())
   if n==12:
    s,k=re.subn(r'<figure\b[^>]*>[^<]*<img\b[^>]*'+BLOCK+r'[^>]*>.*?</figure>','',s,flags=re.S);assert k<=1 and BLOCK not in s
   return s
  g=P(n);save(g,fix(get(g).decode()).encode());book,k=re.subn(section(n),lambda m:fix(m[0]),book,flags=re.S);assert k==1
 save(L,encode(b,obj));save(B,book.encode());save(S,encode(get(S),sr))
 b=get(F);ill=decode(b);ill[K]['12']=[x for x in ill[K]['12'] if Path(x['src']).name!=BLOCK];save(F,encode(b,ill))
 x=get(PHOTO);assert x is None or sha(x)==SHA
 if x is not None:out[PHOTO]=None
 return out
