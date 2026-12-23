import re,html,json,hashlib
from pathlib import Path
from reader1573 import decode,encode,sha,section,plain
W='气象_1';H='物理_1';K=lambda v:'《十万个为什么》'+v
L=lambda v:Path('电子版/data/vols')/(v+'.js');P=lambda v,n:Path('电子版/export')/v/f'{n:03}.html';B=lambda v:Path('电子版/export/books')/(v+'.html');F=Path('电子版/data/illus.js');S=Path('电子版/data/search.js')
PHOTO=lambda name:Path('电子版/assets/illus')/W/name
BLOCKS={133:('p256_0.jpg','e29e29f6d532c632f3f0a61f0ce4131ff98973f5905f34a1bcdc732e2fe8bbaa'),136:('p262_0.jpg','b33d928d775ced15d75f3a920730377f3d71b1205ed4a4c1d82d988be6969c1a')}
CAP='原书印261历史假说示意。这不是现代研究已经证实的实际效果，也不作为干预天气的依据。'
DROP={130:{('物理_2',87),('气象_1',124)},134:{('植物_2',41)},135:{('植物_1',63)},137:{('物理_2',124)}}
SPEC={
(W,133):[(3,'d033e71daeaed647e64e48855b2ac6461450d5ecc0753904591efa737ce7c4ee','冰雹主要在有强上升气流的云中生长。过冷的小水滴碰到冰粒后可以冻结，使冰粒逐渐变大。'),(4,'6ebf9608267721acd8be8015b2573e20e5e14b3aa2cd6b35ac0220a32e0b1928','不同云的温度、水滴数量和气流都可能不一样，相似的雷暴也可能形成不同大小和数量的冰雹。'),(5,'19d304671e0c348953907907d623376373dfd11c5bd9c32200df68b56c7a7b71','研究冰雹变化必须区分天气本来的变化和外界影响。一次前后对照不能可靠证明干预有效。'),(6,'2086be4b26be908bdecae8791e3f31e3a804176cb8a58c5087d6b3c4b0abe15f','世界气象组织认为，人工减少冰雹的效果目前仍难可靠量化。这是专业研究问题，不是自行改变天气的方法。')],
(W,134):[(4,'4ae7314bbce3a64a5fcfc1a456ebf901c425b375ccc658adb9efe9ed33dddfc1','冷云中可能同时有冰晶与过冷水滴。水汽、水滴和冰晶之间的变化影响能否长成足以降落的降水粒子；具体结果取决于云的自然条件。'),(5,'54fe8c7d617499b553e05384514d2c9ce0e8a2319322f86a554cd571d642e692','研究人员必须先了解适合研究的云，并与自然变化进行严谨比较。不能靠一个例子证明人工干预使某地必然下雨。'),(7,'517292db61d401c684df9e81a471b3637d8215757bedb03a4acd45eeddfb6967','暖云中水滴也可以自然碰撞、合并与增大，发展成为降雨。现代研究的进展有具体天气条件限制，不能从一种云推广到所有云。')],
(W,135):[(1,'f8cbb371e64ad3203a987f39acc0fd1f50a48dab687257771ee20019b4116d6c','原书插图记录了当时有关台风变化的历史假说，不是后来已经证明有效的实际结果。'),(2,'5563ead68640fc83bde878929a2910d830dfe36fbae4ecc4016a94e30006a569','台风是大尺度的热带天气系统，其能量和结构会随着海洋、大气环境及自身内部过程变化。不能把局部变化等同于能够控制整场风暴。'),(3,'b71a0061c9059630fbc7357c3ef3fff3894946a09fe9c8cef61fa7eca9639922','世界气象组织指出，目前没有坚实证据表明可以消除严重天气现象。台风防灾仍应依靠可靠监测、预报、官方预警和专业处置。')],
(W,136):[(3,'9f6a7cb17191f45a96ed73704cfaabb27e0b53972e1ad45b07bf4b6565e94752','自然雾由许多小水滴或冰晶组成，其形成与消散受温度、水汽和空气运动等因素影响。'),(4,'0e2a9c0efe85e2548df8aea664a86397cf3cd32d2a54cfac0ed65394f9419a94','雾的自然浓淡会随天气改变。现代研究区分不同类型的雾，不能把一个地方的观察或个别研究成果套用给所有雾。'),(5,'455a03590ab33472fcc7452794ad32f3899bfba109e4fbd1a8f2148ceaffb41b','世界气象组织报告，部分特定环境中的过冷雾消散有科学证据；不同雾型的效果与现实可行性仍不相同。请遵从气象和交通提示，不自行尝试干预。')],
(W,137):[(5,'e5bb32589f7786473a9c6680d5c9368024c90ecd4419d83cf5350497eee0876e','龙卷风的气流运动可非常剧烈，但每次天气事件的规模、持续时间和能量都不同，不能用简单类比推断。'),(6,'43c96f5c9f6861ed269c8f2912e2e0ba0fd4ba60f063a4694352256401227ead','雷暴含有不同形式的能量，如空气运动、热量和电能。雷暴的强弱与范围变化很大，能量总量也不能直接当作可利用的发电量。'),(7,'c867ce326575af08755244afd6e7fc29445e3d6158870c5da0eb95d0aac93b07','自然雷电是短暂而危险的放电，不能作为儿童或家庭活动。人们广泛利用的风电则通过专业设施从流动的空气中取得一部分动能。'),(8,'94ed34b428e9a16143adc071807323e0f2a1596fef6b7aa0e2591c2e7ff644e4','自然界的能量很丰富，但并非都能安全、稳定地转化为人们需要的能量。我们可以借助专业机构的发电资料认识这种区别。')],
(H,2):[(6,'f16e3f1730a1f9b3709299f852b1f840bfd19bd0c25a9d5ce16878906e9d9714','第二种观点讨论的是物体的视重，即物体对支撑物或悬挂物作用的效果。在理想的自由落体中，物体与测量装置可以一起下落，读数趋近于零，但重力仍然存在。这只是思想实验，不做高处或重物试验。'),(7,'1bb52034c9bf32a548b2f4e655fb0d35e83fd426126963ff19660fc44e1f945c','两种观点说的是不同物理量：重力是地球对物体的作用，视重取决于支撑或悬挂的受力情况。宇航员和空间站一起自由下落，看起来像漂浮；不能说那里没有重力。实际空气阻力等因素也会使理想结论改变。')]}
def update(get):
 out={}
 read=lambda p:out.get(p,get(p))
 def save(p,b):
  if b!=get(p):out[p]=b
 sr=decode(read(S));assert len(sr)==1918
 for v in (W,H):
  f=L(v);b=read(f);obj=decode(b);qs={q['n']:q for q in obj['articles']}
  nums={n for vv,n in SPEC if vv==v}|(set(DROP) if v==W else set())
  book=read(B(v)).decode()
  for n in sorted(nums):
   q=qs[n];maps={};forces=SPEC.get((v,n),[])
   if forces:
    assert any(x.get('speakOnly') for x in q['notes'])==(v==W)
    hit=[x for x in sr if x[0]==K(v) and x[4]==n];assert len(hit)==1;row=hit[0]
    for i,sig,modern in forces:
     old=q['paras'][i];assert old==modern or sha(old.encode())==sig
     if old!=modern:
      assert row[3].count(old)==1;row[3]=row[3].replace(old,modern,1);q['paras'][i]=modern;q['py'][i]='';q['anchors'][i]={};q['chars']+=len(modern)-len(old)
     maps[sig]=modern
   drops=DROP.get(n,set()) if v==W else set()
   if drops:q['links']=[x for x in q['links'] if (x['v'].removeprefix('《十万个为什么》'),x['n']) not in drops]
   def fix(s):
    s=re.sub(r'<p\b[^>]*>.*?</p>',lambda m:'<p data-modern-science-projection="modern-reading">'+html.escape(maps[sha(plain(m[0]).encode())])+'</p>' if sha(plain(m[0]).encode()) in maps else m[0],s,flags=re.S)
    assert all(s.count(x)==1 for x in maps.values())
    for vv,nn in drops:
     target='../'+vv+'/'+f'{nn:03}.html';s,k=re.subn(r'<div><a href="'+re.escape(target)+r'">[^<]+</a>\s*<small>[^<]+</small></div>','',s);assert k<=1
    if v==W and n in BLOCKS:
     name,_=BLOCKS[n];s,k=re.subn(r'<figure\b[^>]*>[^<]*<img\b[^>]*'+re.escape(name)+r'[^>]*>.*?</figure>','',s,flags=re.S);assert k<=1 and name not in s
    if v==W and n==135:
     def label(m):
      x=m[0]
      if 'p261_0.jpg' not in x:return x
      return re.sub(r'<figcaption>.*?</figcaption>','<figcaption>原页第 261 页 · '+CAP+'</figcaption>',x,flags=re.S)
     s=re.sub(r'<figure\b.*?</figure>',label,s,flags=re.S);assert s.count(CAP)==1
    return s
   g=P(v,n);save(g,fix(read(g).decode()).encode());book,count=re.subn(section(n),lambda m:fix(m[0]),book,flags=re.S);assert count==1
  save(f,encode(b,obj));save(B(v),book.encode())
 save(S,encode(read(S),sr))
 b=read(F);ill=decode(b);z=ill[K(W)]
 for n,(name,sig) in BLOCKS.items():
  z[str(n)]=[x for x in z[str(n)] if Path(x['src']).name!=name];p=PHOTO(name);old=read(p);assert old is None or sha(old)==sig
  if old is not None:out[p]=None
 y=[x for x in z['135'] if Path(x['src']).name=='p261_0.jpg'];assert len(y)==1;y[0]['caption']=CAP;y[0]['reviewedCaption']=True
 save(F,encode(b,ill))
 return out
