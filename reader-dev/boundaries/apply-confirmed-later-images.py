#!/usr/bin/env python3
"""Fresh ordinary historical image misattachments, only move existing bytes; archive-only cases excluded."""
import argparse,json,re,hashlib,sys
from pathlib import Path
BATCH={1693:('物理_1',[('p195_0.jpg',104,103,'e80c6f5830436fd651ab043dc4f3b20e73075f5e91c0d05b79e69ac8c31bd4b4')]),1703:('物理_2',[('p002_0.jpg',2,1,'a28a518c74299cf82dd9cfc1a1f45e5d8e6b91dd8c2ebe7eb9c91711cf52ece4')]),1713:('物理_2',[('p003_0.jpg',3,2,'af9c5b84ee45e145d2d0b27fb213e68da075fb474419f1fba3e3506e04cc789e')]),1733:('物理_2',[('p034_0.jpg',24,23,'486b4ce42d142e045a2e68974b165993d7b5d45b6ade17993698bc35c5628b93'),('p044_0.jpg',31,30,'c40dce6c16793e63c7e2ff90caab7c22bc42532dbdb404ae22b3a24241586a99')]),1743:('物理_2',[('p050_0.jpg',36,35,'a9dc87fdc82f9d27c0cba410bfb321fc64970733e1abe320112c5a94f291beb8'),('p056_0.jpg',39,38,'e7f9bbb161d8bf606655200c9bbd2858f47b30c4999c3e502c314f13ac1b2a2f')]),1823:('物理_2',[('p199_0.jpg',117,116,'5c608b9e82f6244d694d424f77986cc76311db4325eb7132df35f519769f1c53')])}
AUTH={}
PDF_SHAS={'物理_1':'80f65efe98ed046b7c3fbeca26e43b30798e85dd790202504160b1a1f29118f4','物理_2':'572cd189df74f9dfa6f6fd309a6296df8f16496161e054ec05a2c760add022f4'}
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def readjs(s):
 p,sep,body=s.partition('='); assert sep
 end=body[len(body.rstrip(';\n\r')):];return p, json.loads(body.rstrip(';\n\r')),end
def js(p,o,end):return p+'='+json.dumps(o,ensure_ascii=False,separators=(',',':'))+end
def mark(n):return f'<section class="article" id="a{n:03}">'
def sections(s,n):
 start=s.index(mark(n));end=s.index('</section>',start)+len('</section>');return start,end,s[start:end]
def replace_section(s,n,z):
 a,b,_=sections(s,n);return s[:a]+z+s[b:]
def author(s,old,new):
 a=f'<div class="author">（{old}）</div>';b=f'<div class="author">（{new}）</div>'
 assert (s.count(a),s.count(b)) in ((1,0),(0,1))
 return s.replace(a,b,1)
FRE=re.compile(r'<div class="figs">.*?</div>',re.S)
QRE=re.compile(r'<figure(?:\s[^>]*)?>.*?</figure>',re.S)
def figures(s):
 m=FRE.search(s)
 if not m:return None,[]
 fig=QRE.findall(m.group(0));assert fig
 assert len(FRE.findall(s))==1
 return m,fig
def findfig(s,name):
 m,fs=figures(s);matches=[f for f in fs if ('/'+name+'"') in f]
 assert len(matches)<=1
 return matches[0] if matches else None
def page_of(f):
 m=re.search(r'原页第\s*(\d+)\s*页',f)
 assert m,f[:120];return int(m.group(1))
def with_figures(s,fs):
 m,old=figures(s);fs=sorted(fs,key=page_of)
 def block():return '<div class="figs"><h2>本篇插图 · '+str(len(fs))+' 幅</h2>\n'+'\n'.join(fs)+'\n</div>'
 if m:return s[:m.start()]+(block() if fs else '')+s[m.end():]
 assert fs
 anchor='<div class="card" data-topic-modern-guide>'
 assert s.count(anchor)==1
 pos=s.index(anchor)
 return s[:pos]+block()+'\n'+s[pos:]
def move(s,t,name):
 f,g=findfig(s,name),findfig(t,name)
 assert bool(f)^bool(g)
 if not f:return s,t
 return with_figures(s,[x for x in figures(s)[1] if x!=f]),with_figures(t,figures(t)[1]+[f])
