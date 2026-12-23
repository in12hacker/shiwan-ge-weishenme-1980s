import re,html
from pathlib import Path
from reader1573 import decode,encode,sha,section,plain
V='物理_1';K='《十万个为什么》'+V
L=Path('电子版/data/vols')/(V+'.js');B=Path('电子版/export/books')/(V+'.html');P=lambda n:Path('电子版/export')/V/f'{n:03}.html'
S=Path('电子版/data/search.js');F=Path('电子版/data/illus.js');PHOTO=lambda n:Path('电子版/assets/illus')/V/n
BLOCKS={'p62_fore-aft-ballast-paper-archive.png':'b1832dfad0be341a43c354dac3a8585a424b6bcfeba8b0d864b2867936908794','p62_ballast-heel-sequence-paper-archive.png':'8c775944a8fcf4f2efc9aa2a57ce5acbd7e274ffd5ea744fbf07ea21e26f63ba','p062_0.jpg':'13a994ab56ff90916a031e631f95854c3c592ea66a0cc61e40ea83da6bf030f8','p062_1.jpg':'7e0eb49cb43e9963dca349a22a3bb939d0a63336f9081ae34083677a32671796'}
CAPS={38:{'p065_0.jpg':'原书毛细现象历史示意，不作为玻璃器件操作示范。'},39:{'p066_0.jpg':'原书历史炉火场景，热源由成人照管，不作为加热或压力锅操作说明。','p067_0.jpg':'原书历史烹煮场景，热源由成人照管，不作为加热或压力锅操作说明。'}}
NOTE=('美国农业部资料列出海拔与水沸点的对应值：海平面约100℃，海拔约三千米时约90℃。这解释了为何沸腾看起来相似，水温却不同。','原书当年所列压力锅数值仅属历史型号，不适用于所有现今产品；热源与压力锅由成人照管。')
SPEC={33:[(1,'9acbeac9fc564970302339a4665116eaf60fc91f19ce8eead0c003b353a89cb7','完全浸没在水中的物体会受到浮力。浮力与它排开的水的重量有关，如果浮力与重力达到平衡，就可能处于中性浮力状态。'),(2,'2d00c48be2f78187234a09da6d4b48f3dd928b2f80cf38a86255412ae76724f7','中性浮力只说明理想化的竖直受力关系，并不等于物体会自动保持任何预定运动状态。水中运动还受到流体作用等多种因素影响。'),(3,'a8f89111926b566a51cb20395908743ec078932dabb7d15e067e8af3020bda15','这里只通过一般物理图理解水中物体的受力和运动，不讨论潜航设备、控制方式或操作。')],
34:[(3,'8154478074b48ed1b8e8531166d9d7196744cdc5eef45cf444ac7c88fe1e52c8','普通风浪对水体不同位置的影响并不相同，但这不等于人在风暴中可以自行寻找安全水深。不能把原书历史叙述作为海况、航行或潜水行动的安全判断。'),(5,'5680899a7a603c0edd3a2325d1650ec479e435978c9869a1ec91657cbf96db8c','水面的风浪和海啸有不同性质；普通风浪的扰动通常随深度变化，而海啸甚至会涉及大洋中从海面到海底的水体。真实波动受到多种条件影响。'),(6,'abbd6d3d666e725ec41d56b0391c1c601cb7f7d3fa9ab7a34e2df3a51c2965a9','因此，应理解风浪的自然物理机制，不能据此断言深水不受影响或任何情况都安全。实际海上活动请遵从正式预警和专业人员安排。')],
35:[(1,'fa5d9014cc6535ff352dcb19418139ee3f78909e26ecc2bb7b79895cc1176c4d','人体组织和含气空间对压力变化有不同反应，潜水时可能出现压力相关伤害或其他疾病。不能简单认为人体含水就不会受到伤害。'),(2,'b757aca512722c5233bb22153271dd45da20f0f7cc70be287ce2399426ab4890','现代潜水医学区分压力损伤、减压相关疾病等不同风险。这里只认识压力随水深变化和人体并非对压力免疫的科学知识，不提供潜水、自救或设备操作方案。潜水需要专业培训和现场保障，儿童不模仿。')],
36:[(5,'56ab73f75e26dfa1f356ceb50414859cb1eaacebcee55427e115534437c16688','海冰不是均匀的平板，冰的厚度、力学性质、天气以及船体状态都会影响实际破冰过程。受困冰区需要专业船员、正规应急程序和专业援助，原书的历史作业记录不作为操作说明。')],
38:[(1,'67754185347037d221f7fcedbda9c02b15e45f6ba7cd249419e78e6ba9ca5587','液体与固体表面之间的相互作用，以及液体表面的张力，可以使细小通道中的液体出现不同于普通大容器的行为，这叫毛细现象。我们在科学示意图上观察，不用玻璃管做试验。'),(2,'11662e026a0b4a551bcab7dd3533bd3dffa8a9cffe01f2ec1c00d38825a44ed5','气体与液体之间的压强差、水的流动和表面张力可以共同影响液体的位置。钢笔持续供墨也与这些因素有关，还需要了解墨水与空气的交换。')],
39:[(2,'82e5de88d048c8843f0381d5c29c62c7cc5933ef1935fcd2a857d47f7f54611b','气压降低时水的沸点通常会降低，所以高海拔地区即便水已经沸腾，温度也可能低于海边的沸水。比较气象和食品科学资料便能理解，不需要动手用热水或玻璃器材验证。'),(3,'ef80f18659f7c1556bf04c5ac1c4e244b72f584d6895f4ccd41e9430f8375424','在专业设计并配有安全装置的密闭容器中，压强与液体沸点的关系是科学原理在生活中的应用。这不等于可以自行改动容器、热源或压力装置。原书的历史说明不作为家庭操作指南。')],
41:[(3,'77ffad165546137133f38e9cff9f8be6c78ebdaacadb4aea53ae38298231a845','帕斯卡原理说明，在静止封闭液体中，外加压强的变化可以传递到液体各处。不同受力面积上的力可以不同，但能量不会凭空增加：较大输出力对应较小的位移等限制。这里使用一般物理受力关系说明，不搭建、操作或试验任何挤压装置。')]}
def update(get):
 out={}
 def save(p,b):
  if b!=get(p):out[p]=b
 b=get(L);obj=decode(b);sr=decode(get(S));assert len(sr)==1918;book=get(B).decode()
 bl=get(F);ill=decode(bl);reg=ill[K]
 reg['36']=[x for x in reg['36'] if Path(x['src']).name not in BLOCKS];assert [Path(x['src']).name for x in reg['36']]==['p61_bow-waterline-angle-paper-archive.png']
 for n,mapping in CAPS.items():
  for name,cap in mapping.items():
   entry=[x for x in reg[str(n)] if Path(x['src']).name==name];assert len(entry)==1;entry[0].update(caption=cap,reviewedCaption=True)
 save(F,encode(bl,ill))
 for n in sorted(set(SPEC)|set(CAPS)|{36,39}):
  q=next(q for q in obj['articles'] if q['n']==n);maps={};assert not any(t.get('speakOnly') for t in q['notes'])
  if n in SPEC:
   row=[t for t in sr if t[0]==K and t[4]==n];assert len(row)==1;row=row[0]
   for i,sig,safe in SPEC[n]:
    old=q['paras'][i];assert old==safe or sha(old.encode())==sig,(n,i)
    if old!=safe:
     assert row[3].count(old)==1;row[3]=row[3].replace(old,safe,1);q['paras'][i]=safe;q['chars']+=len(safe)-len(old);q['anchors'][i]={};q['py'][i]=''
    maps[sig]=safe
  if n==39:
   note=[x for x in q['notes'] if x['kind']=='progress'];assert len(note)==1 and note[0]['text'] in (NOTE[0],''.join(NOTE));note[0]['text']=''.join(NOTE)
  def fix(s):
   s=re.sub(r'<p\b[^>]*>.*?</p>',lambda m:'<p data-modern-science-projection="modern-reading">'+html.escape(maps[sha(plain(m[0]).encode())])+'</p>' if sha(plain(m[0]).encode()) in maps else m[0],s,flags=re.S)
   assert all(s.count(x)==1 for x in maps.values())
   if n==39:
    assert s.count(NOTE[0])==1
    if NOTE[1] not in s:s=s.replace(NOTE[0],''.join(NOTE),1)
   if n==36 or n in CAPS:
    panel=re.search(r'<div class="figs"><h2>本篇插图 · (\d+) 幅</h2>([\s\S]*?)</div>',s);assert panel
    oldfigs=re.findall(r'<figure\b.*?</figure>',panel[2],re.S);assert len(oldfigs)==int(panel[1]);figures=[]
    for fig in oldfigs:
     if n==36 and any(x in fig for x in BLOCKS):continue
     for name,cap in CAPS.get(n,{}).items():
      if name in fig:
       fig=re.sub(r' alt="[^"]*"',' alt="'+html.escape(cap,quote=True)+'"',fig,count=1)
       page=next(x['page'] for x in reg[str(n)] if Path(x['src']).name==name)
       fig=re.sub(r'<figcaption>.*?</figcaption>','<figcaption>'+html.escape(cap)+' · 原页第 '+str(page)+' 页</figcaption>',fig,flags=re.S)
     figures.append(fig)
    assert len(figures)==len(reg[str(n)])
    if figures!=oldfigs:s=s[:panel.start()]+'<div class="figs"><h2>本篇插图 · '+str(len(figures))+' 幅</h2>\n'+'\n'.join(figures)+'\n</div>'+s[panel.end():]
    if n==36:assert not any(x in s for x in BLOCKS)
   return s
  g=P(n);save(g,fix(get(g).decode()).encode());book,k=re.subn(section(n),lambda m:fix(m[0]),book,flags=re.S);assert k==1
 save(L,encode(b,obj));save(B,book.encode());save(S,encode(get(S),sr))
 for n,sig in BLOCKS.items():
  p=PHOTO(n);b=get(p);assert b is None or sha(b)==sig
  if b is not None:out[p]=None
 return out
