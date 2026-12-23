import hashlib,html,json,re
from pathlib import Path
V='气象_1';K='《十万个为什么》'+V
L=Path('电子版/data/vols')/(V+'.js');F=Path('电子版/data/illus.js');S=Path('电子版/data/search.js');B=Path('电子版/export/books')/(V+'.html')
P=lambda n:Path('电子版/export')/V/f'{n:03}.html'
PHOTO=Path('电子版/assets/illus')/V/'p247_0.jpg'
SHA='e037d19e73f9872817ee1b7efe105cc291d9987573d0aadd782a9f8adc54010a'
GUARD='6e17bff8064aca67c00c9bc7e9a5f31017d3e531421133b0cd8a2227d925a252'
SAFE='早期科学家通过对大气压力产生的物理现象和压力仪器的观察，发现大气压力不是固定不变的。今天可以借助专业气象站的测量数据和安全的电子气压计来认识这一变化。历史上有些仪器涉及有毒物质，不应模仿旧实验，也不要接触破损的含汞仪器。'
APPEND='激光测云属于专业气象观测，不能用普通激光笔模仿。美国FDA和FAA提示，激光可能损伤眼睛并危及飞行安全，儿童不要直视激光，也不要将激光指向他人或天空。'
SOURCES=[('美国FDA：激光笔安全','https://www.fda.gov/radiation-emitting-products/alerts-and-notices/illuminating-facts-about-laser-pointers'),('美国FAA：激光安全','https://www.faa.gov/about/initiatives/lasers')]
DROP={'../地学_1/035.html','../物理_2/096.html'}
CAP='印刷原图：两幅小画对照气压降低和升高时的指针变化；图中的晴雨是示意，不是每次都成立的预报'
DUP='weather1-126-barometer-original.webp';KEEP='p245_pressure-and-weather-paper-archive.png'
def sha(b):return hashlib.sha256(b).hexdigest()
def decode(b):return json.loads(b.decode().split('=',1)[1].strip().rstrip(';'))
def encode(b,obj):return (b.decode().split('=',1)[0]+'='+json.dumps(obj,ensure_ascii=False,separators=(',',':'))+';\n').encode()
def section(n):return r'<section class="article" id="a'+f'{n:03}'+r'">[\s\S]*?</section>'
def plain(s):return html.unescape(re.sub('<[^>]*>','',re.sub(r'<r[tp]\b[^>]*>.*?</r[tp]>','',s,flags=re.S)))
def update(get):
 out={}
 def save(p,x):
  if x!=get(p):out[p]=x
 b=get(L);vol=decode(b);qs={q['n']:q for q in vol['articles']}
 q=qs[120];note=next(t for t in q['notes'] if t['kind']=='progress');orig='自动云高仪分析云滴散射回来的光。连续一段时间的记录能帮助估计云量，但强降水或低层厚云会限制对更高云层的观测。'
 assert note['text'] in (orig,orig+APPEND)
 note['text']=orig+APPEND
 for _,u in SOURCES:
  if u not in note['sources']:note['sources'].append(u)
 q=qs[123];before=q['links'];q['links']=[x for x in before if (x['v'],x['n']) not in {('《十万个为什么》地学_1',35),('《十万个为什么》物理_2',96)}]
 assert [(x['v'],x['n']) for x in q['links']]==[(K,92)]
 q=qs[128];assert any(x.get('speakOnly') for x in q['notes'])
 old=q['paras'][1];assert old==SAFE or sha(old.encode())==GUARD
 if old!=SAFE:
  q['paras'][1]=SAFE;q['chars']+=len(SAFE)-len(old);q['anchors'][1]={};q['py'][1]=''
 save(L,encode(b,vol))
 b=get(S);rows=decode(b);r=[x for x in rows if x[0]==K and x[4]==128];assert len(r)==1 and len(rows)==1918
 if old!=SAFE:assert r[0][3].count(old)==1;r[0][3]=r[0][3].replace(old,SAFE,1)
 else:assert SAFE in r[0][3]
 save(S,encode(b,rows))
 b=get(F);ill=decode(b);z=ill[K];r=[x for x in z['126'] if Path(x['src']).name==KEEP];assert len(r)==1 and r[0]['caption']==CAP;r[0]['reviewedCaption']=True
 z['128']=[x for x in z['128'] if Path(x['src']).name!=PHOTO.name];assert [Path(x['src']).name for x in z['128']]==['p248_0.jpg']
 save(F,encode(b,ill))
 def fix(t,n):
  if n==120:
   assert t.count(orig)==1
   if APPEND not in t:t=t.replace(orig,orig+APPEND,1)
   for label,u in SOURCES:
    if u not in t:
     pattern=r'(<p class="src">来源：<a href="https://weather.metoffice.gov.uk/guides/observations/how-we-measure-cloud">英国气象局：如何观测云</a>[^<]*(?:<a href="[^"]+">[^<]+</a>[^<]*)*)(</p>)'
     t,k=re.subn(pattern,lambda m:m[1]+'；<a href="'+u+'">'+label+'</a>'+m[2],t,count=1);assert k==1
  if n==123:
   for target in DROP:
    t,k=re.subn(r'<div><a href="'+re.escape(target)+r'">[^<]*</a>\s*<small>[^<]*</small></div>','',t)
    assert k<=1 and target not in t
  if n==126:
   t,k=re.subn(r'<figure\b[^>]*>[^<]*<img\b[^>]*'+re.escape(DUP)+r'[^>]*>.*?</figure>','',t,flags=re.S);assert k<=1 and DUP not in t and t.count(KEEP)==1 and CAP in t
  if n==128:
   def cb(m):
    txt=plain(m[0]);return '<p data-modern-science-projection="modern-reading">'+html.escape(SAFE)+'</p>' if sha(txt.encode())==GUARD else m[0]
   t=re.sub(r'<p\b[^>]*>.*?</p>',cb,t,flags=re.S);assert t.count(SAFE)==1
   t,k=re.subn(r'<figure\b[^>]*>[^<]*<img\b[^>]*'+re.escape(PHOTO.name)+r'[^>]*>.*?</figure>','',t,flags=re.S);assert k<=1 and PHOTO.name not in t
  return t
 for n in (120,123,126,128):
  f=P(n);s=get(f).decode();save(f,fix(s,n).encode())
 s=get(B).decode()
 for n in (120,123,126,128):
  s,k=re.subn(section(n),lambda m:fix(m[0],n),s,flags=re.S);assert k==1
 save(B,s.encode())
 old=get(PHOTO);assert old is None or sha(old)==SHA
 if old is not None:out[PHOTO]=None
 return out
