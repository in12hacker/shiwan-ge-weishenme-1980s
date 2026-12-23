#!/usr/bin/env python3
"""Rebuild the independent boundary ledger from the recovered read-only Git book.
No canonical output is written. Exact current source SHA is separate from pre-reset claims.
"""
import hashlib,json,subprocess,sys
from pathlib import Path
repo=Path(sys.argv[1]).resolve()
R=repo/'电子版'
def dig(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(2**20),b''):h.update(b)
 return h.hexdigest()
def string_sha(o):
 return hashlib.sha256(json.dumps(o,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()).hexdigest()
def js(p):return json.loads(p.read_text().split('=',1)[1].rstrip(';\n'))
def git(*args):return subprocess.check_output(['git','-C',str(repo),*args],text=True).strip()
runs=[('气象_1',120,137,1564,137),('物理_1',1,120,1582,120),('物理_2',1,128,1702,128)]
protected={('气象_1',132),('气象_1',133),('气象_1',134),('气象_1',135),('气象_1',136),('物理_1',86),('物理_2',123),('物理_2',124),('物理_2',125),('物理_2',126),('物理_2',127),('物理_2',133)}
specific_ids={('气象_1',143),*(('物理_1',i) for i in range(121,129)),*(('物理_2',i) for i in range(129,134))}
restored={};rows=[];vols={}
for v,lo,hi,first,orig_max in runs:
 path=R/'data'/'vols'/(v+'.js');data=js(path); pdf=repo/('《十万个为什么》'+v+'.pdf')
 title_to={t[0]:(t[1],t[2]) for t in data['toc']}
 assert len(title_to)==len(data['articles'])
 vols[v]={'sourceJS':str(path.relative_to(repo)),'sourceJSsha256':dig(path),'originalPDF':str(pdf.relative_to(repo)),'originalPDFsha256':dig(pdf),'PDFPage1BasedOffset':data['offset'],'fixedFirstOrdinal':first,'originalStableCount':orig_max}
 last_orig=first-1
 amap={a['n']:a for a in data['articles']}
 for t in data['toc']:
  a=amap[t[0]];n=a['n'];omap=title_to[n];assert omap[0]==a['title'] and omap[1]==a['page']
  if n<=orig_max:
   if n<lo or n>hi:continue
   ordinal=first+n-lo;last_orig=ordinal
  else:
   if (v,n) not in specific_ids:continue
   ordinal=None
  ident=(v,n);restricted=ident in protected
  h=R/'export'/v/(f'{n:03}.html')
  row={'volume':v,'stableID':f'{n:03}','originalOrdinal':ordinal,'previousOriginalOrdinal':last_orig if ordinal is None else None,'paperStartFromRecoveredGit':a['page'],'paperEndFromRecoveredGit':a['end'],'PDF1BasedStart':a['page']+data['offset'],'PDF1BasedEnd':a['end']+data['offset'],'currentGitAuthor':a.get('author',''),'currentArticleJSONsha256':string_sha(a),'currentParasJSONsha256':string_sha(a.get('paras',[])),'currentSingleHTMLpath':str(h.relative_to(repo)),'currentSingleHTMLsha256':dig(h) if h.is_file() else None}
  if not restricted:row['currentGitTitle']=a['title']
  else:row['scope']='metadata only; do not expand historical method/technical details'
  if v=='气象_1':
   row['freshPaperCheck']='page-anchor-only, no historical technical content expanded' if 132<=n<=136 else 'fresh visual page boundaries, not a full line-by-line transcription'
  elif v=='物理_1' and (n<=32 or n==128):
   row['freshPaperCheck']='fresh visual page boundaries, not a full line-by-line transcription'
  else:
   row['freshPaperCheck']='not freshly re-opened after volume reset; previous paper audit remembered, old artifact unavailable'
  if ordinal is None:restored.setdefault(v,[]).append(n)
  rows.append(row)
actual=[r['originalOrdinal'] for r in rows if r['originalOrdinal'] is not None]
assert actual==list(range(1564,1830)),(actual[:15],actual[-15:])
assert len(rows)==280,(len(rows),restored)
assert restored=={'气象_1':[143],'物理_1':[128,121,122,123,124,125,126,127],'物理_2':[129,130,131,132,133]},restored
out={'purpose':'Independent recovery ledger, not a publication or prior-stage restoration. Historic source hashes separately recorded.','readOnlyGitHEAD':git('rev-parse','HEAD'),'readOnlyGitTree':git('rev-parse','HEAD^{tree}'),'gitTrackedStatus':git('status','--porcelain','--untracked-files=no'),'originalOrdinals':len(actual),'recoveredIndependentStableTopics':sum(len(x) for x in restored.values()),'restored':restored,'volumeSource':vols,'rows':rows}
print(json.dumps(out,ensure_ascii=False,indent=2))
