from pathlib import Path
import re,html
from reader1573 import decode,encode,sha,section,plain
V='气象_1';K='《十万个为什么》'+V;N=89
L=Path('电子版/data/vols')/(V+'.js');P=Path('电子版/export')/V/'089.html';B=Path('电子版/export/books')/(V+'.html');F=Path('电子版/data/illus.js');S=Path('电子版/data/search.js')
SOURCE='71acc51019c3774094d5263c4866aaec30eceac1d4d12e2c14f51fc72618e9d2'
SAFE='风力等级帮助大家用共同尺度描述风的强弱。历史表格记录的是当时的经验，实际天气、海况和个人安全不能只靠风级判断；出行和海上活动应听从当地气象、海事部门的正式预警和专业安排。'
NOTE='原书风力等级表按历史资料完整存档，不作为今天出行或航行的行动依据。现代风级资料见上方科学参考。'
BLOCKS={'p168_wind-scale-table-first-paper-archive.png':'b7c2de07f1f6358feff465793c37d87448ea16223fb62511c43d5668c25684e4','p169_wind-scale-table-second-paper-archive.png':'5d65b0f3951fb781347b0b3eb67225ccd8ae512dab09bd6e53591f426165f83d','p169_0.jpg':'295530c2c92025887af3ee24a220da1189fc1c35259a5ba7a181814fad5a890b'}
def update(get):
 out={}
 def save(p,b):
  if b!=get(p):out[p]=b
 b=get(L);obj=decode(b);q=next(q for q in obj['articles'] if q['n']==N);assert q['title']=='风为什么要划分等级？' and not any(x.get('speakOnly') for x in q['notes'])
 old=q['paras'][1];assert old==SAFE or sha(old.encode())==SOURCE
 if old!=SAFE:q['paras'][1]=SAFE;q['chars']+=len(SAFE)-len(old);q['anchors'][1]={};q['py'][1]=''
 note=[x for x in q['notes'] if x['kind']=='scan'];assert len(note)==1 and note[0]['title'] in ('风力等级表纸本对照','历史表格存档说明');note[0].update(title='历史表格存档说明',text=NOTE,sources=[])
 save(L,encode(b,obj))
 b=get(S);sr=decode(b);row=[x for x in sr if x[0]==K and x[4]==N];assert len(row)==1 and len(sr)==1918
 if old!=SAFE:assert row[0][3].count(old)==1;row[0][3]=row[0][3].replace(old,SAFE,1)
 else:assert SAFE in row[0][3]
 save(S,encode(b,sr))
 b=get(F);ill=decode(b);z=ill[K][str(N)];assert all(Path(x['src']).name in BLOCKS for x in z);ill[K][str(N)]=[];save(F,encode(b,ill))
 def fix(s):
  s=re.sub(r'<p\b[^>]*>.*?</p>',lambda m:'<p data-modern-science-projection="modern-reading">'+html.escape(SAFE)+'</p>' if sha(plain(m[0]).encode())==SOURCE else m[0],s,flags=re.S);assert s.count(SAFE)==1
  for x in BLOCKS:s=re.sub(r'<figure\b[^>]*>[^<]*<img\b[^>]*'+re.escape(x)+r'[^>]*>.*?</figure>','',s,flags=re.S)
  t='<aside class="card" data-scan-original-table><h2>历史表格存档说明</h2><p>'+html.escape(NOTE)+'</p></aside>'
  s,k=re.subn(r'<aside\b[^>]*data-scan-original-table[^>]*>[\s\S]*?</aside>',lambda m:t,s,count=1);assert k==1 and not any(name in s for name in BLOCKS);return s
 save(P,fix(get(P).decode()).encode());s,k=re.subn(section(N),lambda m:fix(m[0]),get(B).decode(),flags=re.S);assert k==1;save(B,s.encode())
 for name,sig in BLOCKS.items():
  f=Path('电子版/assets/illus')/V/name;x=get(f);assert x is None or sha(x)==sig
  if x is not None:out[f]=None
 f=Path('kids-stage-pool.js');b=get(f);pool=decode(b);key=[K,N];assert not any(row[1:3]==key for row in pool['young']) and not any(row[1:3]==key for row in decode(get(Path('kids-article-pool.js'))))
 for stage in ('school','teen'):
  rows=[r for r in pool[stage] if r[1:3]==key];assert len(rows)<=1
  if not rows:pool[stage].append([q['title'],K,N,'气象','🌦️'])
 save(f,encode(b,pool))
 return out