def transform(files,which):
 out=files.copy()
 book=bookkey
 if which in ('all','authors'):
  p,d,end=readjs(out[volkey]); mp={a['n']:a for a in d['articles']}
  for n,(old,new,pg) in AUTH.items():
   a=mp[n];assert a['end']==pg and a['author'] in (old,new);a['author']=new
   k=key(n);out[k]=author(out[k],old,new)
   z=sections(out[book],n)[2];out[book]=replace_section(out[book],n,author(z,old,new))
  out[volkey]=js(p,d,end)
 if which in ('all','figures'):
  p,d,end=readjs(out[illuskey]);r=d[P]
  for name,old,new,_ in MOVES:
   def matches(i):return [x for x in r.get(str(i),[]) if x['src'].endswith('/'+name)]
   a,b=matches(old),matches(new);assert (len(a),len(b)) in ((1,0),(0,1))
   if a:
    r[str(old)].remove(a[0])
    if not r[str(old)]:del r[str(old)]
    r.setdefault(str(new),[]).append(a[0]);r[str(new)].sort(key=lambda x:x.get('page',0))
   so,sn=key(old),key(new);out[so],out[sn]=move(out[so],out[sn],name)
   zo,zn=sections(out[book],old)[2],sections(out[book],new)[2]
   zo,zn=move(zo,zn,name)
   out[book]=replace_section(replace_section(out[book],old,zo),new,zn)
  out[illuskey]=js(p,d,end)
 return out
def key(x):return f'电子版/export/{V}/{x:03}.html'
illuskey='电子版/data/illus.js'
parser=argparse.ArgumentParser();parser.add_argument('checkout',type=Path);parser.add_argument('--batch',type=int,choices=BATCH,required=True);parser.add_argument('--part',choices=['all','authors','figures'],default='all');parser.add_argument('--apply',action='store_true')
a=parser.parse_args();R=a.checkout.resolve();V,MOVES=BATCH[a.batch];P='《十万个为什么》'+V;PDF_SHA=PDF_SHAS[V];volkey=f'电子版/data/vols/{V}.js';bookkey=f'电子版/export/books/{V}.html'
assert hashfile(R/(P+'.pdf'))==PDF_SHA
for name,_,_,sha in MOVES:assert hashfile(R/'电子版'/'assets'/'illus'/V/name)==sha
keys={volkey,illuskey,bookkey,*[key(x) for x in AUTH],*[key(x) for _,o,n,_ in MOVES for x in (o,n)]}
files={k:(R/k).read_text() for k in keys}
for k in (volkey,illuskey):
 prefix,v,suffix=readjs(files[k]);assert js(prefix,v,suffix)==files[k],f'source is not byte-reversible: {k}'
out=transform(files,a.part)
# exact preservation of body/pinyin/anchors and all other article fields; author is the single allowed change
_,d1,_=readjs(files[volkey]);_,d2,_=readjs(out[volkey])
for x,y in zip(d1['articles'],d2['articles']):
 assert x['n']==y['n'];assert {k:v for k,v in x.items() if k!='author'}=={k:v for k,v in y.items() if k!='author'}
assert {k:v for k,v in d1.items() if k!='articles'}=={k:v for k,v in d2.items() if k!='articles'}
# same multiset of entire registry object entries (including source URI, page, caption), no source removal
_,i1,_=readjs(files[illuskey]);_,i2,_=readjs(out[illuskey])
def flatten(reg):
 return sorted(json.dumps(y,sort_keys=True,ensure_ascii=False) for ids in reg.values() for xs in ids.values() for y in xs)
assert flatten(i1)==flatten(i2)
# test true idempotence on full transformed memory; no filesystem staging writes in dry run
assert transform(out,a.part)==out
changes=sorted(k for k in keys if files[k]!=out[k])
print(json.dumps({'batch':a.batch,'part':a.part,'changes':changes,'count':len(changes),'repeatInMemoryChanges':0,'preservedPaperSHA256':PDF_SHA,'preservedOriginalAssets':[{'file':x[0],'sha256':x[3]} for x in MOVES],'guardedAuthorChanges':AUTH,'guardedFigureMoves':[[x[0],x[1],x[2]] for x in MOVES],'actualInputPath':str(R),'isDryRun':not a.apply},ensure_ascii=False,indent=2))
if a.apply:
 for k in changes:(R/k).write_text(out[k])
