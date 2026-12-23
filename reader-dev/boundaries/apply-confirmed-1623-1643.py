#!/usr/bin/env python3
"""Fresh paper-confirmed 1623–1643 metadata and figure-boundary corrections. No original text edits."""
import argparse,json,re,hashlib,sys
from pathlib import Path
V='物理_1';P='《十万个为什么》'+V
BATCH_AUTH={1623:{33:('', '阎卫东',57),39:('张秉徳','张秉德',67)},1633:{43:('张乗德','张秉德',75),46:('王燮山','杨建廷',80),49:('张乗徳','张秉德',84)},1643:{}}
BATCH_END={1623:{39:(68,67,40)},1633:{43:(76,75,44),49:(85,84,50)},1643:{60:(106,105,61)}}
BATCH_MOVES={1623:[('p069_0.jpg',41,40,'568f80a9d631acdf833b625103e133070a1ec1887b836026716505ed83c46e8b')],1633:[],1643:[('p097_0.jpg',57,56,'a56b3d571d2f05a495c6a48ca4433acd18c4e53370171c2f50e2cb4aa7c6ceae'),('p099_0.jpg',58,57,'715913ffd6000256824c671b1da18b028e605aef4c95ab17e4e0199f4692b407'),('p101_0.jpg',59,58,'8092cdf9f80a17904fcb2098c086a8fa004adcbc3757ab8e3e4603cc6fc08c73'),('p103_0.jpg',60,59,'158f811bbb4b1f64825148b471f1e3a9793587b2310c1f9a2c3299d3444b9861'),('p103_1.jpg',60,59,'b007ed99ca48a98396ecd54fe0db6b39f3122a0595711beef1dfd655ccb6ce1b'),('p107_0.jpg',62,61,'300690cc1058924ca1c06e2f9463fbba74506a816a67055994bffd85956e05ef')]}
PDF_SHA='80f65efe98ed046b7c3fbeca26e43b30798e85dd790202504160b1a1f29118f4'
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
 if old:
  assert (s.count(a),s.count(b)) in ((1,0),(0,1))
  return s.replace(a,b,1)
 if b in s:return s
 assert '<div class="author">' not in s
 body=s.index('<div class="body">');rare=s.find('<div class="rare-hint">',body);assert rare!=-1
 return s[:rare]+b+'\n'+s[rare:]
def page_end(s,start,old,new):
 a=f'印刷页 {start}—{old}';b=f'印刷页 {start}—{new}';assert (s.count(a),s.count(b)) in ((1,0),(0,1))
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
  oldmap=d['pageMap'][:]
  ai={a['n']:k for k,a in enumerate(d['articles'])}
  for n,(old,new,successor) in ENDS.items():
   a=mp[n];assert a['end']==a['last'] and a['end'] in (old,new)
   assert d['pageMap'][old] in (ai[n],ai[successor])
   a['end']=a['last']=new
   d['pageMap'][old]=ai[successor]
   k=key(n);out[k]=page_end(out[k],a['page'],old,new)
   z=sections(out[book],n)[2];out[book]=replace_section(out[book],n,page_end(z,a['page'],old,new))
  assert all(oldmap[k]==d['pageMap'][k] for k in range(len(oldmap)) if k not in {i[0] for i in ENDS.values()})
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
volkey=f'电子版/data/vols/{V}.js';illuskey='电子版/data/illus.js';bookkey=f'电子版/export/books/{V}.html'
parser=argparse.ArgumentParser();parser.add_argument('checkout',type=Path);parser.add_argument('--batch',required=True,type=int,choices=[1623,1633,1643]);parser.add_argument('--part',choices=['all','authors','figures'],default='all');parser.add_argument('--apply',action='store_true')
a=parser.parse_args();R=a.checkout.resolve();AUTH=BATCH_AUTH[a.batch];ENDS=BATCH_END[a.batch];MOVES=BATCH_MOVES[a.batch]
assert hashfile(R/(P+'.pdf'))==PDF_SHA
for name,_,_,sha in MOVES:assert hashfile(R/'电子版'/'assets'/'illus'/V/name)==sha
keys={volkey,illuskey,bookkey,*[key(x) for x in AUTH],*[key(x) for x in ENDS],*[key(x) for _,o,n,_ in MOVES for x in (o,n)]}
files={k:(R/k).read_text() for k in keys}
for k in (volkey,illuskey):
 prefix,v,suffix=readjs(files[k]);assert js(prefix,v,suffix)==files[k],f'source is not byte-reversible: {k}'
out=transform(files,a.part)
# exact preservation of body/pinyin/anchors and all other article fields; author is the single allowed change
_,d1,_=readjs(files[volkey]);_,d2,_=readjs(out[volkey])
for x,y in zip(d1['articles'],d2['articles']):
 assert x['n']==y['n'];assert {k:v for k,v in x.items() if k not in {'author','end','last'}}=={k:v for k,v in y.items() if k not in {'author','end','last'}}
assert {k:v for k,v in d1.items() if k not in {'articles','pageMap'}}=={k:v for k,v in d2.items() if k not in {'articles','pageMap'}}
# same multiset of entire registry object entries (including source URI, page, caption), no source removal
_,i1,_=readjs(files[illuskey]);_,i2,_=readjs(out[illuskey])
def flatten(reg):
 return sorted(json.dumps(y,sort_keys=True,ensure_ascii=False) for ids in reg.values() for xs in ids.values() for y in xs)
assert flatten(i1)==flatten(i2)
# test true idempotence on full transformed memory; no filesystem staging writes in dry run
assert transform(out,a.part)==out
changes=sorted(k for k in keys if files[k]!=out[k])
print(json.dumps({'part':a.part,'changes':changes,'count':len(changes),'repeatInMemoryChanges':0,'preservedPaperSHA256':PDF_SHA,'preservedOriginalAssets':[{'file':x[0],'sha256':x[3]} for x in MOVES],'batch':a.batch,'guardedAuthorChanges':AUTH,'guardedEndChanges':ENDS,'guardedFigureMoves':[[x[0],x[1],x[2]] for x in MOVES],'actualInputPath':str(R),'isDryRun':not a.apply},ensure_ascii=False,indent=2))
if a.apply:
 for k in changes:(R/k).write_text(out[k])
