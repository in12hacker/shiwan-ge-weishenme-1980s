from pathlib import Path
import re,json,html,io
from PIL import Image
from reader1573 import decode,encode,sha,section,plain
V='物理_1';K='《十万个为什么》'+V;N=54
ASSET='review-physics1-054-safety-aux-a9c828dff2a3.webp'
SOURCE_SHA='a9c828dff2a3c99870cd7c98a820d740ff858c554cd40c4aace5acd10b319fc8'
MOBILE_SHA='59014815d202fef4f982a33964b6fac1d71e2c320fd999235d616ce8941b2323'
WEBP_SHA='675b1bd597a6b2cd918414e84a7de472da44f073dcb4e45572a13f8378ac3da4'
MARK='physics054-safe-reading-only'
HIST='p099_0.jpg';HIST_SHA='715913ffd6000256824c671b1da18b028e605aef4c95ab17e4e0199f4692b407'
CAP='原书印99赵州桥历史外形图，桥孔与桥身概念，不作结构尺寸或工程设计依据。'
HIST_FIG='<figure><img src="../../assets/illus/物理_1/'+HIST+'" alt="'+CAP+'" width="640" height="220" loading="lazy"><figcaption>'+CAP+' · 原页第 99 页</figcaption></figure>'
L=Path('电子版/data/vols')/(V+'.js');B=Path('电子版/export/books')/(V+'.html');P=lambda n:Path('电子版/export')/V/f'{n:03}.html';F=Path('电子版/data/illus.js')
def update(get,stage):
 stage=Path(stage);m=json.loads((stage/'manifest-physics1-054.json').read_text())[0];r=next(x for x in json.loads((stage/'science-review.json').read_text())['images'] if x['key']==m['key'])
 assert m['key']=='物理_1/054' and m['role']==r['role']=='safety-educational' and m['coverage_counted']==r['coverage_counted']==False and r['verdict']=='PASS' and r['native_reviewed'] and r['mobile_390_reviewed']
 assert m['sha256']==r['sha256']==SOURCE_SHA and m['mobile_sha256']==MOBILE_SHA
 raw=(stage/'physics1-054.png').read_bytes();assert sha(raw)==SOURCE_SHA and sha((stage/'physics1-054-390.png').read_bytes())==MOBILE_SHA
 im=Image.open(io.BytesIO(raw)).convert('RGB');assert im.size==(1600,1120)
 buf=io.BytesIO();im.save(buf,format='WEBP',quality=90,method=6,exact=True);data=buf.getvalue();assert sha(data)==WEBP_SHA
 assert sha(get(Path('电子版/assets/illus')/V/HIST))==HIST_SHA
 out={}
 def save(p,b):
  if b!=get(p):out[p]=b
 q=next(q for q in decode(get(L))['articles'] if q['n']==N)
 assert not q.get('publicArchiveOnly') and not q.get('publicSafeView') and not any(t.get('speakOnly') for t in q['notes']) and len(q['paras'])==3
 from reader1643 import SPEC
 assert all(q['paras'][i]==safe for i,_,safe in SPEC[N])
 CAPA=html.escape(m['caption']);ALT=html.escape(m['alt'],quote=True);url=m['source'];label=html.escape(m['source_label']);assert url=='https://openstax.org/books/physics/pages/1-introduction'
 figure=f'<figure class="swhy-added-fig swhy-evidence" data-new-illustration data-safety-aux="{MARK}" data-after-paragraph="3"><div class="swhy-evidence-piece"><div class="swhy-mechanism-art"><img src="../../assets/supplement-figures/{ASSET}" width="1600" height="1120" loading="lazy" alt="{ALT}"></div><p><strong>{CAPA}</strong> 原创安全阅读辅助，非照片。<a href="{url}">{label}</a>。</p></div><figcaption>安全辅助阅读图｜不计科学主图覆盖</figcaption></figure>'
 b=get(F);reg=decode(b);a=reg[K]['57'];z=reg[K]['58'];entry={'src':'assets/illus/物理_1/'+HIST,'page':99,'caption':CAP,'reviewedCaption':True}
 old=[x for x in z if Path(x['src']).name==HIST];new=[x for x in a if Path(x['src']).name==HIST]
 assert (len(old)==1 and not new) or (not old and new==[entry])
 if old:z.remove(old[0]);a.append(entry)
 save(F,encode(b,reg))
 def fix(s,n):
  if n==54:
   assert 'data-public-archive-only' not in s
   if figure not in s:
    ps=[x for x in re.finditer(r'<p\b[^>]*>.*?</p>',s,re.S) if plain(x[0])==q['paras'][-1]]
    assert len(ps)==1;s=s[:ps[0].end()]+'\n'+figure+s[ps[0].end():]
   assert s.count(figure)==s.count(ASSET)==1 and s.count('data-new-illustration')==1
   return s
  panel=re.search(r'<div class="figs"><h2>本篇插图 · (\d+) 幅</h2>([\s\S]*?)</div>',s);assert panel
  figs=re.findall(r'<figure\b.*?</figure>',panel[2],re.S);assert len(figs)==int(panel[1])
  oldfigs=[x for x in figs if HIST in x];assert len(oldfigs)<=1
  if n==57:
   if not oldfigs:figs.append(HIST_FIG)
   else:assert oldfigs==[HIST_FIG]
  else:figs=[x for x in figs if HIST not in x]
  assert len(figs)==len(reg[K][str(n)])
  if figs!=re.findall(r'<figure\b.*?</figure>',panel[2],re.S):
   s=s[:panel.start()]+'<div class="figs"><h2>本篇插图 · '+str(len(figs))+' 幅</h2>\n'+'\n'.join(figs)+'\n</div>'+s[panel.end():]
  assert s.count(HIST)==(1 if n==57 else 0)
  return s
 book=get(B).decode()
 for n in (54,57,58):
  p=P(n);save(p,fix(get(p).decode(),n).encode());book,c=re.subn(section(n),lambda x:fix(x[0],n),book,flags=re.S);assert c==1
 save(B,book.encode());save(Path('电子版/assets/supplement-figures')/ASSET,data)
 p=Path('电子版/assets/kids-answer.js');s=get(p).decode();approved=json.loads(re.search(r'const approvedFigures = (\{.*?\});',s)[1]);assert not approved.get('物理_1/054')
 old="if (volume==='物理_1' && number===45 && archivePage) {"
 new=f"""if (volume==='物理_1' && number===54 && !archivePage) {{
                if (file!=='{ASSET}' || fig.getAttribute('data-safety-aux')!=='{MARK}' || Number(fig.getAttribute('data-after-paragraph'))!==3 || images.length!==1 || figures.filter(x=>x.getAttribute('data-safety-aux')==='{MARK}').length!==1) return [];
                const alt=img.getAttribute('alt')||'', cap=fig.querySelector('figcaption')?.textContent.trim()||alt;
                return [{{src:pic.href,alt,width:Number(img.getAttribute('width'))||0,height:Number(img.getAttribute('height'))||0,caption:cap,captionParts:captionParts(img,fig,cap,url,pic,images.length),after:3,safeAux054:true}}];
              }}
              """+old
 if new not in s:assert s.count(old)==1;s=s.replace(old,new,1)
 assert s.count(new)==1;save(p,s.encode());return out
