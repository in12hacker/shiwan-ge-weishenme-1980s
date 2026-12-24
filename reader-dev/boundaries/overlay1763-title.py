#!/usr/bin/env python3
"""Fresh paper title metadata restoration. Never changes original paragraphs or audience eligibility."""
import argparse,json,re,hashlib,html
from pathlib import Path
V='物理_2';PID='《十万个为什么》'+V;sha='572cd189df74f9dfa6f6fd309a6296df8f16496161e054ec05a2c760add022f4'
S={1763:{61:('为什么电灯下面的影子很清楚，日光灯下影子却不太清楚？','为什么电灯下面的影子很清楚，日光灯下的影子却不太清楚？',94)}}
def read(s):
 p,e,b=s.partition('=');q=b.rstrip(';\n\r');return p,json.loads(q),b[len(q):]
def render(p,d,z):return p+'='+json.dumps(d,ensure_ascii=False,separators=(',',':'))+z
def match_title(t,old,new):
 assert t in (old,new);return new
def transform(files,batch):
 out=files.copy();A=S[batch]
 dpre,vol,dtail=read(out[volkey]);spre,search,stail=read(out[searchkey]);lpre,pool,ltail=read(out[legacy]);apre,aged,atail=read(out[stages])
 for n,(old,new,page) in A.items():
  a=next(x for x in vol['articles'] if x['n']==n);assert a['page']==page;a['title']=match_title(a['title'],old,new)
  q=[x for x in vol['toc'] if x[0]==n];assert len(q)==1 and q[0][2]==page;q[0][1]=match_title(q[0][1],old,new)
  q=[x for x in search if x[0]==PID and len(x)>4 and x[4]==n];assert len(q)==1 and q[0][1]==page;q[0][2]=match_title(q[0][2],old,new)
  def update(r):
   hit=[x for x in r if x[1]==PID and x[2]==n]
   for x in hit:x[0]=match_title(x[0],old,new)
   return len(hit)
  l=update(pool);m=[update(x) for x in aged.values()]
  if n in (18,19):assert l==0 and all(x==0 for x in m), 'archival title must not enable random entry'
  def repl(z,prefix,suffix):
   a=prefix+html.escape(old,quote=False)+suffix;b=prefix+html.escape(new,quote=False)+suffix
   assert (z.count(a),z.count(b)) in ((1,0),(0,1)),(prefix,suffix)
   # 18's old string is a suffix of new long title; exact tag boundary anchors prevent nested replacements.
   return z.replace(a,b,1)
  f=key(n);z=out[f];z=repl(z,'<h1>','</h1>')
  # Title text is embedded with volume and/or page; change only exact source title inside the single title tag.
  i=z.index('<title>');j=z.index('</title>',i)+len('</title>');p=z[i:j]
  if new not in p:assert old in p;p=p.replace(old,new,1)
  assert new in p;out[f]=z[:i]+p+z[j:]
  b=out[bookkey];m=re.search(r'<a href="#a'+f'{n:03}'+r'">([^<]+)</a>',b);assert m
  part=m.group(0)
  if new not in part:assert old in part;part=part.replace(old,new,1)
  b=b[:m.start()]+part+b[m.end():]
  marker=f'<section class="article" id="a{n:03}"><h1>'
  out[bookkey]=repl(b,marker,'</h1>')
 out[volkey]=render(dpre,vol,dtail);out[searchkey]=render(spre,search,stail);out[legacy]=render(lpre,pool,ltail);out[stages]=render(apre,aged,atail)
 return out
def key(n):return f'电子版/export/{V}/{n:03}.html'
volkey=f'电子版/data/vols/{V}.js';bookkey=f'电子版/export/books/{V}.html';searchkey='电子版/data/search.js';legacy='kids-article-pool.js';stages='kids-stage-pool.js'
