from pathlib import Path
import re,html
from reader1573 import decode,encode,sha,section,plain
V='物理_1';K='《十万个为什么》'+V
L=Path('电子版/data/vols')/(V+'.js');B=Path('电子版/export/books')/(V+'.html');P=lambda n:Path('电子版/export')/V/f'{n:03}.html'
S=Path('电子版/data/search.js');F=Path('电子版/data/illus.js');PHOTO=lambda n:Path('电子版/assets/illus')/V/n
BLOCKS={'p093_0.jpg':'b03daad193c2920d8bf862943ea7417e8395f57b231446b7a4792d513fcf89a4','p106_0.jpg':'d5d3a4ad250f24531a8bf71cf2cecd46a1d9e13a81b08909f9a09d3002be2a5a','p107_0.jpg':'300690cc1058924ca1c06e2f9463fbba74506a816a67055994bffd85956e05ef','p109_0.jpg':'268a3bed373b46be80c75ad76fe6e4151b85ccd62d92e51007ee2ebc3a2113d5'}
SPEC={
53:[(3,'cf8dd5ccf241f969b229b52ffeb211017c1b394b6ca2f8254667f277051e6ef5','对于同样的高度，理想斜面越缓，沿斜面方向需要的力通常越小，但路程也越长。忽略摩擦时，两种路径增加的重力势能相同。这是物理关系，不是道路通行建议；在桥面和道路上必须按交通规则通行。')],
54:[(0,'9aa45ad656e136dc0fa913fba177c4c8abf8010cacd9b7be78e9c87c7a387c0c','生活中有许多具有楔形截面的工具。楔形是一种简单机械，斜面可以改变受力方向。工具外形、材料和用途不同，不能凭斜面的形状单独判断真实效果，也不要接触锋利刀具来验证。'),(1,'0681573a75564a24beab6669077a14bb8ec7ab8adb9663f605d95c3801ac32ec','理想楔形可以用力的分解理解。实际情况还受摩擦、接触位置、材料变形和结构强度影响，原书的简单倍数关系不能当作真实工具的性能保证。只看安全的抽象示意即可。')],
59:[(0,'abd16fc8c197b7e54ac5aaea53ac17478ff8fe3261bd7bf601a11887b8c44ea4','看看自然界中的龟壳、贝壳和蛋壳，就会发现很多外壳都有弯曲的形状。我们可以通过图片了解它们的形态，不能为了比较强度而给任何活体动物施压。'),(1,'635b1c833d711e1a2fd75ec64503b49a5084f2c3c82cdb98ab55407b1d0c2fd4','外壳有保护作用，但仍可能受伤或破裂，不能把它看作不会损坏的结构。'),(2,'ab7cafe2d943c769f86a0969e4dad27aee4a120fa60febfd482525e756adf2da','龟壳具有特定的曲面形状和材料结构，两者共同影响外壳的力学性质。建筑壳体也可以从数学和材料学角度分析；不能据此推断动物能够承受多大的外力。'),(4,'81c0d71ec570dc6e9e2b0f2495db4bc98804677d47bcbeb91ec1c0b5e40bcb5d','曲面在特定支撑与载荷条件下可以帮助分布受力，但不保证受力总是均匀。壳体的材料、形状、厚度、支撑方式和力的作用位置都重要，局部仍可能出现应力集中。')],
62:[(1,'be7a88b63a12cf3a0df2fa82d808e498cdf43858a0345675b988b432e6f1759d','不同金属和材料状态具有不同的抗拉强度；强度通常按单位截面积比较。真实物件还受到缺陷、载荷变化、连接方式和环境影响，不可拿书中的历史材料数值判断实际悬挂是否安全。'),(6,'d2a91418e4e64cc0815baeb8439d59990a41919a9d33ad7fb312a1ef80b611df','20世纪中期的研究发现，某些非常细小的晶体材料可具有较高强度，称为晶须。较少的缺陷、小尺度和表面状态都可能影响实验测得的强度，但这不等于普通金属丝具有相同强度。'),(7,'6c9bca22e8d3bafb79c8e84b9a1e4b004eef48702248dcb08d841ef3a62941a8','材料科学一直探索更轻、更强的结构，但实验室微小样品的强度不等于真实构件的承载能力。原书的历史展望不是实测的吊装性能，绝不能据此用细丝悬挂重物。')]}
def update(get):
 out={}
 def save(p,b):
  if b!=get(p):out[p]=b
 b=get(L);obj=decode(b);sr=decode(get(S));assert len(sr)==1918;book=get(B).decode()
 bl=get(F);ill=decode(bl);reg=ill[K]
 for k,l in reg.items():
  found=[x for x in l if Path(x['src']).name in BLOCKS]
  if found:
   assert int(k) in (54,61,62),k
   reg[k]=[x for x in l if Path(x['src']).name not in BLOCKS]
 save(F,encode(bl,ill))
 for n in sorted(set(SPEC)|{54,61,62}):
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
   if n in (54,61,62):
    panel=re.search(r'<div class="figs"><h2>本篇插图 · (\d+) 幅</h2>([\s\S]*?)</div>',s)
    if panel:
     oldfigs=re.findall(r'<figure\b.*?</figure>',panel[2],re.S);assert len(oldfigs)==int(panel[1]);figures=[f for f in oldfigs if not any(x in f for x in BLOCKS)]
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
