from pathlib import Path
import json,hashlib,sys,re,runpy
here=Path(__file__).parent;sys.path.insert(0,str(here/'reader'))
import reader1663,reader1663_history,reader1573,apply_reviewed_batch,apply_paper_batch
repo=here.parent/'recovery-book-20261224';layers=[here/('release'+n) for n in ['1573','1583','1593','1603','1613','1623','1633','1643','1653']];stage=here/'1663';out=here/'release1663'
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
mod=runpy.run_path(str(here/'boundaries/apply-confirmed-body-1633-1663.py'),run_name='paper1663')
paths=[vp,bp,*[Path(key(n)) for n in [122,125]]];f={str(p):base(p).decode() for p in paths}
corr=mod['process'](f,mod['SPECS'][1663],str(vp),str(bp),key);assert mod['process'](corr,mod['SPECS'][1663],str(vp),str(bp),key)==corr
for p in paths:
 if corr[str(p)].encode()!=base(p):d[p]=corr[str(p)].encode()
old=base(sp); sr=reader1573.decode(old); vol=reader1573.decode(base(vp)); q=next(x for x in vol['articles'] if x['n']==122)
row=next(x for x in sr if x[0]=='《十万个为什么》物理_1' and x[4]==122)
assert row[3].count('这是什么缘故？')==1;row[3]=row[3].replace('这是什么缘故？','这是什么缘故呢？',1)
assert row[3].replace('\n','')==''.join(q['paras']);d[sp]=reader1573.encode(old,sr)
m=[]
for f in sorted(stage.glob('manifest-*.json')):m.extend(json.loads(f.read_text()))
r=json.loads((stage/'science-review.json').read_text())['images']
main=[x for x in m if x['role']=='science-main'];mr=[x for x in r if x['sha256'] in {y['sha256'] for y in main}]
assert len(m)==len(r)==17 and len(main)==len(mr)==14
d.update(apply_reviewed_batch.apply(repo,main,mr,stage,base=base))
d.update(apply_paper_batch.apply(repo,stage/'paper-figures-1663-recovery-receipt.json',base=base))
d.update(reader1663_history.update(base));assert not reader1663_history.update(base)
d.update(reader1663.update(base,stage));assert not reader1663.update(base,stage)
out.mkdir(exist_ok=True);records=[]
for p,b in d.items():
 old=read(p);assert old!=b,p
 records.append({'path':str(p),'previous_sha256':sha(old) if old is not None else None,'sha256':sha(b) if b is not None else None})
 if b is not None:
  dest=out/p;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(b)
(out/'delta-receipt.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
print(len(d),'changed',sum(v is None for v in d.values()),'archive-only')
