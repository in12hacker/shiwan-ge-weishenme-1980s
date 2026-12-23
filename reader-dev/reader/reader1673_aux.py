from pathlib import Path
import re,json,html,io
from PIL import Image
from reader1573 import decode,sha,section,plain
V='物理_1';K='《十万个为什么》'+V
L=Path('电子版/data/vols')/(V+'.js');B=Path('电子版/export/books')/(V+'.html');P=lambda n:Path('电子版/export')/V/f'{n:03}.html'
ROWS={
83:('72077effc91b0d9760bfab013bc0cb4034b16110839cb996e1ab2a57ce79e315','4f9dfda4ce99349abcb0fa55d864722e3834441eeda1b77b85d4b3ed07ce8e5b','cb3625364a49fc0109332e61996f9bf9e84beb12ff992e0e7358df9478b7933e','https://www.un.org/disarmament/'),
84:('06c18bf59594d7c252f42653ee34e39d78e755a828a1b78a85f8ad5aaa9ada43','7f16d231f0d181ee5d5f4845d4abafd84e0a5e1a077c2596f5b7c686a3cb6794','694e3db699348dcf505bf684a99ed6973450c7265c7125d6346839e47a53ebca','https://www.nasa.gov/learning-resources/'),
86:('f4232732a14300ae23c718b3c3943c1c9afd2bb8eaf991d1e6c5b1f52e8d29e1','00c4eeb8ece3c62a6d7cfb897b5c6504c65bf83688b343428266f7d66490c078','f5e36d8ecf573dc8527209e7dde692b393ee57dc97d615199371aafa89b5e79f','https://www.nasa.gov/learning-resources/')}
def update(get,stage):
 stage=Path(stage);reviews=json.loads((stage/'science-review.json').read_text())['images']
 out={}
 def save(p,b):
  if b!=get(p):out[p]=b
 pool=decode(get(Path('kids-stage-pool.js')));legacy=decode(get(Path('kids-article-pool.js')))
 vol=decode(get(L));book=get(B).decode();table={};printtable={}
 for n,(src,mob,webp,url) in ROWS.items():
  m=json.loads((stage/f'manifest-physics1-{n:03}.json').read_text())[0];r=next(x for x in reviews if x['key']==m['key'])
  key=f'物理_1/{n:03}';assert m['key']==key and m['role']==r['role']=='safety-educational' and m['coverage_counted']==r['coverage_counted']==False and r['verdict']=='PASS' and r['native_reviewed'] and r['mobile_390_reviewed'] and not m.get('media_attribution')
  assert m['sha256']==r['sha256']==src and m['mobile_sha256']==mob and m['source']==url
  raw=(stage/f'physics1-{n:03}.png').read_bytes();assert sha(raw)==src and sha((stage/f'physics1-{n:03}-390.png').read_bytes())==mob
  im=Image.open(io.BytesIO(raw)).convert('RGB');assert im.size==(1600,1120)
  buf=io.BytesIO();im.save(buf,format='WEBP',quality=90,method=6,exact=True);data=buf.getvalue();assert sha(data)==webp
  q=next(x for x in vol['articles'] if x['n']==n);assert q.get('publicArchiveOnly') is True and len(q['paras'])==1 and q['paras'][0]==q['summary'] and len([x for x in q['notes'] if x.get('speakOnly')])==1
  if n==86:assert q['end']==q['last']==165
  assert all(not any(x[1:3]==[K,n] for x in vals) for vals in pool.values()) and not any(x[1:3]==[K,n] for x in legacy)
  asset=f'review-physics1-{n:03}-safety-aux-{src[:12]}.webp';mark=f'physics{n:03}-archive-safe-reading-only';table[key]=[asset,mark,1];printtable[str(n)]=asset
  cap=html.escape(m['caption']);alt=html.escape(m['alt'],quote=True);label=html.escape(m['source_label'])
  fig=f'<figure class="swhy-added-fig swhy-evidence" data-new-illustration data-safety-aux="{mark}" data-after-paragraph="1"><div class="swhy-evidence-piece"><div class="swhy-mechanism-art"><img src="../../assets/supplement-figures/{asset}" width="1600" height="1120" loading="lazy" alt="{alt}"></div><p><strong>{cap}</strong> 原创安全阅读辅助，非照片。<a href="{html.escape(url,quote=True)}">{label}</a>。</p></div><figcaption>安全辅助阅读图｜不计科学主图覆盖</figcaption></figure>'
  def fix(s):
   assert 'data-public-archive-only' in s and not re.search(r'data-(?:kids-answer|reading-lens|new-note)',s)
   if fig not in s:
    ps=[x for x in re.finditer(r'<p\b[^>]*>.*?</p>',s,re.S) if plain(x[0])==q['paras'][0]]
    assert len(ps)==1;s=s[:ps[0].end()]+'\n'+fig+s[ps[0].end():]
   assert s.count(fig)==s.count(asset)==s.count('<figure')==1
   return s
  p=P(n);save(p,fix(get(p).decode()).encode());book,c=re.subn(section(n),lambda x:fix(x[0]),book,flags=re.S);assert c==1
  save(Path('电子版/assets/supplement-figures')/asset,data)
 save(B,book.encode())
 p=Path('电子版/assets/kids-answer.js');s=get(p).decode();approved=json.loads(re.search(r'const approvedFigures = (\{.*?\});',s)[1]);assert not any(approved.get(key) for key in table)
 old='const ordinaryAux1663 = '
 tbl=json.dumps(table,ensure_ascii=False,separators=(',',':'))
 new=f"""const archiveAux1673 = {tbl}[volume+'/'+String(number).padStart(3,'0')];
              if (archiveAux1673 && archivePage) {{
                const [asset,mark,anchor]=archiveAux1673;
                if (file!==asset || fig.getAttribute('data-safety-aux')!==mark || Number(fig.getAttribute('data-after-paragraph'))!==anchor || images.length!==1 || figures.filter(x=>x.getAttribute('data-safety-aux')===mark).length!==1) return [];
                const alt=img.getAttribute('alt')||'', cap=fig.querySelector('figcaption')?.textContent.trim()||alt;
                return [{{src:pic.href,alt,width:Number(img.getAttribute('width'))||0,height:Number(img.getAttribute('height'))||0,caption:cap,captionParts:captionParts(img,fig,cap,url,pic,images.length),after:anchor,safeAux1673:true}}];
              }}
              """+old
 if new not in s:assert s.count(old)==1;s=s.replace(old,new,1)
 assert s.count(new)==1;save(p,s.encode())
 p=Path('电子版/assets/app.js');s=get(p).decode();old="    var archive045 = !!a.publicArchiveOnly"
 tbl=json.dumps(printtable,separators=(',',':'))
 new=f"""    var archiveAsset1673 = a.publicArchiveOnly && v==='《十万个为什么》物理_1' && {tbl}[String(num)];
    if (archiveAsset1673 && !a.publicSafeView && window.SWHY_KIDS_ANSWER) return window.SWHY_KIDS_ANSWER.load(v,num).then(function(data) {{
      var cur=currentArticle(volCache[state.v]); if (state.v!==v || !cur || cur.n!==num) return;
      return compose(((data && data.images)||[]).filter(x=>x.safeAux1673===true && new URL(x.src,location.href).pathname.endsWith('/'+archiveAsset1673)));
    }});
"""+old
 if new not in s:assert s.count(old)==1;s=s.replace(old,new,1)
 assert s.count(new)==1;save(p,s.encode());return out
