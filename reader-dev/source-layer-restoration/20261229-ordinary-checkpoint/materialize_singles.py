"""Read only the exact approved live-before single page, add only source ordinary progress cards into isolated ready. Resumable receipts."""
import concurrent.futures,importlib.util,json,pathlib,urllib.request,urllib.parse,time,hashlib,random
root=pathlib.Path(__file__).resolve().parent
p=json.loads((root/'candidate-plan.json').read_text())
s=importlib.util.spec_from_file_location('apply_single',root/'apply_single.py');mod=importlib.util.module_from_spec(s);s.loader.exec_module(mod)
receipt_dir=root/'single-receipts';receipt_dir.mkdir(exist_ok=True)
for q in json.loads((root/'static-sample-exact-insertion-receipt.json').read_text()):
 f=receipt_dir/(q['volume']+'-'+str(q['id']).zfill(3)+'.json');f.write_text(json.dumps({'status':'pass',**q},ensure_ascii=False)+'\n')
def run(q):
 key=q['vol']+'-'+str(q['id']).zfill(3);f=receipt_dir/(key+'.json');path=q['finalBaseSinglePath'];dst=root/'ready'/path
 if f.exists():
  r=json.loads(f.read_text())
  if r['status']=='pass' and dst.exists() and mod.h(dst.read_bytes())==r['afterSHA256']:return r
  if r['status']=='hold':return r
 last=None
 for attempt in range(2):
  try:
   with urllib.request.urlopen('https://in12hacker.github.io/shiwan-ge-weishenme-1980s/'+urllib.parse.quote(path),timeout=35) as r:b=r.read()
   # never retry a content guard failure, only a transient network error.
   try:out,rec=mod.apply(b,q,p)
   except Exception as e:
    z={'status':'hold','volume':q['vol'],'id':q['id'],'path':path,'reason':str(e),'expectedBeforeBlob':q['finalBaseSingleGitBlob'],'actualBeforeBlob':mod.blob(b)}
    f.write_text(json.dumps(z,ensure_ascii=False)+'\n');return z
   dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(out)
   z={'status':'pass','volume':q['vol'],'id':q['id'],'path':path,**rec};f.write_text(json.dumps(z,ensure_ascii=False)+'\n');return z
  except Exception as e:last=str(e);time.sleep(1+random.random())
 z={'status':'network_unavailable','volume':q['vol'],'id':q['id'],'path':path,'reason':last};f.write_text(json.dumps(z,ensure_ascii=False)+'\n');return z
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
 fut={ex.submit(run,q):q for q in p['candidates']};r=[]
 for f in concurrent.futures.as_completed(fut):
  z=f.result();r.append(z)
  if len(r)%50==0:print('materialized',len(r),'pass',sum(i['status']=='pass' for i in r),'hold',sum(i['status']=='hold' for i in r),'network',sum(i['status']=='network_unavailable' for i in r),flush=True)
r.sort(key=lambda x:(x['volume'],x['id']));assert len(r)==len(p['candidates'])
f=root/'single-full-exact-insertion-receipt.json';f.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
print('FINAL',len(r),'pass',sum(i['status']=='pass' for i in r),'hold',sum(i['status']=='hold' for i in r),'network',sum(i['status']=='network_unavailable' for i in r),hashlib.sha256(f.read_bytes()).hexdigest(),flush=True)
