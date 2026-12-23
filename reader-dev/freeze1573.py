"""Compose reader projection, independent science images and full paper crops.
Only stage incremental files; retain immutable recovery checkout."""
from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).parent/'reader'))
import reader1573,apply_reviewed_batch,apply_paper_batch
here=Path(__file__).parent;repo=here.parent/'recovery-book-20261224';stage=here/'1573';out=here/'release1573'
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:(repo/p).read_bytes() if (repo/p).is_file() else None
d=reader1573.update(read)
assert not reader1573.update(lambda p:d[p] if p in d else read(p))
m=[]
for f in sorted(stage.glob('manifest-weather1-*.json')):m.extend(json.loads(f.read_text()))
r=json.loads((stage/'science-review.json').read_text());r=r['images'] if isinstance(r,dict) else r
assert len(m)==len(r)==11 and {x['sha256'] for x in m}=={x['sha256'] for x in r}
d.update(apply_reviewed_batch.apply(repo,m,r,stage,base=lambda p:d[p] if p in d else read(p)))
d.update(apply_paper_batch.apply(repo,stage/'paper-figures-1573-recovery-receipt.json',base=lambda p:d[p] if p in d else read(p)))
out.mkdir(exist_ok=True);records=[]
for p,b in d.items():
    old=read(p);assert old!=b,p
    rec={'path':str(p),'previous_sha256':sha(old) if old is not None else None,'sha256':sha(b) if b is not None else None}
    records.append(rec)
    if b is not None:
        dest=out/p;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(b)
(out/'delta-receipt.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
print(len(d),'changed',sum(v is None for v in d.values()),'archive-only')
