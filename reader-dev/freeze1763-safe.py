from pathlib import Path
import json,hashlib,sys,re,runpy
here=Path(__file__).parent;sys.path.insert(0,str(here/'reader'))
import reader1573,reader1573,apply_reviewed_batch,apply_paper_batch
repo=here.parent/'recovery-book-20261224';layers=[here/('release'+n) for n in ['1573','1583','1593','1603','1613','1623','1633','1643','1653','1663','1673','1683','1703-safe','-ui-tts','1713-safe','1723-safe','1733-safe','1743-safe','1753-safe']];stage=here/'1763';out=here/'release1763-safe'
sha=lambda b:hashlib.sha256(b).hexdigest()
deletes={Path(x['path']) for l in layers for x in json.loads((l/'delta-receipt.json').read_text()) if x['sha256'] is None}
def read(p):
 if p in deletes:return None
 for l in reversed(layers):
  if (l/p).is_file():return (l/p).read_bytes()
 return (repo/p).read_bytes() if (repo/p).is_file() else None
d={}
def base(p):return d[p] if p in d else read(p)
mod=runpy.run_path(str(here/'boundaries'/'overlay1763-title.py'),run_name='title1763')
assert set(mod['S'][1763])=={61}
paths=[Path(mod[x]) for x in ('volkey','bookkey','searchkey','legacy','stages')]+[Path(mod['key'](61))]
f={str(p):base(p).decode() for p in paths}
corr=mod['transform'](f,1763);assert mod['transform'](corr,1763)==corr
for p in paths:
 if corr[str(p)].encode()!=base(p):d[p]=corr[str(p)].encode()
v='物理_2';allowed=[v+'/'+str(n).zfill(3) for n in [53,54,55,56,59,60,61,62]]
m=[]
for k in allowed:
 n=k.split('/')[-1];m.extend(json.loads((stage/f'manifest-physics2-{n}.json').read_text()))
r=json.loads((stage/'science-review.json').read_text())['images']
main=[x for x in m if x['role']=='science-main' and x['key'] in allowed];mr=[x for x in r if x['key'] in allowed and x['sha256'] in {y['sha256'] for y in main}]
assert len(m)==len(main)==len(mr)==8
pr=stage/'paper-figures-1763-recovery-receipt.json';paper=json.loads(pr.read_text())
assert len(paper)==5 and all(x['volume']==v and f"{v}/{x['id']:03}" in allowed for x in paper)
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
