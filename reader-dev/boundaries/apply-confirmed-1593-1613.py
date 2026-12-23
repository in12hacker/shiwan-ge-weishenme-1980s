#!/usr/bin/env python3
"""Fresh paper-confirmed 1593/1603/1613 correction pack. Default dry-run; apply only to explicit candidate checkout."""
import argparse,json,re,hashlib,sys
from pathlib import Path
V='物理_1';P='《十万个为什么》'+V
AUTH={4:('山边石','周扃',12),13:('王變山','张秉德',26)}
MOVES=[
 ('p041_0.jpg',23,22,'cc68dd23805cd6361c7feb02aa3ec81188d24f9fb94896c23dc62ab32b7b8434'),
 ('p045_0.jpg',26,25,'bcc85536fc23e85af991fc1e7c1f3fc339aae9232b4a5f1a4d16acd09037068f'),
 ('p046_0.jpg',27,26,'c4caf62501c21775897f51f5dfb863d1b10e3950c7554c1ec3e211b2f9c9ab48'),
 ('p049_0.jpg',29,28,'5833319f1ae641312b55ea3d5f2f08bd07f9e78ef91502120e9267adf279ebae'),
 ('p051_0.jpg',30,29,'e2858164d170e54c6e00973866197e75572c2f12f7642268aa54c476e0ac5d04')]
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
volkey=f'电子版/data/vols/{V}.js';illuskey='电子版/data/illus.js';bookkey=f'电子版/export/books/{V}.html'
parser=argparse.ArgumentParser();parser.add_argument('checkout',type=Path);parser.add_argument('--part',choices=['all','authors','figures'],default='all');parser.add_argument('--apply',action='store_true')
a=parser.parse_args();R=a.checkout.resolve()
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
print(json.dumps({'part':a.part,'changes':changes,'count':len(changes),'repeatInMemoryChanges':0,'preservedPaperSHA256':PDF_SHA,'preservedOriginalAssets':[{'file':x[0],'sha256':x[3]} for x in MOVES],'guardedAuthorChanges':AUTH,'guardedFigureMoves':[[x[0],x[1],x[2]] for x in MOVES],'actualInputPath':str(R),'isDryRun':not a.apply},ensure_ascii=False,indent=2))
if a.apply:
 for k in changes:(R/k).write_text(out[k])
