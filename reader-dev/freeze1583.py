"""Compose verified 1583 incremental candidate over precise 1573 publication."""
from pathlib import Path
import json,hashlib,sys
here=Path(__file__).parent;sys.path.insert(0,str(here/'reader'))
import reader1583,apply_reviewed_batch,apply_paper_batch
repo=here.parent/'recovery-book-20261224';prior=here/'release1573';stage=here/'1583';out=here/'release1583'
sha=lambda b:hashlib.sha256(b).hexdigest()
deletes={Path(x['path']) for x in json.loads((prior/'delta-receipt.json').read_text()) if x['sha256'] is None}
def read(p):return None if p in deletes else (prior/p).read_bytes() if (prior/p).is_file() else (repo/p).read_bytes() if (repo/p).is_file() else None
d=reader1583.update(read)
assert not reader1583.update(lambda p:d[p] if p in d else read(p))
m=[]
for f in sorted(stage.glob('manifest-*.json')):m.extend(json.loads(f.read_text()))
r=json.loads((stage/'science-review.json').read_text());r=r['images'] if isinstance(r,dict) else r
assert len(m)==len(r)==11
main=[x for x in m if x['role']=='science-main'];assert len(main)==10
mr=[y for y in r if y['sha256'] in {x['sha256'] for x in main}];assert len(mr)==10
d.update(apply_reviewed_batch.apply(repo,main,mr,stage,base=lambda p:d[p] if p in d else read(p)))
d.update(apply_paper_batch.apply(repo,stage/'paper-figures-1583-recovery-receipt.json',base=lambda p:d[p] if p in d else read(p)))
try:import reader132_aux
except ImportError:
 print('132 safe auxiliary module pending; candidate not frozen');sys.exit(2)
d.update(reader132_aux.update(lambda p:d[p] if p in d else read(p),stage))
out.mkdir(exist_ok=True);records=[]
for p,b in d.items():
 old=read(p);assert old!=b,p
 records.append({'path':str(p),'previous_sha256':sha(old) if old is not None else None,'sha256':sha(b) if b is not None else None})
 if b is not None:
  dest=out/p;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(b)
(out/'delta-receipt.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
print(len(d),'changed',sum(v is None for v in d.values()),'archive-only')
