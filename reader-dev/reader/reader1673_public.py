from pathlib import Path
import re,json,html
from reader1573 import decode,encode,sha,section,plain
V='物理_1';K='《十万个为什么》'+V
L=Path('电子版/data/vols')/(V+'.js');B=Path('电子版/export/books')/(V+'.html');P=lambda n:Path('电子版/export')/V/f'{n:03}.html';F=Path('电子版/data/illus.js');S=Path('电子版/data/search.js')
OLD=Path('电子版/assets/illus')/V/'p162_0.jpg';OLD_SHA='8fd0de28ddc266eaa3299ad6c5a83ad563ee5d940830d1a6aac5dd14955ca605'
ARCH={
84:('820139e86d74bc9019bc28cfebcfda7fc904758f269f5bd5f525fb3be23b8cb3','f14c7426dde610fa6ddbf5b49035d1fda1055c35c3fd9795a6ea767b9258313b','f4fbd4ee9402f14d1d80b44dd94f32f4a106b88fc0054cd65144a8f0b0848239','原书讨论20世纪航天的历史话题。今天，民用空间科学为地球观测、气象和自然研究提供了信息。本篇历史原文保留在原书档案中，公共阅读仅介绍一般科学背景。','民用科学研究可以帮助我们认识地球和天气，本篇只介绍历史科学背景，不提供技术说明。'),
86:('c56009c2d0ab10bed549a6015b30bef17c37abd8550168f3f07802a3744303de','a8fb7f8c1c766aab72ea083c6f9af8dc91ee0d677e1bc370a1850510c3561483','2d856f344dccc6ca92edb80f214ecc26f0fd6481dfb23dece72f8d244e348a0e','原书印164至165页讨论20世纪航天的历史话题。空气与物体之间会发生相互作用，物体温度也会随环境而变化。本篇只介绍自然科学背景；原书历史内容及随后独立的历史题保留在原书档案中。','地球周围有空气，物体与空气相互作用时温度可能改变。本篇只介绍自然科学背景，不提供技术说明。')}
SPEC85=[
(0,'14260cf1a55af7b064f4f234cfba31bfbb7f396ebfd035913ba05d18f751b116','日常物体原本静止，就会在合力为零时保持静止；原本运动，就会保持速度的大小和方向不变。这叫惯性。改变速度需要合力，惯性本身不是一种力。'),
(2,'c9eef7515debe427cfe2cf7814ef33f824b591525061b479eebaeb40d9eb72d6','自然界的物体即使没有直接接触，也会受到引力。没有明显的空气阻力，并不等于没有其他力；当合力不为零，物体的运动状态可能改变。'),
(3,'0c60ee5528314bed06b61aba360b4fb702a47b2b888ee1f6f3f1041fc49ccb05','在理想平面上想象一个没有明显摩擦的小球。如果合力为零，小球会保持原来的运动；如果合力不为零，它的速度大小或方向可能发生变化。这是一般运动定律。'),
(4,'f7ed0dbd7993ff1e51ea56bace027f10725ab7dd8b671b194ca7657789d78181','保持原来的运动状态与改变运动状态是不同的物理概念。惯性不是额外的能量来源，现实物体也常同时受到多种力。')]
GUIDE85=('惯性意味着合外力为零时速度不变；轨道运动中引力会不断改变速度方向。飞船仍须供电、通信，必要时也会修正路线，不是‘后来什么能量都不用’。','惯性意味着合外力为零时速度的大小和方向保持不变；引力等外力可以改变速度。保持运动与改变运动是不同的物理概念。')
CARDS85=[('太空里没有地毯似的东西拖慢飞船。发动机休息时，它也会接着飞；星球的引力却还在拉它，让它的路线渐渐弯起来。','想象一个在很光滑的平面上运动的小球。如果没有合力改变它，它会继续向前。受到外力时，它的速度或者方向就可能改变，这叫运动状态改变。'),('绕地球的卫星一直在转弯，说明它受不受力？不需要发动机每一刻都工作，不等于不受引力。','想象运动中的小球一直转弯：它的速度方向是否改变？速度改变时，合力会不会为零？')]
def update(get):
 out={}
 def save(p,b):
  if get(p)!=b:out[p]=b
 b=get(L);obj=decode(b);sr=decode(get(S));assert len(sr)==1918;book=get(B).decode()
 bl=get(F);ill=decode(bl);reg=ill[K];assert all(Path(x['src']).name=='p162_0.jpg' for x in reg.get('84',[]));reg['84']=[];assert not reg.get('86')
 save(F,encode(bl,ill));b0=get(OLD);assert b0 is None or sha(b0)==OLD_SHA
 if b0 is not None:out[OLD]=None
 pool=decode(get(Path('kids-stage-pool.js')));legacy=decode(get(Path('kids-article-pool.js')))
 for n,(objhash,searchhash,bodyhash,summary,voice) in ARCH.items():
  q=next(q for q in obj['articles'] if q['n']==n);row=next(x for x in sr if x[0]==K and x[4]==n)
  assert all(not any(x[1:3]==[K,n] for x in vals) for vals in pool.values()) and not any(x[1:3]==[K,n] for x in legacy)
  note={'year':'现代阅读提示','kind':'safety','title':'阅读提醒','text':voice,'sources':[],'speakOnly':True}
  if not q.get('publicArchiveOnly'):
   assert sha(json.dumps(q,ensure_ascii=False,sort_keys=True).encode())==objhash and sha(row[3].encode())==searchhash
   q.update(summary=summary,cids=[],core=[],rare=[],easy=True,ratio=0,chars=len(summary),paras=[summary],py=[''],anchors=[{}],notes=[note],progress=[],links=[],publicArchiveOnly=True);q.pop('topicProgress',None);row[3]=summary
  else:
   assert q['paras']==[summary] and q['notes']==[note] and row[3]==summary
  body=f'<div class="body" data-public-archive-only data-safe-narration="{html.escape(voice,quote=True)}"><p>{html.escape(summary)}</p></div>\n<div class="author">（{html.escape(q["author"])}）</div>\n'
  def fix(s):
   if 'data-public-archive-only' not in s:
    start=s.index('<div class="body">');end=s.index('<div class="foot">',start)
    assert sha(s[start:end].encode())==bodyhash;s=s[:start]+body+s[end:]
   assert s.count(summary)==s.count('data-public-archive-only')==1 and not re.search(r'data-(?:kids-answer|reading-lens|new-note|topic-modern-guide|topic-modern-progress)',s)
   return s
  p=P(n);save(p,fix(get(p).decode()).encode());book,c=re.subn(section(n),lambda x:fix(x[0]),book,flags=re.S);assert c==1
 q=next(q for q in obj['articles'] if q['n']==85);assert len(q['paras'])==5 and [k for k,v in pool.items() if any(x[1:3]==[K,85] for x in v)]==['school','teen']
 row=next(x for x in sr if x[0]==K and x[4]==85);maps={}
 for i,sig,safe in SPEC85:
  old=q['paras'][i];assert old==safe or sha(old.encode())==sig
  if old!=safe:
   assert row[3].count(old)==1;row[3]=row[3].replace(old,safe,1);q['paras'][i]=safe;q['chars']+=len(safe)-len(old);q['anchors'][i]={};q['py'][i]=''
  maps[sig]=safe
 assert q['summary'] in GUIDE85;q['summary']=GUIDE85[1]
 def fix85(s):
  s=re.sub(r'<p\b[^>]*>.*?</p>',lambda m:'<p data-modern-science-projection="modern-reading">'+html.escape(maps[sha(plain(m[0]).encode())])+'</p>' if sha(plain(m[0]).encode()) in maps else m[0],s,flags=re.S)
  assert all(s.count(x)==1 for x in maps.values())
  for old,new in [GUIDE85]+CARDS85:
   assert s.count(old)+s.count(new)==1;s=s.replace(old,new,1)
  return s
 p=P(85);save(p,fix85(get(p).decode()).encode());book,c=re.subn(section(85),lambda x:fix85(x[0]),book,flags=re.S);assert c==1
 save(L,encode(b,obj));save(B,book.encode());save(S,encode(get(S),sr));return out
