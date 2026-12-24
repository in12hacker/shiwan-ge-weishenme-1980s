from pathlib import Path
import json,hashlib,sys,re,runpy
here=Path(__file__).parent;sys.path.insert(0,str(here/'reader'))
import reader1573,apply_reviewed_batch,apply_paper_batch
repo=here.parent/'recovery-book-20261224';layers=[here/('release'+n) for n in ['1573','1583','1593','1603','1613','1623','1633','1643','1653','1663','1673','1683']];stage=here/'1703';out=here/'release1703-safe'
sha=lambda b:hashlib.sha256(b).hexdigest()
deletes={Path(x['path']) for l in layers for x in json.loads((l/'delta-receipt.json').read_text()) if x['sha256'] is None}
def read(p):
 if p in deletes:return None
 for l in reversed(layers):
  if (l/p).is_file():return (l/p).read_bytes()
 return (repo/p).read_bytes() if (repo/p).is_file() else None
d={}
def base(p):return d[p] if p in d else read(p)
sp=Path('电子版/data/search.js')
for v,ids,module in [('物理_1',[118],'apply-confirmed-body-1683-1703.py'),('物理_2',[1,2],'apply-confirmed-lower-body.py')]:
 vp=Path('电子版/data/vols')/(v+'.js');bp=Path('电子版/export/books')/(v+'.html');key=lambda n:f'电子版/export/{v}/{n:03}.html'
 mod=runpy.run_path(str(here/'boundaries'/'1703-safe'/module),run_name='paper1703_safe')
 assert set(mod['SP'][1703])==set(ids)
 paths=[vp,bp,sp,*[Path(key(n)) for n in ids]];f={str(p):base(p).decode() for p in paths}
 corr=mod['transform'](f,1703,key,str(vp),str(bp),str(sp));assert mod['transform'](corr,1703,key,str(vp),str(bp),str(sp))==corr
 for p in paths:
  if corr[str(p)].encode()!=base(p):d[p]=corr[str(p)].encode()
allowed=['物理_1/'+str(n).zfill(3) for n in [113,114,115,117,118,120]]+['物理_2/001','物理_2/002']
m=[]
for k in allowed:
 v,n=k.split('/');fn=f'manifest-physics{v[-1]}-{n}.json';m.extend(json.loads((stage/fn).read_text()))
r=json.loads((stage/'science-review.json').read_text())['images']
main=[x for x in m if x['role']=='science-main' and x['key'] in allowed];mr=[x for x in r if x['key'] in allowed and x['sha256'] in {y['sha256'] for y in main}]
assert len(m)==len(main)==len(mr)==8
pr=stage/'paper-figures-1703-recovery-receipt.json';paper=json.loads(pr.read_text())
assert len(paper)==11 and all(f"{x['volume']}/{x['id']:03}" in allowed for x in paper)
d.update(apply_reviewed_batch.apply(repo,main,mr,stage,base=base))
d.update(apply_paper_batch.apply(repo,pr,base=base))
out.mkdir(exist_ok=True);records=[]
for p,b in d.items():
 old=read(p);assert old!=b,p
 records.append({'path':str(p),'previous_sha256':sha(old) if old is not None else None,'sha256':sha(b) if b is not None else None})
 if b is not None:
  dest=out/p;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(b)
(out/'delta-receipt.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
print(len(d),'changed',sum(v is None for v in d.values()),'archive-only')
