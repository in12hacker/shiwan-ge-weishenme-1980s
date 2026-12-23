"""Compose 1593 verified science, paper evidence, exact reader projection."""
from pathlib import Path
import json,hashlib,sys,re
here=Path(__file__).parent;sys.path.insert(0,str(here/'reader'))
import reader089,reader1593,reader1573,apply_reviewed_batch,apply_paper_batch
repo=here.parent/'recovery-book-20261224';layers=[here/'release1573',here/'release1583'];stage=here/'1593';out=here/'release1593'
sha=lambda b:hashlib.sha256(b).hexdigest()
deletes={Path(x['path']) for l in layers for x in json.loads((l/'delta-receipt.json').read_text()) if x['sha256'] is None}
def read(p):return None if p in deletes else next(((l/p).read_bytes() for l in reversed(layers) if (l/p).is_file()),(repo/p).read_bytes() if (repo/p).is_file() else None)
d={}
def base(p):return d[p] if p in d else read(p)
for m in (reader089,reader1593):d.update(m.update(base))
for m in (reader089,reader1593):assert not m.update(base)
# exact paper-confirmed author only for 004, 013 is in next batch
vp=Path('电子版/data/vols/物理_1.js');old=base(vp);v=reader1573.decode(old);q=next(x for x in v['articles'] if x['n']==4);assert q['author']=='山边石' and q['end']==12;q['author']='周扃';d[vp]=reader1573.encode(old,v)
def author(s):
 assert s.count('<div class="author">（山边石）</div>')==1
 return s.replace('<div class="author">（山边石）</div>','<div class="author">（周扃）</div>',1)
ap=Path('电子版/export/物理_1/004.html');d[ap]=author(base(ap).decode()).encode()
bp=Path('电子版/export/books/物理_1.html');t,n=re.subn(reader1573.section(4),lambda m:author(m[0]),base(bp).decode());assert n==1;d[bp]=t.encode()
m=[]
for f in sorted(stage.glob('manifest-*.json')):m.extend(json.loads(f.read_text()))
r=json.loads((stage/'science-review.json').read_text());r=r['images'] if isinstance(r,dict) else r
assert len(m)==len(r)==10 and all(x['role']=='science-main' for x in m)
d.update(apply_reviewed_batch.apply(repo,m,r,stage,base=base))
d.update(apply_paper_batch.apply(repo,stage/'paper-figures-1593-recovery-receipt.json',base=base))
import runpy
body=runpy.run_path(str(here/'boundaries/overlay1593-paper-body.py'))
d.update(body['update'](base));assert not body['update'](base)
out.mkdir(exist_ok=True);records=[]
for p,b in d.items():
 old=read(p);assert old!=b,p
 records.append({'path':str(p),'previous_sha256':sha(old) if old is not None else None,'sha256':sha(b) if b is not None else None})
 if b is not None:
  dest=out/p;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(b)
(out/'delta-receipt.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
print(len(d),'changed',sum(v is None for v in d.values()),'archive-only')
