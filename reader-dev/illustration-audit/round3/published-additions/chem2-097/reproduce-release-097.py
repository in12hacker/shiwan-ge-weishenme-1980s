from pathlib import Path
import argparse,json,hashlib,re
p=argparse.ArgumentParser();p.add_argument("master_checkout",type=Path);p.add_argument("output",type=Path);args=p.parse_args()
P=Path(__file__).resolve().parent;root=args.master_checkout;out=args.output
H=lambda b:hashlib.sha256(b).hexdigest();m=json.loads((P/"manifest-chem2-097.json").read_text())[0]
rows=json.loads((P/"delta-receipt.json").read_text());expected={x["path"]:x for x in rows}
source=(P/m["path"]).read_bytes();assert H(source)==m["sha256"];assert H((P/m["mobile_path"]).read_bytes())==m["mobile_sha256"]
name="review-chem2-097-shiraz-ripening-"+m["sha256"][:12]+".png";asset="电子版/assets/supplement-figures/"+name
single="电子版/export/化学_2/097.html";book="电子版/export/books/化学_2.html";js="电子版/assets/kids-answer.js";entries=["index.html","电子版/index.html","电子版/data/manifest.js"];old={f:(root/f).read_bytes() for f in [single,book,js,*entries]}
assert all(H(b)==expected[f]["previous_sha256"] for f,b in old.items());assert not (root/asset).exists()
figure=(P/"inserted-figure.html").read_bytes();assert name.encode() in figure and b"round3-chem2-097" in figure
def add(s):
 prev=[x for x in re.finditer(rb"<figure\b[^>]*>[\s\S]*?</figure>",s) if b"review-chem2-097-veraison-alt-0513.webp" in x.group()];assert len(prev)==1 and figure not in s
 x=prev[0];return s[:x.end()]+figure+s[x.end():]
b=old[book];sec=list(re.finditer(rb'<section\b[^>]*id="a097"[^>]*>[\s\S]*?</section>',b));assert len(sec)==1;x=sec[0]
o0='"化学_2/097":["review-chem2-097-veraison-alt-0513.webp"]'.encode();o1=('"化学_2/097":["review-chem2-097-veraison-alt-0513.webp","'+name+'"]').encode();assert old[js].count(o0)==1
changes={single:add(old[single]),book:b[:x.start()]+add(x.group())+b[x.end():],js:old[js].replace(o0,o1,1),asset:source}
v0=b"reader-figure-r2-20261227-a";v1=b"reader-figure-r3-20261227-b"
for f in entries:
 assert old[f].count(v0)==1
 changes[f]=old[f].replace(v0,v1,1)
assert all(H(v)==expected[f]["sha256"] for f,v in changes.items())
for f,v in changes.items():
 q=out/f;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(v)
print("seven exact signed paths reproduced; previous figures and text unchanged")
