from pathlib import Path
import re,json,html,io
from PIL import Image
from reader1573 import decode,sha,section,plain
V='物理_1';K='《十万个为什么》'+V
L=Path('电子版/data/vols')/(V+'.js');B=Path('电子版/export/books')/(V+'.html');P=lambda n:Path('电子版/export')/V/f'{n:03}.html'
ROWS={
74:('3b3d746ed197686172d7e8295163288df769e11add4702ad42760adc05b5f934','f8042fd19a97b1922d14a5ce104cc00b61517ebdc13f30330d355fc12fe710aa','5c2041ccfde09ebe23e8f3e6a898568120e9606c6244e8ed72c176074e862a60',5,'https://www.si.edu/exhibitions/america-air%3Aevent-exhib-6302',[]),
77:('6d329d1c0cc4e515e95a43efd155672d38d88315648551f2011b1d4d516ae6f6','7e007ab31f48b34adbad2b3854acd1e6786c0bcc25b48fbb9e87d137eca4a35b','090e9d67d9fcca14315cbc4c4492ca05c23fa2aa335f91fee6766fc7910511c1',2,'https://www.si.edu/exhibitions/america-air%3Aevent-exhib-6302',['school','teen']),
82:('c7e5326f71dda04bede6fdafd97d7951c322d81c5e5cbc2dc2e515f393a5dfe4','fd12e6e958b0fc445509e38a7ee5ab385bd685b7fb3cbbf2553a5fcdaaf48038','1eac6758325ba7684b2a35f299815165b8d74b40b8503712287a2e2b6307335b',6,'https://www.nasa.gov/learning-resources/',[])}
def update(get,stage):
 stage=Path(stage);reviews=json.loads((stage/'science-review.json').read_text())['images']
 out={}
 def save(p,b):
  if b!=get(p):out[p]=b
 pool=decode(get(Path('kids-stage-pool.js')));legacy=decode(get(Path('kids-article-pool.js')))
 vol=decode(get(L));book=get(B).decode();table={}
 for n,(src,mob,webp,anchor,url,ages) in ROWS.items():
  m=json.loads((stage/f'manifest-physics1-{n:03}.json').read_text())[0];r=next(x for x in reviews if x['key']==m['key'])
  key=f'物理_1/{n:03}';assert m['key']==key and m['role']==r['role']=='safety-educational' and m['coverage_counted']==r['coverage_counted']==False and r['verdict']=='PASS' and r['native_reviewed'] and r['mobile_390_reviewed']
  assert m['sha256']==r['sha256']==src and m['mobile_sha256']==mob and m['source']==url
  raw=(stage/f'physics1-{n:03}.png').read_bytes();assert sha(raw)==src and sha((stage/f'physics1-{n:03}-390.png').read_bytes())==mob
  im=Image.open(io.BytesIO(raw)).convert('RGB');assert im.size==(1600,1120)
  buf=io.BytesIO();im.save(buf,format='WEBP',quality=90,method=6,exact=True);data=buf.getvalue();assert sha(data)==webp
  q=next(x for x in vol['articles'] if x['n']==n);assert not q.get('publicArchiveOnly') and not q.get('publicSafeView') and not any(t.get('speakOnly') for t in q['notes']) and len(q['paras'])==anchor
  assert [k for k,v in pool.items() if any(x[1:3]==[K,n] for x in v)]==ages
  assert not any(x[1:3]==[K,n] for x in legacy)
  asset=f'review-physics1-{n:03}-safety-aux-{src[:12]}.webp';mark=f'physics{n:03}-safe-reading-only';table[key]=[asset,mark,anchor]
  cap=html.escape(m['caption']);alt=html.escape(m['alt'],quote=True);label=html.escape(m['source_label'])
  credits='原创安全阅读辅助，非照片。'
  if m.get('media_attribution'):
   bits=[]
   for a in m['media_attribution']:
    source=a['source_url'];lic=a['license_url'];creator=html.escape(a['creator']);license_=html.escape(a['license']);transform=html.escape(a['transformations']);source_=html.escape(source,quote=True);lic_=html.escape(lic,quote=True)
    ap=Path(a['path']);assert sha(ap.read_bytes())==a['sha256'] and Image.open(ap).size==(a['width'],a['height'])
    bits.append(f'真实照片：<a href="{source_}">{creator}</a>；许可：<a href="{lic_}">{license_}</a>；处理：{transform}')
   credits='真实外观照片与安全阅读辅助。'+' '.join(bits)+' '
  fig=f'<figure class="swhy-added-fig swhy-evidence" data-new-illustration data-safety-aux="{mark}" data-after-paragraph="{anchor}"><div class="swhy-evidence-piece"><div class="swhy-mechanism-art"><img src="../../assets/supplement-figures/{asset}" width="1600" height="1120" loading="lazy" alt="{alt}"></div><p><strong>{cap}</strong> {credits}<a href="{html.escape(url,quote=True)}">{label}</a>。</p></div><figcaption>安全辅助阅读图｜不计科学主图覆盖</figcaption></figure>'
  def fix(s):
   assert 'data-public-archive-only' not in s
   if fig not in s:
    ps=[x for x in re.finditer(r'<p\b[^>]*>.*?</p>',s,re.S) if plain(x[0])==q['paras'][-1]]
    assert len(ps)==1;s=s[:ps[0].end()]+'\n'+fig+s[ps[0].end():]
   assert s.count(fig)==s.count(asset)==1 and s.count('data-new-illustration')==1
   return s
  p=P(n);save(p,fix(get(p).decode()).encode());book,c=re.subn(section(n),lambda x:fix(x[0]),book,flags=re.S);assert c==1
  save(Path('电子版/assets/supplement-figures')/asset,data)
 save(B,book.encode())
 p=Path('电子版/assets/kids-answer.js');s=get(p).decode();approved=json.loads(re.search(r'const approvedFigures = (\{.*?\});',s)[1]);assert not any(approved.get(key) for key in table)
 old="if (volume==='物理_1' && number===68 && !archivePage) {"
 tbl=json.dumps(table,ensure_ascii=False,separators=(',',':'))
 new=f"""const ordinaryAux1663 = {tbl}[volume+'/'+String(number).padStart(3,'0')];
              if (ordinaryAux1663 && !archivePage) {{
                const [asset,mark,anchor]=ordinaryAux1663;
                if (file!==asset || fig.getAttribute('data-safety-aux')!==mark || Number(fig.getAttribute('data-after-paragraph'))!==anchor || images.length!==1 || figures.filter(x=>x.getAttribute('data-safety-aux')===mark).length!==1) return [];
                const alt=img.getAttribute('alt')||'', cap=fig.querySelector('figcaption')?.textContent.trim()||alt;
                return [{{src:pic.href,alt,width:Number(img.getAttribute('width'))||0,height:Number(img.getAttribute('height'))||0,caption:cap,captionParts:captionParts(img,fig,cap,url,pic,images.length),after:anchor,safeAux1663:true}}];
              }}
              """+old
 if new not in s:assert s.count(old)==1;s=s.replace(old,new,1)
 assert s.count(new)==1;save(p,s.encode());return out
