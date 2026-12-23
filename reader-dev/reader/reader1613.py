import re,html
from pathlib import Path
from reader1573 import decode,encode,sha,section,plain
V='物理_1';K='《十万个为什么》'+V
L=Path('电子版/data/vols')/(V+'.js');B=Path('电子版/export/books')/(V+'.html');P=lambda n:Path('电子版/export')/V/f'{n:03}.html'
S=Path('电子版/data/search.js');F=Path('电子版/data/illus.js')
PHOTO=lambda name:Path('电子版/assets/illus')/V/name
MOVED={'p041_0.jpg':(23,None,41,'cc68dd23805cd6361c7feb02aa3ec81188d24f9fb94896c23dc62ab32b7b8434',''),'p046_0.jpg':(27,26,46,'c4caf62501c21775897f51f5dfb863d1b10e3950c7554c1ec3e211b2f9c9ab48','原书印46历史船舶相互作用场景，非航行或事故处置指导。'),'p049_0.jpg':(29,28,49,'5833319f1ae641312b55ea3d5f2f08bd07f9e78ef91502120e9267adf279ebae','原书印49渡轮外观历史画，非操船或靠泊指南。'),'p056_0.jpg':(33,None,56,'6b9aba8ff3080813ad63632b67ec27fe9f66321db95958fc48c395bd807bd18a','')}
ARCHIVE='p056_0.jpg'
SPEC={
27:[(0,'0a831d36f8f4c608b64bf5125fd5d3310083cd7cb6efede4a74b9ec579b11ffd','从安全的示意图可以看到，河水遇到桥墩等障碍物时会改变流向，主流与局部较慢或回转的水流相互作用，有时形成旋涡。它不是每次都按同一方式转动。不要到桥墩、急流或湿滑河岸观察。'),(3,'ce145e7ea25d1e6ad0c8146f8830e2ba5483f80373e06661e6e977f78552a650','在科学图示或研究影像中，可以比较水流方向和速度变化的地方与局部回流的关系。不需要靠近真实水流去验证。')],
28:[(1,'7895b5fd0421c9c98622b5d678f290229846fe7283b3f6bbfa45ccf4f02a2049','原书的问题来自历史上轮船靠岸的观察，但“总是”的说法并不适用于所有船只、水域和情况。这里仅用相对运动认识水流与物体运动的关系，不把原书当作操船说明。'),(2,'28c4d9437e662a80d7f8b3bea1122a85331065fa65cd313bc2e620e38afb1d0d','想象三个参考对象：河岸、水流和一个随水漂动的抽象标记。河岸上的观察者与随水移动的观察者，会怎样描述同一标记的运动？'),(3,'edf672592e5427b346446a427d099b7e6a7d32893afa8ec49b83655deb7c3df1','相对不同参考对象描述同一运动，得到的速度可以不同。标记相对水的运动与水相对河岸的运动共同决定河岸观察者看到的结果。'),(4,'4057b5f65cea3b1813e4633a75924f192e9991fc8e08d4064e18082e55f5bcd9','速度不仅有大小，也有方向；描述相对运动时，必须先说明以哪个参考对象为基准。这个物理关系并不等于实际水上交通的安全条件。'),(5,'70f38b2b9a947746577264d764c48df0aae738f2fe837bbdb1c44fe26bedc906','船只实际靠泊受水流、风、船型及码头条件影响，需要专业人员判断。乘船请听从船员和当地安全要求，不自行操作船只，也不把理论例子用于实际航行。')],
29:[(1,'1d6781c1c68b890dbaeab1d9b083c3f46c69257952f5f27180f0c506ccb6aad1','用思想实验比较同样质量的实心物体和有空腔的物体：不同外形可以排开不同体积的水。液体给物体的浮力等于被排开液体的重力。物体可以在浮力与自身重力平衡时漂浮，不需要动手使用金属工具，也不要到河边或船上做试验。'),(4,'d27ddb7f20994d40a3a01321af63228db021f5ef6bbd3416b28441863c5be88e','历史上有的船体采用封闭的空腔，水面上的漂浮状况与船体总体重量和排水体积有关。但进水会改变船体总重量和可提供浮力的体积，船可能失去稳定性甚至下沉。个别历史例子不是船只进水后一定安全的保证。')],
32:[(3,'5131c9e3780130910a3625b661246989039299c28dca8e1671a89c8d4028c7cf','鱼类的浮力机制因物种而异；用静态的抽象物体可以认识浮力与重力的比较，而不能把鱼体器官直接等同于机械装置。'),(4,'2f7a91957cd1b31e79355c88983ffcb5e95640a13e3458451006d1a9faced445','物体在水中的浮沉取决于浮力和重力的比较，浮力与排开液体的体积和液体密度有关。两力平衡时，物体有可能保持当前状态；两力不平衡则可能改变运动。这里仅介绍一般物理原理，不涉及任何潜航设备、内部结构或操作。')]}
def update(get):
 out={}
 def save(p,b):
  if b!=get(p):out[p]=b
 b=get(L);obj=decode(b);sr=decode(get(S));assert len(sr)==1918;book=get(B).decode()
 illb=get(F);ill=decode(illb);reg=ill[K]
 oldread={n:[] for n in (23,26,27,28,29,33)};newread={n:[] for n in (23,26,27,28,29,33)}
 assert any('p041-train-ballast-historical.png' in a['src'] for a in reg['22'])
 for name,(wrong,right,pg,sig,cap) in MOVED.items():
  p=PHOTO(name);x=get(p);assert (x is None and name==ARCHIVE) or sha(x)==sig
  assert wrong!=right;oldread[wrong].append(name)
  present=[a for a in reg.get(str(wrong),[]) if Path(a['src']).name==name];assert len(present)<=1
  reg[str(wrong)]=[a for a in reg.get(str(wrong),[]) if Path(a['src']).name!=name]
  if right is not None:
   entry={'src':'assets/illus/'+V+'/'+name,'page':pg,'caption':cap,'reviewedCaption':True}
   existing=[a for a in reg.get(str(right),[]) if Path(a['src']).name==name];assert existing in ([],[entry])
   if not existing:reg.setdefault(str(right),[]).append(entry)
   display='<figure><img src="../../'+entry['src']+'" alt="'+html.escape(cap,quote=True)+'"><figcaption>'+html.escape(cap)+' · 原页第 '+str(pg)+' 页</figcaption></figure>'
   newread[right].append((name,display))
  if name==ARCHIVE and x is not None:out[p]=None
 for n in sorted(set(SPEC)|set(oldread)|set(newread)):
  q=next(q for q in obj['articles'] if q['n']==n);maps={}
  if n in SPEC:
   assert not any(t.get('speakOnly') for t in q['notes']);row=[t for t in sr if t[0]==K and t[4]==n];assert len(row)==1;row=row[0]
   for i,sig,safe in SPEC[n]:
    old=q['paras'][i];assert old==safe or sha(old.encode())==sig,(n,i,'paper correction must precede this module')
    if old!=safe:
     assert row[3].count(old)==1;row[3]=row[3].replace(old,safe,1);q['paras'][i]=safe;q['chars']+=len(safe)-len(old);q['anchors'][i]={};q['py'][i]=''
    maps[sig]=safe
  def fix(s):
   s=re.sub(r'<p\b[^>]*>.*?</p>',lambda m:'<p data-modern-science-projection="modern-reading">'+html.escape(maps[sha(plain(m[0]).encode())])+'</p>' if sha(plain(m[0]).encode()) in maps else m[0],s,flags=re.S)
   assert all(s.count(x)==1 for x in maps.values())
   remove=oldread.get(n,[]);insert=newread.get(n,[])
   if not remove and not insert:return s
   panel=re.search(r'<div class="figs"><h2>本篇插图 · (\d+) 幅</h2>([\s\S]*?)</div>',s)
   oldfigs=re.findall(r'<figure\b.*?</figure>',panel[2],re.S) if panel else []
   if panel:assert len(oldfigs)==int(panel[1])
   figures=[f for f in oldfigs if not any(name in f for name in remove)]
   for name,display in insert:
    matches=[f for f in figures if name in f];assert matches in ([],[display])
    if not matches:figures.append(display)
   assert len(figures)==len(reg.get(str(n),[])),(n,'registry/display count',len(figures),len(reg.get(str(n),[])))
   newpanel=('<div class="figs"><h2>本篇插图 · '+str(len(figures))+' 幅</h2>\n'+'\n'.join(figures)+'\n</div>') if figures else ''
   if panel:
    if figures!=oldfigs:s=s[:panel.start()]+newpanel+s[panel.end():]
   elif newpanel:
    marker='<div class="card"';assert marker in s;s=s.replace(marker,newpanel+'\n'+marker,1)
   assert all(name not in s for name in remove) and all(s.count(name)==1 for name,_ in insert)
   return s
  f=P(n);save(f,fix(get(f).decode()).encode());book,k=re.subn(section(n),lambda m:fix(m[0]),book,flags=re.S);assert k==1
 save(L,encode(b,obj));save(B,book.encode());save(S,encode(get(S),sr));save(F,encode(illb,ill))
 return out
