import re,html
from pathlib import Path
from reader1573 import decode,encode,sha,section,plain
V='物理_1';K='《十万个为什么》'+V
L=Path('电子版/data/vols')/(V+'.js');B=Path('电子版/export/books')/(V+'.html');P=lambda n:Path('电子版/export')/V/f'{n:03}.html'
S=Path('电子版/data/search.js');F=Path('电子版/data/illus.js')
BLOCK='p038_0.jpg';PHOTO=Path('电子版/assets/illus')/V/BLOCK;SHA='2b07479ac6ba3ce0f950880193ef410ae304afa108fb42c263d88c7294d98284'
HIST='physics1-019-tire-original.webp';HIST_PATH=Path('电子版/assets/supplement-figures')/HIST;HIST_SHA='02ca197b4abb3c875e95f850704805f7299df1174564eaf0181754e2e78f6198'
HIST_CAP='原书印36不同轮胎胎纹的历史线描，表示外形与沟纹差别，不是湿地安全性能实测或轮胎改造指南。'
HIST_FIG='<figure data-after-paragraph="2"><img src="../../assets/supplement-figures/'+HIST+'" width="695" height="409" loading="lazy" alt="'+HIST_CAP+'"><figcaption>'+HIST_CAP+' · 原页第 36 页</figcaption></figure>'
SPEC={15:[(0,'51014936b203a950cec3fb41ceacae82994559527e3b65ee5202d3a2ce0ec3ed','把平稳行驶的列车想成一个一起运动的参考系，再想象其中有一个物体短暂悬空。地面观察者和列车里的观察者会怎样描述它的位置变化？这里只讨论思想实验，不在运行中的车辆里尝试。'),(1,'31fef28221091a95ac49bd2e95e6f21e431546ce43c3672f334af63fa72c1b5b','关键是物体原本就和列车具有相同的水平速度。我们来比较下面两种想法。'),(6,'02055fea1d6ecca70faa3a6fd6f6fe6d81cf2abecec02d1bc8b701601d0f07ca','这个结论需要匀速直线运动、水平净力可以忽略等条件。列车加速、转弯或减速时，人的身体会受到不同的力，不能套用这个结论。惯性解释的是运动状态，不是任何车辆动作的安全保证；乘车遵守安全规定，不尝试验证这些历史例子。')],
17:[(1,'4b659a2559770c4b34ff49e8b0d64e6860c4f295ae82ba9cd972e1743c4384d8','在理想化的圆周运动图中，物体的速度方向不断变化。这种变化需要一个指向圆心的合力，叫向心力。它不是一种额外的力，而是已有各个力在朝向圆心方向上的合效果。我们只在图上分析这个物理概念，不模仿原书实验。')]}
NOTES={17:('在平路稳定转弯时，所需倾角取决于速度和弯曲半径，不是越倾越好。把图中的力分成向上和向内两部分，比记一个固定角度更有用。','平路稳定转弯时，重力方向竖直，向心方向的力主要来自地面对车轮的横向作用；重力本身没有水平分力。'),18:('倾斜轨面的支持力带有朝向弯心的分量。合适的高度与弯道半径和运行速度有关，不是每个弯道一律垫高同样多。','不同实际运行速度和条件下仍可能有侧向力，轨道结构由专业人员设计，不是简单改变高度就能消除所有侧向力。')}
def update(get):
 out={}
 def save(p,b):
  if b!=get(p):out[p]=b
 b=get(L);obj=decode(b);sr=decode(get(S));assert len(sr)==1918;book=get(B).decode()
 for n in (15,17,18,19,21):
  q=next(q for q in obj['articles'] if q['n']==n);assert not any(x.get('speakOnly') for x in q['notes']);maps={}
  if n in SPEC:
   row=[x for x in sr if x[0]==K and x[4]==n];assert len(row)==1;row=row[0]
   for i,sig,safe in SPEC[n]:
    old=q['paras'][i];assert old==safe or sha(old.encode())==sig
    if old!=safe:
     assert row[3].count(old)==1;row[3]=row[3].replace(old,safe,1);q['paras'][i]=safe;q['chars']+=len(safe)-len(old);q['anchors'][i]={};q['py'][i]=''
    maps[sig]=safe
  if n in NOTES:
   old,plus=NOTES[n];note=[x for x in q['notes'] if x['kind']=='progress' and x['title']=='本题的现代科学研究'];assert len(note)==1 and note[0]['text'] in (old,old+plus);note[0]['text']=old+plus
  def fix(s):
   s=re.sub(r'<p\b[^>]*>.*?</p>',lambda m:'<p data-modern-science-projection="modern-reading">'+html.escape(maps[sha(plain(m[0]).encode())])+'</p>' if sha(plain(m[0]).encode()) in maps else m[0],s,flags=re.S)
   assert all(s.count(x)==1 for x in maps.values())
   if n in NOTES:
    old,plus=NOTES[n];assert s.count(old)==1
    if plus not in s:s=s.replace(old,old+plus,1)
    assert s.count(plus)==1
   if n==19:
    oldfig=[m[0] for m in re.finditer(r'<figure\b.*?</figure>',s,re.S) if HIST in m[0]];assert len(oldfig)<=1
    if oldfig:
     if oldfig[0]!=HIST_FIG:
      assert 'data-new-illustration' in oldfig[0] and 'data-after-paragraph="2"' in oldfig[0];s=s.replace(oldfig[0],HIST_FIG,1)
    else:
     body=re.search(r'<div class="body"[^>]*>.*?(?=<div class="(?:figs|card|prog|foot)"|<aside|</section>)',s,re.S);assert body
     ps=list(re.finditer(r'</p>',body[0]));assert len(ps)==3;off=body.start()+ps[1].end();s=s[:off]+'\n'+HIST_FIG+s[off:]
    assert s.count(HIST_FIG)==1 and s.count(HIST)==1
   if n==21:
    s,k=re.subn(r'<figure\b[^>]*>[^<]*<img\b[^>]*'+re.escape(BLOCK)+r'[^>]*>.*?</figure>','',s,flags=re.S);assert k<=1 and BLOCK not in s
   return s
  g=P(n);save(g,fix(get(g).decode()).encode());book,k=re.subn(section(n),lambda m:fix(m[0]),book,flags=re.S);assert k==1
 save(L,encode(b,obj));save(B,book.encode());save(S,encode(get(S),sr))
 b=get(F);ill=decode(b);ill[K]['21']=[x for x in ill[K]['21'] if Path(x['src']).name!=BLOCK]
 assert sha(get(HIST_PATH))==HIST_SHA
 entry={'src':'assets/supplement-figures/'+HIST,'page':36,'caption':HIST_CAP,'reviewedCaption':True}
 old=ill[K].get('19',[]);assert old in ([],[entry]);ill[K]['19']=[entry]
 save(F,encode(b,ill))
 x=get(PHOTO);assert x is None or sha(x)==SHA
 if x is not None:out[PHOTO]=None
 return out
