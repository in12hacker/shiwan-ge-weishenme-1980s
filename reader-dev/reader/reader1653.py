from pathlib import Path
import re,html
from reader1573 import decode,encode,sha,section,plain
V='物理_1';K='《十万个为什么》'+V
L=Path('电子版/data/vols')/(V+'.js');B=Path('电子版/export/books')/(V+'.html');P=lambda n:Path('电子版/export')/V/f'{n:03}.html'
S=Path('电子版/data/search.js');F=Path('电子版/data/illus.js');PHOTO=lambda n:Path('电子版/assets/illus')/V/n
BLOCKS={'p114_0.jpg':'f2633a86592b4e1f0077f7922f671c80fc7b520aa28fd56709b790097234d095','p122_0.jpg':'1e1bf72bd6d7195903727117130e0a7817594dc645d4c1f6d0d72e2c69d4dd10'}
CAPS={64:{'p113_0.jpg':'原书量尺观察的历史示意，非悬挂重物或操作指导。'},68:{'p121_0.jpg':'原书历史运输车辆外观，不用作危险品运输设计或安全操作判断。'}}
SPEC={
64:[(6,'8139b270ae3c72a37ef03c553372ff1780bb986610dbf4f38baa2dd0c7a538e7','在某些材料的线弹性范围内，应力与应变的比值可用相应的弹性模量描述。材料的性质、受力方式及变形范围都会影响关系，不能把橡胶在任意变形范围内都看作简单的线弹性材料。观察专业研究图像即可，不自行悬挂重物。')],
65:[(2,'96c33b73020af5bdc63e8bed0a3710a8e45ee94877ab733c2f191d85c0e0dce8','金属材料在反复变化的载荷作用下可能逐渐积累损伤，小裂纹可能扩展并最终导致断裂，这叫材料疲劳。不需要自行反复折弯或折断金属丝来验证。')],
68:[(1,'0c3b83e20dcb5f3c525fb61315a20371ca04cdf20fbbf1425b3fab222e20cff2','日常物品可以具有各种几何外形。体积、表面积和受力并不是同一个量，不能只由外形推断物品的材料用量或安全性。'),(2,'9d4ac5708de3fccb0f75770ac00b47ab0ef40e1fe640305beb614ab32e804c32','容器运动时，里面的液体可能产生液面晃荡，作用在容器壁上的力也会变化。它不同于通常称作水锤的管流瞬变现象。我们只用普通水杯的现象理解液体运动，不把它当作危险品运输设计说明。'),(3,'bf87a2f13aa989feef1e83db7229fdc2e324ac532fe222eaf8a43a368f32569f','液体晃荡时容器各处的压力可能不同，真实受力还与运动状态等因素有关，不能仅凭外形保证容器不会损坏。危险品运输需要专业安全评估，不从历史示意推断设备性能。'),(4,'f875d66dfa9cef8d5969ba11021e50674990e3c7c0e09d36687a8de3528029d1','易燃液体的运输和设备管理有专门安全规则，应由有资质的专业人员负责；儿童不接触燃料或运输设备。')],
71:[(1,'b8341b370eede4c2ff1ea7052020ee84f65a6d5edd8f8b0b9de8c3321b8e6f36','液体表面的分子与内部的分子所处环境不同，增加液体表面面积通常需要能量。这使液面表现出表面张力，肥皂膜也有缩小表面积的趋势。看自然泡泡或科学示意就能了解，不用针等尖锐物体做实验。')]}
KID68=('圆筒没有尖角，里面的液体晃来晃去时，推到筒壁上的力比较容易分开。圆筒也能用比较少的材料做得很结实，所以经常用来装要运输的液体。','普通杯子里的水受到晃动时，水面会起伏。液体对杯壁的作用会变化；装运易燃液体则有专门的安全规则，由专业人员负责，不能把日常水杯的现象当作运输设计依据。')
def update(get):
 out={}
 def save(p,b):
  if b!=get(p):out[p]=b
 b=get(L);obj=decode(b);sr=decode(get(S));assert len(sr)==1918;book=get(B).decode()
 bl=get(F);ill=decode(bl);reg=ill[K]
 for k,l in reg.items():
  found=[x for x in l if Path(x['src']).name in BLOCKS]
  if found:
   assert int(k) in (65,69),k
   reg[k]=[x for x in l if Path(x['src']).name not in BLOCKS]
 for n,mapping in CAPS.items():
  for name,cap in mapping.items():
   z=[x for x in reg[str(n)] if Path(x['src']).name==name];assert len(z)==1;z[0].update(caption=cap,reviewedCaption=True)
 save(F,encode(bl,ill))
 for n in sorted(set(SPEC)|set(CAPS)|{65,69}):
  q=next(q for q in obj['articles'] if q['n']==n);maps={}
  assert not q.get('publicArchiveOnly') and not q.get('publicSafeView') and not any(t.get('speakOnly') for t in q['notes'])
  if n in SPEC:
   row=[t for t in sr if t[0]==K and t[4]==n];assert len(row)==1;row=row[0]
   for i,sig,safe in SPEC[n]:
    old=q['paras'][i];assert old==safe or sha(old.encode())==sig,(n,i)
    if old!=safe:
     assert row[3].count(old)==1;row[3]=row[3].replace(old,safe,1);q['paras'][i]=safe;q['chars']+=len(safe)-len(old);q['anchors'][i]={};q['py'][i]=''
    maps[sig]=safe
  def fix(s):
   s=re.sub(r'<p\b[^>]*>.*?</p>',lambda m:'<p data-modern-science-projection="modern-reading">'+html.escape(maps[sha(plain(m[0]).encode())])+'</p>' if sha(plain(m[0]).encode()) in maps else m[0],s,flags=re.S)
   assert all(s.count(x)==1 for x in maps.values())
   if n==68:
    old,new=KID68;assert s.count(old)+s.count(new)==1;s=s.replace(old,new,1)
   if n in (64,65,68,69):
    panel=re.search(r'<div class="figs"><h2>本篇插图 · (\d+) 幅</h2>([\s\S]*?)</div>',s)
    if panel:
     oldfigs=re.findall(r'<figure\b.*?</figure>',panel[2],re.S);assert len(oldfigs)==int(panel[1]);figures=[]
     for fig in oldfigs:
      if any(x in fig for x in BLOCKS):continue
      for name,cap in CAPS.get(n,{}).items():
       if name in fig:
        fig=re.sub(r' alt="[^"]*"',' alt="'+html.escape(cap,quote=True)+'"',fig,count=1)
        pg=next(x['page'] for x in reg[str(n)] if Path(x['src']).name==name)
        fig=re.sub(r'<figcaption>.*?</figcaption>','<figcaption>'+html.escape(cap)+' · 原页第 '+str(pg)+' 页</figcaption>',fig,flags=re.S)
      figures.append(fig)
     assert len(figures)==len(reg.get(str(n),[]))
     if figures!=oldfigs:
      repl='<div class="figs"><h2>本篇插图 · '+str(len(figures))+' 幅</h2>\n'+'\n'.join(figures)+'\n</div>' if figures else ''
      s=s[:panel.start()]+repl+s[panel.end():]
    else:assert not reg.get(str(n),[])
    assert not any(x in s for x in BLOCKS)
   return s
  p=P(n);save(p,fix(get(p).decode()).encode());book,c=re.subn(section(n),lambda m:fix(m[0]),book,flags=re.S);assert c==1
 save(L,encode(b,obj));save(B,book.encode());save(S,encode(get(S),sr))
 for n,sig in BLOCKS.items():
  p=PHOTO(n);b=get(p);assert b is None or sha(b)==sig
  if b is not None:out[p]=None
 return out
