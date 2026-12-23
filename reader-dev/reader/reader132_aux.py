from pathlib import Path
import re,json,hashlib,html,io
from PIL import Image
from reader1573 import decode,sha,section
V='气象_1';K='《十万个为什么》'+V;N=132
ASSET='review-weather1-132-safety-aux-f960b2fe61b7.webp'
SOURCE_SHA='f960b2fe61b7a62c13b4167bce1ce04f4ea6c638af033a9482f397669e169586'
MOBILE_SHA='4a308e5497cc6290bc2ea10539ebfeb9f20dcbb37b1b80dbd311392f476b0aec'
WEBP_SHA='4ca321a5d2e297f7ec19881e7794e3552656b646418129de10c2478af69c53f1'
MARK='weather132-civil-safety-only'
SUMMARY='这篇文章从20世纪的历史事件谈天气。放到今天的日常生活，天气观测帮助我们了解风、云和降水，预报则说明未来可能出现什么变化；预报会随新观测更新。'
VOICE='本篇保留作历史资料，不提供面向儿童的原文连播。想了解天气，可以读相邻的气压、云和风等民用气象题。'
def update(get,stage):
 stage=Path(stage);m=json.loads((stage/'manifest-weather1-132.json').read_text())[0];checks=json.loads((stage/'science-review.json').read_text())['images'];r=next(x for x in checks if x['key']==m['key'])
 assert m['key']=='气象_1/132' and m['role']==r['role']=='safety-educational' and m['coverage_counted']==r['coverage_counted']==False and r['verdict']=='PASS' and r['native_reviewed'] and r['mobile_390_reviewed']
 assert m['sha256']==r['sha256']==SOURCE_SHA and m['mobile_sha256']==MOBILE_SHA
 raw=(stage/'weather1-132.png').read_bytes();assert sha(raw)==SOURCE_SHA and sha((stage/'weather1-132-390.png').read_bytes())==MOBILE_SHA
 im=Image.open(io.BytesIO(raw)).convert('RGB');assert im.size==(1600,1120)
 buf=io.BytesIO();im.save(buf,format='WEBP',quality=90,method=6,exact=True);data=buf.getvalue();assert sha(data)==WEBP_SHA
 out={}
 def save(p,b):
  if b!=get(p):out[p]=b
 q=next(q for q in decode(get(Path('电子版/data/vols/气象_1.js')))['articles'] if q['n']==132);assert q['publicArchiveOnly'] is True and q['paras']==[SUMMARY] and [x['text'] for x in q['notes'] if x.get('speakOnly')]==[VOICE]
 for modes in decode(get(Path('kids-stage-pool.js'))).values():assert not any(x[1:3]==[K,132] for x in modes)
 assert not any(x[1:3]==[K,132] for x in decode(get(Path('kids-article-pool.js'))))
 CAP=html.escape(m['caption']);ALT=html.escape(m['alt'],quote=True);url=m['source'];label=html.escape(m['source_label']);assert url=='https://public.wmo.int/themes/weather'
 figure=f'<figure class="swhy-added-fig swhy-evidence" data-new-illustration data-safety-aux="{MARK}" data-after-paragraph="1"><div class="swhy-evidence-piece"><div class="swhy-mechanism-art"><img src="../../assets/supplement-figures/{ASSET}" width="1600" height="1120" loading="lazy" alt="{ALT}"></div><p><strong>{CAP}</strong> 原创民用安全阅读辅助，非照片。<a href="{url}">{label}</a>。</p></div><figcaption>安全辅助阅读图｜不计科学主图覆盖</figcaption></figure>'
 body=f'<div class="body" data-public-archive-only data-safe-narration="{VOICE}"><p>{SUMMARY}</p>'
 def fix(s):
  assert not re.search(r'data-(?:kids-answer|reading-lens|new-note)',s)
  assert s.count(body)==1
  if figure not in s:
   assert s.count(body+'</div>')==1;s=s.replace(body+'</div>',body+figure+'</div>',1)
  assert s.count(figure)==1 and s.count(ASSET)==1 and s.count('<figure')==1
  return s
 p=Path('电子版/export/气象_1/132.html');save(p,fix(get(p).decode()).encode())
 p=Path('电子版/export/books/气象_1.html');b=get(p).decode();b,k=re.subn(section(132),lambda m:fix(m[0]),b,flags=re.S);assert k==1;save(p,b.encode())
 save(Path('电子版/assets/supplement-figures')/ASSET,data)
 p=Path('电子版/assets/kids-answer.js');s=get(p).decode();approved=json.loads(re.search(r'const approvedFigures = (\{.*?\});',s)[1]);assert not approved.get('气象_1/132')
 def change(s,old,new):
  if new in s:assert s.count(new)==1;return s
  assert s.count(old)==1,old
  return s.replace(old,new,1)
 old="        const figures = [...page.querySelectorAll('[data-new-illustration]')];"
 new="        const archive132 = volume==='气象_1' && number===132;\n        const archivePage = !!page.querySelector('[data-public-archive-only]');\n"+old
 s=change(s,old,new)
 old="          answer: page.querySelector('[data-kids-answer] p')?.textContent.trim() || '',\n          lens: lens?.textContent.trim() || '',"
 new="          answer: archive132 || archivePage ? '' : page.querySelector('[data-kids-answer] p')?.textContent.trim() || '',\n          lens: archive132 || archivePage ? '' : lens?.textContent.trim() || '',"
 s=change(s,old,new)
 old="if (!approved.includes(file) && !preserved) return [];"
 new=f"const safeAux132 = archive132 && archivePage && file==='{ASSET}' && fig.getAttribute('data-safety-aux')==='{MARK}' && Number(fig.getAttribute('data-after-paragraph'))===1 && images.length===1; if (archive132 || archivePage) {{ if (!safeAux132) return []; }} else if (!approved.includes(file) && !preserved) return [];"
 s=change(s,old,new)
 old="caption:cap, captionParts:captionParts(img,fig,cap,url,pic,images.length), after:Number(fig.getAttribute('data-after-paragraph'))"
 new=old+", safeAux132"
 s=change(s,old,new)
 old="          note: note ? { text:"
 new="          note: !archive132 && !archivePage && note ? { text:"
 s=change(s,old,new)
 old="          }),\n          note: !archive132"
 new="          }).filter((picture,index,list)=>!picture.safeAux132 || list.findIndex(x=>x.safeAux132)===index),\n          note: !archive132"
 s=change(s,old,new)
 save(p,s.encode())
 p=Path('电子版/assets/app.js');s=get(p).decode()
 old="    if (a.publicSafeView || a.publicArchiveOnly || !window.SWHY_KIDS_ANSWER) return compose([]);"
 new="    var archive132 = !!a.publicArchiveOnly && v==='《十万个为什么》气象_1' && num===132;\n    if (a.publicSafeView || (a.publicArchiveOnly && !archive132) || !window.SWHY_KIDS_ANSWER) return compose([]);"
 s=change(s,old,new)
 old="      if (!data) { toast('本篇尚未读入，请稍后再试打印'); return; }\n      return compose(data.images || [], data);"
 new=f"      if (!data) {{ if (archive132) return compose([]); toast('本篇尚未读入，请稍后再试打印'); return; }}\n      if (archive132) return compose((data.images || []).filter(x=>x.safeAux132===true && new URL(x.src,location.href).pathname.endsWith('/{ASSET}')));\n      return compose(data.images || [], data);"
 s=change(s,old,new)
 save(p,s.encode())
 return out
