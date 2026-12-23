from pathlib import Path
import re,json,html,io
from PIL import Image
from reader1573 import decode,sha,section,plain
V='物理_1';K='《十万个为什么》'+V;N=68
ASSET='review-physics1-068-safety-aux-f48e27ec9695.webp'
SOURCE_SHA='f48e27ec9695bda4703a020e5c4fb5b0b2480302576d8a6a121493345a3086d9'
MOBILE_SHA='738191cf67d547af0d643d4cd36aa54528665dc0fb537161392c7475955be666'
WEBP_SHA='69653a74edd1530e077d1f0e62d6adb5c80af95f0a66eea09390a9121a744bfb'
MARK='physics068-safe-reading-only'
L=Path('电子版/data/vols')/(V+'.js');B=Path('电子版/export/books')/(V+'.html');P=Path('电子版/export')/V/'068.html'
def update(get,stage):
 stage=Path(stage);m=json.loads((stage/'manifest-physics1-068.json').read_text())[0];r=next(x for x in json.loads((stage/'science-review.json').read_text())['images'] if x['key']==m['key'])
 assert m['key']=='物理_1/068' and m['role']==r['role']=='safety-educational' and m['coverage_counted']==r['coverage_counted']==False and r['verdict']=='PASS' and r['native_reviewed'] and r['mobile_390_reviewed']
 assert m['sha256']==r['sha256']==SOURCE_SHA and m['mobile_sha256']==MOBILE_SHA
 raw=(stage/'physics1-068.png').read_bytes();assert sha(raw)==SOURCE_SHA and sha((stage/'physics1-068-390.png').read_bytes())==MOBILE_SHA
 im=Image.open(io.BytesIO(raw)).convert('RGB');assert im.size==(1600,1120)
 buf=io.BytesIO();im.save(buf,format='WEBP',quality=90,method=6,exact=True);data=buf.getvalue();assert sha(data)==WEBP_SHA
 out={}
 def save(p,b):
  if b!=get(p):out[p]=b
 q=next(q for q in decode(get(L))['articles'] if q['n']==N)
 assert not q.get('publicArchiveOnly') and not q.get('publicSafeView') and not any(t.get('speakOnly') for t in q['notes']) and len(q['paras'])==5
 from reader1653 import SPEC,KID68
 assert all(q['paras'][i]==safe for i,_,safe in SPEC[N])
 pool=decode(get(Path('kids-stage-pool.js')))
 assert {k:sum(x[1:3]==[K,N] for x in v) for k,v in pool.items()}=={'young':0,'school':1,'teen':1}
 assert not any(x[1:3]==[K,N] for x in decode(get(Path('kids-article-pool.js'))))
 CAP=html.escape(m['caption']);ALT=html.escape(m['alt'],quote=True);url=m['source'];label=html.escape(m['source_label']);assert url=='https://www.phmsa.dot.gov/about-phmsa/phmsas-mission'
 figure=f'<figure class="swhy-added-fig swhy-evidence" data-new-illustration data-safety-aux="{MARK}" data-after-paragraph="5"><div class="swhy-evidence-piece"><div class="swhy-mechanism-art"><img src="../../assets/supplement-figures/{ASSET}" width="1600" height="1120" loading="lazy" alt="{ALT}"></div><p><strong>{CAP}</strong> 原创安全阅读辅助，非照片。<a href="{url}">{label}</a>。</p></div><figcaption>安全辅助阅读图｜不计科学主图覆盖</figcaption></figure>'
 def fix(s):
  assert 'data-public-archive-only' not in s and s.count(KID68[1])==1 and KID68[0] not in s
  if figure not in s:
   ps=[x for x in re.finditer(r'<p\b[^>]*>.*?</p>',s,re.S) if plain(x[0])==q['paras'][-1]]
   assert len(ps)==1;s=s[:ps[0].end()]+'\n'+figure+s[ps[0].end():]
  assert s.count(figure)==s.count(ASSET)==1 and s.count('data-new-illustration')==1
  return s
 save(P,fix(get(P).decode()).encode());book,c=re.subn(section(N),lambda x:fix(x[0]),get(B).decode(),flags=re.S);assert c==1;save(B,book.encode())
 save(Path('电子版/assets/supplement-figures')/ASSET,data)
 p=Path('电子版/assets/kids-answer.js');s=get(p).decode();approved=json.loads(re.search(r'const approvedFigures = (\{.*?\});',s)[1]);assert not approved.get('物理_1/068')
 old="if (volume==='物理_1' && number===54 && !archivePage) {"
 new=f"""if (volume==='物理_1' && number===68 && !archivePage) {{
                if (file!=='{ASSET}' || fig.getAttribute('data-safety-aux')!=='{MARK}' || Number(fig.getAttribute('data-after-paragraph'))!==5 || images.length!==1 || figures.filter(x=>x.getAttribute('data-safety-aux')==='{MARK}').length!==1) return [];
                const alt=img.getAttribute('alt')||'', cap=fig.querySelector('figcaption')?.textContent.trim()||alt;
                return [{{src:pic.href,alt,width:Number(img.getAttribute('width'))||0,height:Number(img.getAttribute('height'))||0,caption:cap,captionParts:captionParts(img,fig,cap,url,pic,images.length),after:5,safeAux068:true}}];
              }}
              """+old
 if new not in s:assert s.count(old)==1;s=s.replace(old,new,1)
 assert s.count(new)==1;save(p,s.encode());return out
