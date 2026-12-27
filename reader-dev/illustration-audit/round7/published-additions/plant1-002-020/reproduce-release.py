from pathlib import Path
import argparse,json,hashlib,re
p=argparse.ArgumentParser();p.add_argument("master_checkout",type=Path);p.add_argument("output",type=Path);args=p.parse_args()
P=Path(__file__).resolve().parent;root=args.master_checkout;out=args.output
H=lambda b:hashlib.sha256(b).hexdigest()
rows=json.loads((P/"delta-receipt.json").read_text());expected={x["path"]:x for x in rows}
m=json.loads((P/"manifest-plant1-002-020.json").read_text())
book="电子版/export/books/植物_1.html";js="电子版/assets/kids-answer.js";entries=["index.html","电子版/index.html","电子版/data/manifest.js"]
old={f:(root/f).read_bytes() for f in [book,js,*entries]}
booknew=old[book];jsnew=old[js];changes={}
def add(b,fig,anchor):
 prev=[x for x in re.finditer(rb"<figure\b[^>]*>[\s\S]*?</figure>",b) if anchor in x.group()];assert len(prev)==1 and fig not in b
 x=prev[0];return b[:x.end()]+fig+b[x.end():]
for j in m:
 n=j["id"];single=f"电子版/export/植物_1/{n:03}.html";old[single]=(root/single).read_bytes();name=j["path"];asset="电子版/assets/supplement-figures/"+name
 source=(P/name).read_bytes();assert H(source)==j["sha256"] and H((P/j["mobile_path"]).read_bytes())==j["mobile_sha256"];assert not (root/asset).exists()
 fig=(P/f"inserted-figure-{n:03}.html").read_bytes()
 anchor=b"review-plant1-002-turgor-wall-support-vector-open-licensed-1164.webp" if n==2 else b"review-plant1-020-woody-cambial-ring-versus-bamboo-discrete-vascular-bundles-1182.webp"
 changes[single]=add(old[single],fig,anchor)
 ss=[x for x in re.finditer(rb'<section\b[^>]*id="a%03d"[^>]*>[\s\S]*?</section>'%n,booknew)];assert len(ss)==1;x=ss[0];booknew=booknew[:x.start()]+add(x.group(),fig,anchor)+booknew[x.end():]
 reg=re.search(rb'"'+j["key"].encode()+rb'":\[[^\]]*\]',jsnew);assert reg and name.encode() not in reg.group()
 jsnew=jsnew[:reg.start()]+reg.group()[:-1]+b',"'+name.encode()+b'"]'+jsnew[reg.end():];changes[asset]=source
assert all(H(b)==expected[f]["previous_sha256"] for f,b in old.items())
changes[book]=booknew;changes[js]=jsnew
v0=b"reader-figure-r6-20261227-d";v1=b"reader-figure-r7-20261227-e"
for f in entries:
 assert old[f].count(v0)==1;changes[f]=old[f].replace(v0,v1,1)
assert len(changes)==9 and all(H(v)==expected[f]["sha256"] for f,v in changes.items())
for f,v in changes.items():
 q=out/f;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(v)
print("nine exact signed paths reproduced; all previous figures and text unchanged")
