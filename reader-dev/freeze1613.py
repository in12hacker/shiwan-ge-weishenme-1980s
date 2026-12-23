from pathlib import Path
import json,hashlib,sys,re,runpy
here=Path(__file__).parent;sys.path.insert(0,str(here/'reader'))
import reader1613,reader1573,apply_reviewed_batch,apply_paper_batch
repo=here.parent/'recovery-book-20261224';layers=[here/('release'+n) for n in ['1573','1583','1593','1603']];stage=here/'1613';out=here/'release1613'
sha=lambda b:hashlib.sha256(b).hexdigest()
deletes={Path(x['path']) for l in layers for x in json.loads((l/'delta-receipt.json').read_text()) if x['sha256'] is None}
def read(p):
 if p in deletes:return None
 for l in reversed(layers):
  if (l/p).is_file():return (l/p).read_bytes()
 return (repo/p).read_bytes() if (repo/p).is_file() else None
d={}
def base(p):return d[p] if p in d else read(p)
vp=Path('电子版/data/vols/物理_1.js');bp=Path('电子版/export/books/物理_1.html');sp=Path('电子版/data/search.js')
key=lambda n:f'电子版/export/物理_1/{n:03}.html'
paths=[vp,bp,sp,*[Path(key(n)) for n in [30,32]]]
mod=runpy.run_path(str(here/'boundaries/apply-confirmed-body-1613.py'),run_name='paper1613')
f={str(p):base(p).decode() for p in paths}
corr=mod['transform'](f,1613,key,str(vp),str(bp),str(sp))
assert mod['transform'](corr,1613,key,str(vp),str(bp),str(sp))==corr
for p in paths:
 if corr[str(p)].encode()!=base(p):d[p]=corr[str(p)].encode()
m=[]
for f in sorted(stage.glob('manifest-*.json')):m.extend(json.loads(f.read_text()))
r=json.loads((stage/'science-review.json').read_text());r=r['images'] if isinstance(r,dict) else r
assert len(m)==len(r)==10 and all(x['role']=='science-main' for x in m)
d.update(apply_reviewed_batch.apply(repo,m,r,stage,base=base))
d.update(apply_paper_batch.apply(repo,stage/'paper-figures-1613-recovery-receipt.json',base=base))
d.update(reader1613.update(base));assert not reader1613.update(base)
out.mkdir(exist_ok=True);records=[]
for p,b in d.items():
 old=read(p);assert old!=b,p
 records.append({'path':str(p),'previous_sha256':sha(old) if old is not None else None,'sha256':sha(b) if b is not None else None})
 if b is not None:
  dest=out/p;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(b)
(out/'delta-receipt.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
print(len(d),'changed',sum(v is None for v in d.values()),'archive-only')
