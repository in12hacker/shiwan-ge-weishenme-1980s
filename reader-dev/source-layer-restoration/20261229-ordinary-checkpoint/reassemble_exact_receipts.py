from pathlib import Path
import json,hashlib,argparse
P=Path(__file__).resolve().parent;m=json.loads((P/'checkpoint-index.json').read_text());sha=lambda b:hashlib.sha256(b).hexdigest();dump=lambda x:(json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
a=[];r=[];f=m['sharedPaths'][:]
for d in m['shards']:
 b=(P/d['name']).read_bytes();assert sha(b)==d['sha256'];j=json.loads(b);a+=j['candidateRows'];r+=j['singleReceipts'];f+=j['singlePathRows']
def restore(z):
 z=sorted(z,key=lambda x:x[0]);assert [k for k,v in z]==list(range(len(z)));return [v for k,v in z]
p=m['planSkeleton'];p['candidates']=restore(a);q=m['freezeSkeleton'];q['paths']=restore(f);o={'candidate-plan.json':p,'single-full-exact-insertion-receipt.json':restore(r),'final-isolated-freeze-receipt.json':q}
arg=argparse.ArgumentParser();arg.add_argument('output');dest=Path(arg.parse_args().output);dest.mkdir(parents=True,exist_ok=True)
for k,v in o.items():
 b=dump(v);assert sha(b)==m['sourceSHA256'][k];(dest/k).write_bytes(b)
print('Exact frozen decision and receipt bytes reassembled, 1638 articles / 1667 paths; no source body or production changes.')
