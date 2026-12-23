#!/usr/bin/env python3
"""Sync stable-ID search payload after separately verified paper body/author patches."""
import argparse,json
from pathlib import Path
S={1663:('物理_1',122,'这是什么缘故？','这是什么缘故呢？'),1793:('物理_2',89,'（林瑞五）','')}
def read(s):
 a,b,c=s.partition('=');q=c.rstrip(';\n\r');return a,json.loads(q),c[len(q):]
def render(a,d,z):return a+'='+json.dumps(d,ensure_ascii=False,separators=(',',':'))+z
ap=argparse.ArgumentParser();ap.add_argument('checkout',type=Path);ap.add_argument('--batch',type=int,choices=S,required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args();r=a.checkout.resolve();v,n,old,new=S[a.batch];p=r/'电子版/data/search.js';raw=p.read_text();prefix,d,tail=read(raw);assert render(prefix,d,tail)==raw
_,vol,_=read((r/'电子版/data/vols'/f'{v}.js').read_text());article=next(z for z in vol['articles'] if z['n']==n);target=''.join(article['paras'])
c=[x for x in d if x[0]=='《十万个为什么》'+v and len(x)>4 and x[4]==n];assert len(c)==1 and c[0][2]==article['title'];q=c[0][3]
if old in q:
 assert q.count(old)==1;q=q.replace(old,new,1)
assert q.replace('\n','')==target,'apply paper patch first; stale or unrelated search row refused'
c[0][3]=q;out=render(prefix,d,tail);print(json.dumps({'batch':a.batch,'stableID':n,'changed':int(raw!=out),'dry':not a.apply,'exactTargetMatch':True},ensure_ascii=False))
if a.apply and raw!=out:p.write_text(out)
