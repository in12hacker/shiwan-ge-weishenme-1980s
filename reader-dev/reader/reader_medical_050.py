from pathlib import Path
import json,re,io,hashlib
import reader1573 as m,apply_reviewed_batch as h
V='医学_1';P=Path('电子版/export')/V/'050.html';B=Path('电子版/export/books')/(V+'.html');L=Path('电子版/data/vols')/(V+'.js');K=Path('电子版/assets/kids-answer.js')
def update(get,main,aux,guide,review):
 assert main['key']==aux['key']==guide['key']=='医学_1/050'
 assert main['role']=='science-main' and main['coverage_counted'] and aux['role']=='science-auxiliary' and not aux['coverage_counted']
 for row in (main,aux):
  a=next(x for x in review if x['sha256']==row['sha256']);assert a['verdict']=='PASS' and a['role']==row['role'] and a['native_reviewed'] and a['mobile_390_reviewed']
  assert hashlib.sha256(Path(row['path']).read_bytes()).hexdigest()==row['sha256']
 q=next(x for x in m.decode(get(L))['articles'] if x['n']==50)
 out={};after=len(q['paras']);assert after==8 and q['title']==main['title']==aux['title']==guide['title']
 assert main['source']==guide['source'] and main['source_label']==guide['source_label'] and main.get('sources_additional')==guide.get('sources_additional')
 mainname=f"review-{Path(main['path']).stem}-{main['sha256'][:12]}.webp";auxname=f"review-{Path(aux['path']).stem}-{aux['sha256'][:12]}.webp"
 im=h.native_png(Path(aux['path']));w,he=im.size
 buf=io.BytesIO();im.save(buf,format='WEBP',quality=90,method=6,exact=True);data=buf.getvalue()
 ap=Path('电子版/assets/supplement-figures')/auxname
 if get(ap)!=data:out[ap]=data
 extra='<br><span data-natural-physiology-note=""><strong>自然生理补充：</strong>'+h.esc(guide['modern'])+'</span>'
 figure=(f'<figure class="swhy-added-fig swhy-evidence" data-new-illustration data-science-auxiliary="natural-physiology" data-after-paragraph="{after}"><div class="swhy-evidence-piece"><div class="swhy-mechanism-art"><img src="../../assets/supplement-figures/{auxname}" width="{w}" height="{he}" loading="lazy" alt="{h.esc(aux["alt"])}"></div><p><strong>{h.esc(aux["caption"])}</strong> {h.credit(aux)} {h.link(aux["source"],aux["source_label"])}。 {h.srcs(aux)}</p></div><figcaption>新增科普图｜科学辅图（不计主图覆盖）｜{h.esc(aux["title"])}</figcaption></figure>')
 def edit(s):
  rx=r'<figure\b[^>]*data-mechanism-reviewed[^>]*>[\s\S]*?</figure>';hits=[x for x in re.finditer(rx,s) if mainname in x[0]];assert len(hits)==1
  x=hits[0];f=x[0];assert f.count('data-after-paragraph="8"')==1
  if 'data-natural-physiology-note' in f:
   assert f.count(extra)==1 and s.count(figure)==1;return s
  assert f.count('</p></div><figcaption>')==1 and auxname not in s
  f=f.replace('</p></div><figcaption>',extra+'</p></div><figcaption>',1)
  return s[:x.start()]+f+figure+s[x.end():]
 s=get(P).decode();z=edit(s)
 if z!=s:out[P]=z.encode()
 bk=get(B).decode();z,k=re.subn(m.section(50),lambda x:edit(x[0]),bk,flags=re.S);assert k==1
 if z!=bk:out[B]=z.encode()
 a=get(K).decode();mm=re.search(r'const approvedFigures = (\{[^\n]+\});',a);mp=json.loads(mm[1]);old=mp[main['key']]
 assert old in ([mainname],[mainname,auxname])
 if old==[mainname]:mp[main['key']]=[mainname,auxname];out[K]=(a[:mm.start(1)]+json.dumps(mp,ensure_ascii=False,separators=(',',':'))+a[mm.end(1):]).encode()
 return out
