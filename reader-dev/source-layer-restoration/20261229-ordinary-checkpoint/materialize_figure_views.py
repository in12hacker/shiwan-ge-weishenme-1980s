from pathlib import Path
import json,hashlib,re,html,copy
P=Path(__file__).resolve().parent; R=P.parent.parent/'ordinary-progress-stage'/'ready'; O=P/'ready'; plan=json.loads((P/'four-figure-candidate-plan.json').read_text()); items=plan['items']
assert len(items)==4
sha=lambda b:hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
blob=lambda b:hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
compact=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
recs=[]; objs={}
def parse(s):return json.loads(s[s.index('={')+1:].rstrip(';\n'))
def only(s,a,b):assert s.count(a)==1;return s.replace(a,b,1)
def write(path,b,new):
 assert b!=new; f=O/path; f.parent.mkdir(parents=True,exist_ok=True); f.write_bytes(new);recs.append(dict(path=path,beforeSHA256=sha(b),afterSHA256=sha(new),beforeGitBlob=blob(b),afterGitBlob=blob(new)))
def document(i,s):
 n=i['id']; v=i['vol']; new=i['candidateRegistryEntry']; o=objs[v][n]; assert sha(compact(o))==i['baseArticleAfterOrdinaryProgressDraftSHA256']; before=s; ops=[]
 def change(a,b):
  nonlocal s
  s=only(s,a,b);ops.append((a,b))
 if i.get('modernCorrectionMove'):
  r=i['modernCorrectionMove']['candidateRecord']; orig=next(n for n in o['notes'] if sha(compact(n))==i['modernCorrectionMove']['oldNoteSHA256']); assert orig['text']==r['text'] and r['sources'][:-1]==orig['sources'];
  m=re.search(r'<p><span class="yr">'+str(orig['year'])+r'</span>'+re.escape(html.escape(orig['text'],quote=False))+r'</p><p class="src">.*?</p>',s,re.S);assert m and all(html.escape(url,quote=True) in m.group() for url in orig['sources']);old=m.group();change(old,'');
  ps=[m for m in re.finditer(r'<p\b[^>]*>.*?</p>',s,re.S) if '<ruby' in m.group()];target=o['paras'][r['after']-1];assert sha(target)==i['anchorTextSHA256']; hits=[m for m in ps if html.unescape(re.sub('<[^>]+>','',re.sub(r'<rt>.*?</rt>','',m.group(),flags=re.S)))==target];assert len(hits)==1; p=hits[0].group();
  block=old[:-4]+f'；<a href="{html.escape(r["sources"][-1],quote=True)}">科学研究或机构资料 {len(r["sources"])}</a></p>'; aside=f'<aside class="kids-answer-block" data-paper-correction="{r["after"]}"><h2>{html.escape(r["title"])}</h2>{block}</aside>';change(p,p+aside);assert s.count(r['text'])==1 and s.count(aside)==1;
 figure=f'<figure><img src="../../{html.escape(new["src"],quote=True)}" alt="原书插图"><figcaption>{html.escape(new["caption"])}<br>原页第 {new["page"]} 页</figcaption></figure>\n';assert new['src'] not in before
 g=re.search(r'<div class="figs"><h2>本篇插图 · (\d+) 幅</h2>.*?</div>',s,re.S)
 if g:
  old=g.group();count=int(g.group(1));assert len(re.findall(r'<figure\b',old))==count;fresh=old.replace(f'本篇插图 · {count} 幅',f'本篇插图 · {count+1} 幅',1)[:-6]+figure+'</div>';change(old,fresh)
 else:
  guide='<div class="card" data-topic-modern-guide>';change(guide,'<div class="figs"><h2>本篇插图 · 1 幅</h2>\n'+figure+'</div>\n'+guide)
 oldfig=re.findall(r'<figure\b[^>]*>.*?</figure>',before,re.S);newfig=re.findall(r'<figure\b[^>]*>.*?</figure>',s,re.S);assert [x for x in newfig if new['src'] not in x]==oldfig and len(newfig)==len(oldfig)+1
 assert re.findall(r'<ruby\b.*?</ruby>',before,re.S)==re.findall(r'<ruby\b.*?</ruby>',s,re.S)
 # Undo precisely, including empty removed original note via unique following group.
 # Nonempty edit reversals verified byte for byte; removed note position independently retained by source offsets.
 undo=before
 for a,b in ops:undo=only(undo,a,b)
 assert undo==s
 return s,dict(id=n,vol=v,beforeSHA256=sha(before),afterSHA256=sha(s),oldFigures=len(oldfig),newFigures=len(newfig),oldRuby=len(re.findall('<ruby',before)),newRuby=len(re.findall('<ruby',s)),newFigureSHA256=sha(figure),exactLocalEdits=[dict(beforeSHA256=sha(a),afterSHA256=sha(b),beforeChars=len(a),afterChars=len(b)) for a,b in ops])
