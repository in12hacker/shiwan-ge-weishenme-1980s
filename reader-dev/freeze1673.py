from pathlib import Path
import json,hashlib,sys,re,runpy
here=Path(__file__).parent;sys.path.insert(0,str(here/'reader'))
import reader1673_public,reader1673_aux,reader1573,apply_reviewed_batch,apply_paper_batch
repo=here.parent/'recovery-book-20261224';layers=[here/('release'+n) for n in ['1573','1583','1593','1603','1613','1623','1633','1643','1653','1663']];stage=here/'1673';out=here/'release1673'
sha=lambda b:hashlib.sha256(b).hexdigest()
deletes={Path(x['path']) for l in layers for x in json.loads((l/'delta-receipt.json').read_text()) if x['sha256'] is None}
def read(p):
 if p in deletes:return None
 for l in reversed(layers):
  if (l/p).is_file():return (l/p).read_bytes()
 return (repo/p).read_bytes() if (repo/p).is_file() else None
d={}
def base(p):return d[p] if p in d else read(p)
d.update(reader1673_public.update(base));assert not reader1673_public.update(base)
mod=runpy.run_path(str(here/'boundaries/overlay1673-metadata.py'),run_name='paper1673')
d.update(mod['update'](base));assert not mod['update'](base)
m=[]
for f in sorted(stage.glob('manifest-*.json')):m.extend(json.loads(f.read_text()))
r=json.loads((stage/'science-review.json').read_text())['images']
main=[x for x in m if x['role']=='science-main'];mr=[x for x in r if x['sha256'] in {y['sha256'] for y in main}]
assert len(m)==len(r)==10 and len(main)==len(mr)==7
d.update(apply_reviewed_batch.apply(repo,main,mr,stage,base=base))
d.update(apply_paper_batch.apply(repo,stage/'paper-figures-1673-recovery-receipt.json',base=base))
d.update(reader1673_aux.update(base,stage));assert not reader1673_aux.update(base,stage)
out.mkdir(exist_ok=True);records=[]
for p,b in d.items():
 old=read(p);assert old!=b,p
 records.append({'path':str(p),'previous_sha256':sha(old) if old is not None else None,'sha256':sha(b) if b is not None else None})
 if b is not None:
  dest=out/p;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(b)
(out/'delta-receipt.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
print(len(d),'changed',sum(v is None for v in d.values()),'archive-only')
