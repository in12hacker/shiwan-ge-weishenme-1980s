#!/usr/bin/env python3
'''Local-only exact old/new patch encoding for independently verified candidate freezes. No network or repository writes.'''
import json,re,argparse,hashlib
from pathlib import Path
from paper_fidelity_minimal import ENC,jvol,jsearch,BLOB,SHA

def patch(old,new,offset=0):
 if old==new:return None
 l=0
 while l<min(len(old),len(new)) and old[l]==new[l]:l+=1
 r=0
 while r<min(len(old)-l,len(new)-l) and old[-1-r]==new[-1-r]:r+=1
 return {'start':offset+l,'end':offset+len(old)-r,'replacement':new[l:len(new)-r if r else len(new)]}

def exact_region(old,new,before,after):
 assert old.count(before)==1 and new.count(after)==1,'nonunique region';return patch(before,after,old.index(before))

def run(stage):
 paths=json.loads((stage/'delta-receipt.json').read_text()); ver=json.loads((stage/'verification.json').read_text()); assert not ver['blocked']; ids={e['id'] for e in ver['verified']}; result=[]
 for row in paths:
  p=row['path']; bo=(stage/'base'/p).read_bytes(); ao=(stage/'ready'/p).read_bytes();assert BLOB(bo)==row['before_blob'] and BLOB(ao)==row['after_blob'] and SHA(bo)==row['before_sha256'] and SHA(ao)==row['after_sha256'];old=bo.decode();new=ao.decode();patches=[]
  if '/data/vols/' in p:
   v=Path(p).stem; x,y=jvol(old),jvol(new);assert len(x['articles'])==len(y['articles']) and len(x['toc'])==len(y['toc'])
   for a,b in zip(x['articles'],y['articles']):
    assert a['n']==b['n']
    if a!=b:assert f'{v}/{a["n"]:03d}' in ids;patches.append(exact_region(old,new,ENC(a),ENC(b)))
   for a,b in zip(x['toc'],y['toc']):
    if a!=b:assert f'{v}/{a[0]:03d}' in ids;patches.append(exact_region(old,new,ENC(a),ENC(b)))
  elif p.endswith('/data/search.js'):
   x,y=jsearch(old),jsearch(new);assert len(x)==len(y)
   for a,b in zip(x,y):
    if a!=b:assert f'{a[0].removeprefix("《十万个为什么》")}/{a[4]:03d}' in ids;patches.append(exact_region(old,new,ENC(a),ENC(b)))
  elif '/export/books/' in p:
   v=Path(p).stem
   for sid in sorted(i for i in ids if i.startswith(v+'/')):
    n=sid.split('/')[-1]; pattern=r'<section class="article" id="a'+n+r'">.*?</section>';a=re.search(pattern,old,re.S);b=re.search(pattern,new,re.S);assert a and b
    if a[0]!=b[0]:patches.append(patch(a[0],b[0],a.start()))
    pattern=r'<a href="#a'+n+r'">[^<]*</a>';a=re.search(pattern,old);b=re.search(pattern,new)
    if a and b and a[0]!=b[0]:patches.append(patch(a[0],b[0],a.start()))
  else:patches=[patch(old,new)]
  patches=[q for q in patches if q];assert patches,p
  q=old;end=len(old)
  for op in sorted(patches,key=lambda x:x['start'],reverse=True):
   assert 0<=op['start']<=op['end']<=end,p;end=op['start'];q=q[:op['start']]+op['replacement']+q[op['end']:]
  assert q==new,p
  for op in patches:
   for k in ('start','end'):op[k]=len(old[:op[k]].encode('utf-16-le'))//2
  result.append({**row,'patches':patches})
 out=stage/'native-exact-patches.json';out.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')));print(len(result),'exact patches',SHA(out.read_bytes()))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('stage',type=Path);run(ap.parse_args().stage)
