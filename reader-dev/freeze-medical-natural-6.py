from pathlib import Path
import json,hashlib,sys,re,runpy
here=Path(__file__).parent;sys.path.insert(0,str(here/'reader'))
import apply_reviewed_batch,reader_medical_natural6
repo=here.parent/'recovery-book-20261224';layers=[here/('release'+n) for n in ['1573','1583','1593','1603','1613','1623','1633','1643','1653','1663','1673','1683','1703-safe','-ui-tts','1713-safe','1723-safe','1733-safe','1743-safe','1753-safe','1763-safe','1773-safe','1783-safe','1793-safe','1803-safe','1813-safe','1823-safe','-medical-natural-9']];stage=here/'medical-natural-6';out=here/'release-medical-natural-6'
sha=lambda b:hashlib.sha256(b).hexdigest()
deletes={Path(x['path']) for l in layers for x in json.loads((l/'delta-receipt.json').read_text()) if x['sha256'] is None}
def read(p):
 if p in deletes:return None
 for l in reversed(layers):
  if (l/p).is_file():return (l/p).read_bytes()
 return (repo/p).read_bytes() if (repo/p).is_file() else None
d={}
def base(p):return d[p] if p in d else read(p)
spec=reader_medical_natural6.spec;allowed=[f'{v}/{n:03}' for v,ids in spec.items() for n in ids]
m=[]
for k in allowed:
 v,n=k.split('/');m.extend(json.loads((stage/f'manifest-medicine{v[-1]}-{n}.json').read_text()))
r=json.loads((stage/'science-review.json').read_text())['images']
main=[x for x in m if x['role']=='science-main' and x['key'] in allowed];mr=[x for x in r if x['key'] in allowed and x['sha256'] in {y['sha256'] for y in main}]
assert len(main)==len(mr)==6
d.update(apply_reviewed_batch.apply(repo,main,mr,stage,base=base))
gs={x['key']:x for x in json.loads((stage/'guide-suggestions-medical-natural-6.json').read_text()) if x['key'] in allowed}
d.update(reader_medical_natural6.update(base,main,gs));assert not reader_medical_natural6.update(base,main,gs)
out.mkdir(exist_ok=True);records=[]
for p,b in d.items():
 old=read(p);assert old!=b,p
 records.append({'path':str(p),'previous_sha256':sha(old) if old is not None else None,'sha256':sha(b) if b is not None else None})
 if b is not None:
  dest=out/p;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(b)
(out/'delta-receipt.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
print(len(d),'changed',sum(v is None for v in d.values()),'archive-only')
