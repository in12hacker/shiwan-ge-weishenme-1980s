from pathlib import Path
import json,hashlib,sys,re,runpy
here=Path(__file__).parent;sys.path.insert(0,str(here/'reader'))
import reader1643,reader054_aux,reader1573,apply_reviewed_batch,apply_paper_batch
repo=here.parent/'recovery-book-20261224';layers=[here/('release'+n) for n in ['1573','1583','1593','1603','1613','1623','1633']];stage=here/'1643';out=here/'release1643'
sha=lambda b:hashlib.sha256(b).hexdigest()
deletes={Path(x['path']) for l in layers for x in json.loads((l/'delta-receipt.json').read_text()) if x['sha256'] is None}
def read(p):
 if p in deletes:return None
 for l in reversed(layers):
  if (l/p).is_file():return (l/p).read_bytes()
 return (repo/p).read_bytes() if (repo/p).is_file() else None
d={}
def base(p):return d[p] if p in d else read(p)
vp=Path('电子版/data/vols/物理_1.js');bp=Path('电子版/export/books/物理_1.html')
old=base(vp);v=reader1573.decode(old);idx={a['n']:i for i,a in enumerate(v['articles'])}
q=v['articles'][idx[60]];assert q['end']==q['last']==106 and v['pageMap'][106]==idx[60];start=q['page'];q['end']=q['last']=105;v['pageMap'][106]=idx[61];d[vp]=reader1573.encode(old,v)
def fix(s):
 pre=f'印刷页 {start}—106';post=f'印刷页 {start}—105';assert s.count(pre)==1
 return s.replace(pre,post,1)
key=lambda n:f'电子版/export/物理_1/{n:03}.html'
ap=Path(key(60));d[ap]=fix(base(ap).decode()).encode()
t,k=re.subn(reader1573.section(60),lambda m:fix(m[0]),base(bp).decode());assert k==1;d[bp]=t.encode()
mod=runpy.run_path(str(here/'boundaries/apply-confirmed-body-1633-1663.py'),run_name='paper1643')
paths=[vp,bp,Path(key(61))];f={str(p):base(p).decode() for p in paths}
corr=mod['process'](f,mod['SPECS'][1643],str(vp),str(bp),key);assert mod['process'](corr,mod['SPECS'][1643],str(vp),str(bp),key)==corr
for p in paths:
 if corr[str(p)].encode()!=base(p):d[p]=corr[str(p)].encode()
m=[]
for f in sorted(stage.glob('manifest-*.json')):m.extend(json.loads(f.read_text()))
r=json.loads((stage/'science-review.json').read_text())['images']
main=[x for x in m if x['role']=='science-main'];mr=[x for x in r if x['sha256'] in {y['sha256'] for y in main}]
assert len(m)==len(r)==10 and len(main)==len(mr)==9
d.update(apply_reviewed_batch.apply(repo,main,mr,stage,base=base))
d.update(apply_paper_batch.apply(repo,stage/'paper-figures-1643-recovery-receipt.json',base=base))
d.update(reader1643.update(base));assert not reader1643.update(base)
d.update(reader054_aux.update(base,stage));assert not reader054_aux.update(base,stage)
out.mkdir(exist_ok=True);records=[]
for p,b in d.items():
 old=read(p);assert old!=b,p
 records.append({'path':str(p),'previous_sha256':sha(old) if old is not None else None,'sha256':sha(b) if b is not None else None})
 if b is not None:
  dest=out/p;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(b)
(out/'delta-receipt.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
print(len(d),'changed',sum(v is None for v in d.values()),'archive-only')
