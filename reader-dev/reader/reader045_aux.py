from pathlib import Path
import re,json,html,io
from PIL import Image
from reader1573 import decode,sha,section
V='物理_1';K='《十万个为什么》'+V;N=45
ASSET='review-physics1-045-safety-aux-c731a6b11d31.webp'
SOURCE_SHA='c731a6b11d3165affa4b86049f6aec3ae0640e437c0076443b006bb2efb662b7'
MOBILE_SHA='a43269616d9ca0313719580461873778ff8d12c41c164993e3cd7dbcfa1b555f'
WEBP_SHA='2fdc1b4e3c1e99ee6b00d56de19af15f5589b62c0ecf850f27352c90bd1a162a'
MARK='physics045-safe-reading-only'
ARTICLE_SHA='b65dcc78fda9a8773218c9d0cc11aea87fb33681a25f1b0dcc9babcfc62e4d59'
PARA_SHA=['4a5a3bfcac187db810dab7cc8774addc0168cec4b26a985bc594c7423180b55c','d6977ae62fe1d9f81d7dc8383767f16b81a227d68454399eb5052fba328647a9']
VOICE_SHA='a2aa0343c3bb09908ade8e1d48378fcf5cb4b59acbab3a66734dfa6925680b41'
def update(get,stage):
 stage=Path(stage);m=json.loads((stage/'manifest-physics1-045.json').read_text())[0];r=next(x for x in json.loads((stage/'science-review.json').read_text())['images'] if x['key']==m['key'])
 assert m['key']=='物理_1/045' and m['role']==r['role']=='safety-educational' and m['coverage_counted']==r['coverage_counted']==False and r['verdict']=='PASS' and r['native_reviewed'] and r['mobile_390_reviewed']
 assert m['sha256']==r['sha256']==SOURCE_SHA and m['mobile_sha256']==MOBILE_SHA
 raw=(stage/'physics1-045.png').read_bytes();assert sha(raw)==SOURCE_SHA and sha((stage/'physics1-045-390.png').read_bytes())==MOBILE_SHA
 im=Image.open(io.BytesIO(raw)).convert('RGB');assert im.size==(1600,1120)
 buf=io.BytesIO();im.save(buf,format='WEBP',quality=90,method=6,exact=True);data=buf.getvalue();assert sha(data)==WEBP_SHA
 out={}
 def save(p,b):
  if b!=get(p):out[p]=b
 q=next(q for q in decode(get(Path('电子版/data/vols/物理_1.js')))['articles'] if q['n']==N)
 assert sha(json.dumps(q,ensure_ascii=False,sort_keys=True).encode())==ARTICLE_SHA and q['publicArchiveOnly'] is True and [sha(t.encode()) for t in q['paras']]==PARA_SHA and [sha(x['text'].encode()) for x in q['notes'] if x.get('speakOnly')]==[VOICE_SHA]
 for modes in decode(get(Path('kids-stage-pool.js'))).values():assert not any(x[1:3]==[K,N] for x in modes)
 assert not any(x[1:3]==[K,N] for x in decode(get(Path('kids-article-pool.js'))))
 CAP=html.escape(m['caption']);ALT=html.escape(m['alt'],quote=True);url=m['source'];label=html.escape(m['source_label']);assert url=='https://openstax.org/books/physics/pages/1-introduction'
 figure=f'<figure class="swhy-added-fig swhy-evidence" data-new-illustration data-safety-aux="{MARK}" data-after-paragraph="2"><div class="swhy-evidence-piece"><div class="swhy-mechanism-art"><img src="../../assets/supplement-figures/{ASSET}" width="1600" height="1120" loading="lazy" alt="{ALT}"></div><p><strong>{CAP}</strong> 原创安全阅读辅助，非照片。<a href="{url}">{label}</a>。</p></div><figcaption>安全辅助阅读图｜不计科学主图覆盖</figcaption></figure>'
 def fix(s):
  assert not re.search(r'data-(?:kids-answer|reading-lens|new-note)',s)
  body=re.search(r'<div class="body" data-public-archive-only[^>]*>(.*?)</div>',s,re.S)
  if figure not in s:
   assert body and [sha(html.unescape(re.sub(r'<[^>]+>','',x)).encode()) for x in re.findall(r'<p>.*?</p>',body[1],re.S)]==PARA_SHA
   s=s[:body.end()-6]+figure+s[body.end()-6:]
  assert s.count(figure)==1 and s.count(ASSET)==1 and s.count('<figure')==1
  return s
 p=Path('电子版/export/物理_1/045.html');save(p,fix(get(p).decode()).encode())
 p=Path('电子版/export/books/物理_1.html');s,k=re.subn(section(N),lambda m:fix(m[0]),get(p).decode(),flags=re.S);assert k==1;save(p,s.encode())
 save(Path('电子版/assets/supplement-figures')/ASSET,data)
 p=Path('电子版/assets/kids-answer.js');s=get(p).decode();approved=json.loads(re.search(r'const approvedFigures = (\{.*?\});',s)[1]);assert not approved.get('物理_1/045')
 old='const safeAux132 = archive132'
 new=f"""if (volume==='物理_1' && number===45 && archivePage) {{
                if (file!=='{ASSET}' || fig.getAttribute('data-safety-aux')!=='{MARK}' || Number(fig.getAttribute('data-after-paragraph'))!==2 || images.length!==1 || figures.filter(x=>x.getAttribute('data-safety-aux')==='{MARK}').length!==1) return [];
                const alt=img.getAttribute('alt')||'', cap=fig.querySelector('figcaption')?.textContent.trim()||alt;
                return [{{src:pic.href,alt,width:Number(img.getAttribute('width'))||0,height:Number(img.getAttribute('height'))||0,caption:cap,captionParts:captionParts(img,fig,cap,url,pic,images.length),after:2,safeAux045:true}}];
              }}
              """+old
 if new not in s:assert s.count(old)==1;s=s.replace(old,new,1)
 assert s.count(new)==1;save(p,s.encode())
 p=Path('电子版/assets/app.js');s=get(p).decode()
 old="    var archive132 = !!a.publicArchiveOnly && v==='《十万个为什么》气象_1' && num===132;"
 new=f"""    var archive045 = !!a.publicArchiveOnly && v==='《十万个为什么》物理_1' && num===45;
    if (archive045 && !a.publicSafeView && window.SWHY_KIDS_ANSWER) return window.SWHY_KIDS_ANSWER.load(v,num).then(function(data) {{
      var cur=currentArticle(volCache[state.v]); if (state.v!==v || !cur || cur.n!==num) return;
      return compose(((data && data.images)||[]).filter(x=>x.safeAux045===true && new URL(x.src,location.href).pathname.endsWith('/{ASSET}')));
    }});
"""+old
 if new not in s:assert s.count(old)==1;s=s.replace(old,new,1)
 assert s.count(new)==1;save(p,s.encode());return out
