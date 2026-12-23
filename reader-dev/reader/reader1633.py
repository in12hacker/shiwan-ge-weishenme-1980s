from pathlib import Path
import re,html
from reader1573 import decode,encode,sha,section,plain
V='物理_1';K='《十万个为什么》'+V
L=Path('电子版/data/vols')/(V+'.js');B=Path('电子版/export/books')/(V+'.html');P=lambda n:Path('电子版/export')/V/f'{n:03}.html'
S=Path('电子版/data/search.js')
KID49=[('演员的手臂和长杆不是装饰。身体一晃，它们能帮助演员调节平衡；长杆还能让倾斜发展得慢一点，给演员多留一点反应时间。','有些物体重心的位置会影响它能不能站稳。物体的重量分布也会影响转动的快慢。杂技只看有安全保障的专业表演，不在高处或绳索上模仿。'),('长杆为什么能给演员多争取一点时间？同样的倾倒作用下，质量分布得较远的系统，转动速度改变得较慢。','想象两件质量相同的圆环模型，若质量比较集中在转轴远处，在相同外力矩作用下，转动速度改变得较慢。这是转动惯量的概念，不是杂技安全保证。')]
SPEC={
43:[(1,'0444f027a46ede737325a087616897afefbbab685c2947dd1130ed3a8716688b','正规田径比赛中的投掷项目涉及物体的初速度、方向和随后受到的力。科学研究可以分析比赛记录，而不需要自己投掷硬物。'),(3,'99d327feee7eacd240e524d6a276dcae0e326061597c57e1c2046e9579fec633','推铅球也是正规体育比赛项目。从物理角度看，人体不同部分的运动与铅球出手时的速度有关，但运动员的专业动作不适宜孩子模仿。')],
44:[(1,'6ab5e5721e3e2249f7f5f64ac773b30c44e6c1db395fcd44ace491b3cd107c15','观察完好玩具陀螺的现成动画，就能看到转动物体的转轴有时能够暂时保持方向。物体的转动还会受到外力矩和摩擦影响，不用尖锐物体做实验。'),(3,'d9d4671be164e6293a0eecc2121b6fdf103e37d2f62fbf9e9e833f6dff5b12c1','自行车轮转动时的陀螺效应是影响运动的一项因素，却不是自行车保持平衡的唯一原因。车的结构、质量分布、速度和转向也都重要。'),(4,'6c22a8150a4a62916a8f6d4a95c3a2602f5a19f4cbc371849acae6b4c95067dd','自行车出现倾斜时，车身和前轮的运动以及骑行者的调整相互影响，这是一种动态平衡。原书的简化描述不能作为实际骑行的纠偏方法。')],
46:[(0,'55ec70278de6c6249088fa9277f48132d51ccdeded12cac3401a76ca3ae1004c','宽底、重量集中在低处的物体往往更不容易倾倒。比较完好不倒翁和普通物体的外形与重心，可以理解这种现象；不接触有毒材料。')],
49:[(4,'46584f54aaca67a313b690027b68203070d1df30c21319862af15c988e23b71b','支撑区域很窄时，物体维持平衡的条件更加苛刻。人体不是完全静止的刚体，专业表演涉及重心、转动和动态平衡，并需要专门设施与安全保障。普通示意图只用于理解物理，不提供高处表演方法。')],
50:[(2,'a01459a4c881714bed277eec2fe5b33d944cc80728d2cbffa8a4e51161db5617','同一个物体发生相同的动量变化时，变化历时越长，平均合力通常越小。不过瞬时力仍可能很大，不能用身体承接坠物来验证。'),(4,'07c12ee662638dea869175300e81d12e15e250ba5065e861aaa947bd5a76423e','杂技道具有自身重量，而运动物体还会受到额外的冲击作用。任何坠物撞击头部都可能造成严重伤害，不能凭道具重量判断人体能否承受。'),(5,'ff529a22e342227f369c0244672b0164e2080183ea27b06273ffbaf1e0e9abbc','动量与冲量的关系能解释为何碰撞历时和受力有关，但平均力不能代替峰值力，也不能推导人体的安全承受限度。只在有安全保障的专业场合观看杂技，任何人都不要尝试以头部或其他身体部位承接坠物。')],
51:[(2,'3b4e3bd32eb95e4e4b76900afb45764a6484eb32eeaaff8267c92e1b236d4fc0','杠杆可以抽象成一根绕支点转动的杆。两边的力及其力臂共同决定绕支点的力矩。力臂是支点到力的作用线的垂直距离，不需要用实际重物来验证。'),(4,'e044b240ad02f062b2f50de1989c624e83ee54f812d5b6324e7c7b65baa2f942','在理想静力平衡中，较长的力臂可以对应较小的力，但通常也要经历较大的移动距离。实际工具还有重量、摩擦、变形和支撑稳定性等影响，不能用这条理想关系保证移动重物的安全。')],
52:[(2,'70685e5bf5d9ec6a63d6e56123df54cb0713b95422ef0eb937fdf62a932af4ce','有些锯齿的排列使材料中的锯缝比锯片主体更宽，可以减少摩擦和卡滞。不同材料与用途对应不同齿形和结构，不能认为所有锯具都必须采用一种排列。锯齿锋利，不自行触摸或调整。')]}
def update(get):
 out={}
 def save(p,b):
  if b!=get(p):out[p]=b
 b=get(L);obj=decode(b);sr=decode(get(S));assert len(sr)==1918;book=get(B).decode()
 for n,targets in SPEC.items():
  q=next(q for q in obj['articles'] if q['n']==n);maps={}
  assert not q.get('publicArchiveOnly') and not q.get('publicSafeView') and not any(t.get('speakOnly') for t in q['notes'])
  row=[t for t in sr if t[0]==K and t[4]==n];assert len(row)==1;row=row[0]
  for i,sig,safe in targets:
   old=q['paras'][i];assert old==safe or sha(old.encode())==sig,(n,i)
   if old!=safe:
    assert row[3].count(old)==1;row[3]=row[3].replace(old,safe,1);q['paras'][i]=safe;q['chars']+=len(safe)-len(old);q['anchors'][i]={};q['py'][i]=''
   maps[sig]=safe
  def fix(s):
   s=re.sub(r'<p\b[^>]*>.*?</p>',lambda m:'<p data-modern-science-projection="modern-reading">'+html.escape(maps[sha(plain(m[0]).encode())])+'</p>' if sha(plain(m[0]).encode()) in maps else m[0],s,flags=re.S)
   assert all(s.count(x)==1 for x in maps.values())
   if n==49:
    for old,new in KID49:
     assert s.count(old)+s.count(new)==1;s=s.replace(old,new,1)
   return s
  p=P(n);save(p,fix(get(p).decode()).encode());book,c=re.subn(section(n),lambda m:fix(m[0]),book,flags=re.S);assert c==1
 save(L,encode(b,obj));save(B,book.encode());save(S,encode(get(S),sr));return out
