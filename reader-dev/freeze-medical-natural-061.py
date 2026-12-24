from pathlib import Path
import json,hashlib,sys
here=Path(__file__).parent.resolve();sys.path.insert(0,str(here/'reader'))
import apply_reviewed_batch,reader_medical_061
repo=here.parent/'recovery-book-20261224';layers=[here/('release'+n) for n in ['1573','1583','1593','1603','1613','1623','1633','1643','1653','1663','1673','1683','1703-safe','-ui-tts','1713-safe','1723-safe','1733-safe','1743-safe','1753-safe','1763-safe','1773-safe','1783-safe','1793-safe','1803-safe','1813-safe','1823-safe','-medical-natural-9','-medical-natural-6','-medical-natural-050']];stage=here/'medical-natural-061';out=here/'release-medical-natural-061'
sha=lambda b:hashlib.sha256(b).hexdigest()
def load(n,h):
 b=(stage/n).read_bytes();assert sha(b)==h,(n,sha(b));return json.loads(b)
main=load('manifest-medicine1-061.json','3602c87accedc51c2133fc32999ea980c5f946648b0f75ff7e2f00f1174dbd4c')[0];gs=load('guide-suggestions-medical-natural-061.json','5a366855a7d2963536a5b23e9396f166420d290df5589c65bf2adef908f81560')[0];r=load('science-review.json','ddaaaea30caaa6489a14daf4fdf27035cae7dbc9696625692696eae9fbc29951')['images'];mr=[x for x in r if x['key']=='医学_1/061' and x['sha256']==main['sha256']];assert len(mr)==1
for k in ('path','mobile_path'): main[k]=str((stage/main[k]).resolve())
deletes={Path(x['path']) for l in layers for x in json.loads((l/'delta-receipt.json').read_text()) if x['sha256'] is None}
def read(p):
 if p in deletes:return None
 for l in reversed(layers):
  if (l/p).is_file():return (l/p).read_bytes()
 return (repo/p).read_bytes() if (repo/p).is_file() else None
d={}
def base(p):return d[p] if p in d else read(p)
d.update(apply_reviewed_batch.apply(repo,[main],mr,stage,base=base));d.update(reader_medical_061.update(base,main,gs,mr));assert not reader_medical_061.update(base,main,gs,mr)
expected={'电子版/assets/kids-answer.js':'3233fcdd2176d14db2c177eaa09ff0e1ba550d1f96193ff4f2075da736f6a7f1','电子版/export/books/医学_1.html':'489772287717b439b9aca81ed4f78edddf25fbdb82c8db41aded9f7df37f6d74','电子版/export/医学_1/061.html':'77db4517f5675b5be7e04964ba89856739fbc599786763fc6030e112993bca7f','电子版/assets/supplement-figures/review-medicine1-061-nevus-56917aa32cdf.webp':'9b096e921a25a85d9fd05eead09bb82391351133b0feba4d08364bf89dc34fbd'}
assert {str(p):sha(b) for p,b in d.items()}==expected,{str(p):sha(b) for p,b in d.items()}
out.mkdir(exist_ok=True);records=[]
for p,b in d.items():
 old=read(p);assert old!=b,p
 records.append({'path':str(p),'previous_sha256':sha(old) if old is not None else None,'sha256':sha(b)})
 dest=out/p;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(b)
(out/'delta-receipt.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
print(len(records),'approved delta paths matched')