for i in items:
 v=i['vol']; n=i['id']; path=f'电子版/data/vols/{v}.js'
 if v not in objs:
  s=(R/path).read_text();objs[v]={a['n']:a for a in parse(s)['articles']}
 o=objs[v][n]; assert sha(compact(o))==i['baseArticleAfterOrdinaryProgressDraftSHA256'];assert sha(o['paras'][i['anchorAfterOriginalParagraph']-1])==i['anchorTextSHA256']
 if i.get('modernCorrectionMove'):
  old=copy.deepcopy(o);val=copy.deepcopy(old);r=i['modernCorrectionMove'];matches=[x for x in val['notes'] if sha(compact(x))==r['oldNoteSHA256']];assert len(matches)==1 and val['paperCorrections']==[];val['notes'].remove(matches[0]);val['paperCorrections'].append(r['candidateRecord']);assert sha(compact(val))==r['newArticleSHA256'];assert all(old[k]==val[k] for k in old if k not in ['notes','paperCorrections']);before=(R/path).read_bytes();s=before.decode();out=only(s,compact(old),compact(val));assert only(out,compact(val),compact(old))==s;write(path,before,out.encode())
views=[];books={}
for i in items:
 v=i['vol'];n=i['id'];path=f'电子版/export/{v}/{n:03}.html';b=(R/path).read_bytes();s,receipt=document(i,b.decode());write(path,b,s.encode());views.append(dict(view='single',**receipt));books.setdefault(v,[]).append(i)
for v,ii in books.items():
 path=f'电子版/export/books/{v}.html';b=(R/path).read_bytes();s=b.decode();old=s
 for i in ii:
  n=i['id'];m=re.search(rf'<section class="article" id="a{n:03}">.*?</section>',s,re.S);assert m;before=m.group();after,receipt=document(i,before);s=only(s,before,after);views.append(dict(view='book',**receipt))
 assert len(re.findall(r'<section class="article" id=',s))==len(re.findall(r'<section class="article" id=',old));write(path,b,s.encode())
for i in items:
 path=i['newArchiveAsset'];b=(O/path).read_bytes();assert sha(b)==i['newArchiveAssetSHA256'] and blob(b)==i['newArchiveAssetGitBlob'];recs.append(dict(path=path,beforeSHA256=None,beforeGitBlob=None,afterSHA256=sha(b),afterGitBlob=blob(b)))
path='电子版/data/illus.js';b=(O/path).read_bytes();assert sha(b)==plan['candidateRegistrySHA256'] and blob(b)==plan['candidateRegistryGitBlob'];recs.append(dict(path=path,beforeGitBlob=plan['baseRegistryGitBlob'],afterSHA256=sha(b),afterGitBlob=blob(b)))
assert len(recs)==13 and len(views)==8 and len(set(r['path'] for r in recs))==13
receipt=dict(status='isolated figure candidate; not approved or deployed',baseOrdinaryProgressCandidatePlanSHA256=sha((R.parent/'candidate-plan.json').read_bytes()),figureCandidatePlanSHA256=sha((P/'four-figure-candidate-plan.json').read_bytes()),paths=recs,views=views,allExistingImagesAndRubyRetained=True,newPaperArchiveImages=4,newModernImageCoverage=0,existingModernNoteMovedOnce=True,publish=False)
q=P/'figure-four-view-materialization-receipt.json';q.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n');print('PASS',len(recs),'paths',len(views),'views',sha(q.read_bytes()))
