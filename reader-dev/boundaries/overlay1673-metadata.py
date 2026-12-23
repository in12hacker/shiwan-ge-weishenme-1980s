#!/usr/bin/env python3
"""Pure metadata update for verified print boundary 085/086. Apply reader safety projection before publishing.
Never reads or copies dangerous historical content; source article arrays are preserved untouched.
"""
from pathlib import Path
import json,re,hashlib,copy
V='物理_1';PID='《十万个为什么》'+V
VOL=Path(f'电子版/data/vols/{V}.js');BOOK=Path(f'电子版/export/books/{V}.html')
def single(n):return Path(f'电子版/export/{V}/{n:03}.html')
def read(s):
 p,sep,b=s.partition('=');q=b.rstrip(';\n\r');return p,json.loads(q),b[len(q):]
def render(p,d,e):return p+'='+json.dumps(d,ensure_ascii=False,separators=(',',':'))+e
def change(z,old,new):
 assert (z.count(old),z.count(new)) in ((1,0),(0,1))
 return z.replace(old,new,1)
def section(s,n):
 i=s.index(f'<section class="article" id="a{n:03}">');j=s.index('</section>',i)+len('</section>');return i,j,s[i:j]
def update(base):
 """base(Path)->bytes. Returns a dictionary of changed files. No public body/asset operation."""
 keys=(VOL,BOOK,single(85),single(86));old={k:base(k) for k in keys};assert all(isinstance(b,bytes) for b in old.values())
 f={k:b.decode() for k,b in old.items()};out=f.copy()
 prefix,D,suffix=read(f[VOL]);assert render(prefix,D,suffix)==f[VOL]
 initial=copy.deepcopy(D);A={a['n']:a for a in D['articles']};ix={a['n']:k for k,a in enumerate(D['articles'])}
 assert len(A)==128 and max(A)==128 and not any(t[0]==129 for t in D['toc'])
 assert A[85]['page']==163 and A[85]['end']==164 and A[85]['author'] in ('全和钧','张国栋')
 assert A[86]['page']==164 and A[86]['end']==A[86]['last'] and A[86]['end'] in (165,168) and A[86]['author']=='张国栋'
 assert A[87]['page']==168 and A[87]['end']==169 and A[87]['author']=='林秀'
 A[85]['author']='张国栋';A[86]['end']=A[86]['last']=165
 # 166/167 have no public standalone article. Existing front end falls back to preceding *safe-projected* 086.
 for p in (166,167):
  assert D['pageMap'][p] in (-1,ix[86]);D['pageMap'][p]=-1
 assert D['pageMap'][168] in (ix[86],ix[87]);D['pageMap'][168]=ix[87]
 assert {k:v for k,v in D.items() if k not in ('articles','pageMap')}=={k:v for k,v in initial.items() if k not in ('articles','pageMap')}
 # Assert no paragraph, pinyin, anchor, safety note, or other metadata touched except the three known fields.
 for a,b in zip(initial['articles'],D['articles']):
  assert a['n']==b['n']
  fields={'author'} if a['n']==85 else {'end','last'} if a['n']==86 else set()
  assert {k:v for k,v in a.items() if k not in fields}=={k:v for k,v in b.items() if k not in fields}
 out[VOL]=render(prefix,D,suffix)
 rules={85:('<div class="author">（全和钧）</div>','<div class="author">（张国栋）</div>'),86:('印刷页 164—168','印刷页 164—165')}
 for n,(a,b) in rules.items():
  k=single(n);out[k]=change(f[k],a,b)
  i,j,z=section(out[BOOK],n);out[BOOK]=out[BOOK][:i]+change(z,a,b)+out[BOOK][j:]
 return {k:out[k].encode() for k in keys if out[k].encode()!=old[k]}
