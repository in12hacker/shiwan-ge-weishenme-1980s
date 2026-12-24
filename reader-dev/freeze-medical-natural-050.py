from pathlib import Path
import json,hashlib,sys
here=Path(__file__).parent.resolve();sys.path.insert(0,str(here/'reader'))
import apply_reviewed_batch,reader_medical_050
repo=here.parent/'recovery-book-20261224';layers=[here/('release'+n) for n in ['1573','1583','1593','1603','1613','1623','1633','1643','1653','1663','1673','1683','1703-safe','-ui-tts','1713-safe','1723-safe','1733-safe','1743-safe','1753-safe','1763-safe','1773-safe','1783-safe','1793-safe','1803-safe','1813-safe','1823-safe','-medical-natural-9','-medical-natural-6']];stage=here/'medical-natural-050';out=here/'release-medical-natural-050'
sha=lambda b:hashlib.sha256(b).hexdigest()
def load(n,h):
 b=(stage/n).read_bytes();assert sha(b)==h,(n,sha(b));return json.loads(b)
main=load('manifest-medicine1-050.json','cda71e27b3f031eaa6316107c9e364975e716adb03fba61f58b33d061ee9a291')[0];aux=load('manifest-medicine1-050-auxiliary.json','d13321a29ffcd175531e0fa1615ec32be34f4ebb770a3aeff35c5c97e720157a')[0];gs=load('guide-suggestions-medical-natural-050.json','a2c4ec21468470d22d7f90e6bcf0bb17c6fec2fbe1f18fd90811f66a97a676c9')[0];r=load('science-review.json','d20ca9883627a20fdc959005006a893fbb32e3d8bddfb3f2b9f3f4d28c5c25a3')['images'];mr=[x for x in r if x['sha256']==main['sha256']];assert len(mr)==1
for row in (main,aux):
 row['path']=str((stage/row['path']).resolve())
 row['mobile_path']=str((stage/row['mobile_path']).resolve())
deletes={Path(x['path']) for l in layers for x in json.loads((l/'delta-receipt.json').read_text()) if x['sha256'] is None}
def read(p):
 if p in deletes:return None
 for l in reversed(layers):
  if (l/p).is_file():return (l/p).read_bytes()
 return (repo/p).read_bytes() if (repo/p).is_file() else None
d={}
def base(p):return d[p] if p in d else read(p)
d.update(apply_reviewed_batch.apply(repo,[main],mr,stage,base=base));d.update(reader_medical_050.update(base,main,aux,gs,r));assert not reader_medical_050.update(base,main,aux,gs,r)
expected={'电子版/assets/kids-answer.js':'826de7a23bbe8292dfde6f46e76876681e789916cc015c37ea23c995eb8f8770','电子版/export/books/医学_1.html':'d9d6b31dc5eb6b865efc9aef6017ddd701a1ad2db12c4a470c2f81e78fa48891','电子版/export/医学_1/050.html':'a2c9d9ef9d16f75de54612c8bd20278b42abb44a60f8dc1468668b24771d7eaf','电子版/assets/supplement-figures/review-medicine1-050-density-paper-3ecf78c1789a.webp':'9c0e3c6131dfdd5c74046f7c0a8c56266a5d063a88ff7fd51a3b149715eef0d2','电子版/assets/supplement-figures/review-medicine1-050-meissner-1c68025cc3b6.webp':'e9c2175979bcbd6abcc07672ee5f4770fe566cf92a4c3333b5f800be1f23c96a'}
assert {str(p):sha(b) for p,b in d.items()}==expected,{str(p):sha(b) for p,b in d.items()}
out.mkdir(exist_ok=True);records=[]
for p,b in d.items():
 old=read(p);assert old!=b,p
 records.append({'path':str(p),'previous_sha256':sha(old) if old is not None else None,'sha256':sha(b)})
 dest=out/p;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(b)
(out/'delta-receipt.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
print(len(records),'approved delta paths matched')
