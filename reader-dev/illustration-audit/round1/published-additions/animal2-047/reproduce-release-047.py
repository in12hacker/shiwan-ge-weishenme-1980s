from pathlib import Path
import argparse,hashlib,json,re,html
p=argparse.ArgumentParser();p.add_argument("master_checkout",type=Path);p.add_argument("output",type=Path);args=p.parse_args()
P=Path(__file__).resolve().parent;root=args.master_checkout;out=args.output
H=lambda b:hashlib.sha256(b).hexdigest();m=json.loads((P/"manifest-animal2-047.json").read_text())[0]
rows=json.loads((P/"delta-receipt.json").read_text());expected={x["path"]:x for x in rows}
source=(P/m["path"]).read_bytes();assert H(source)==m["sha256"];assert H((P/m["mobile_path"]).read_bytes())==m["mobile_sha256"]
name="review-animal2-047-cuckoo-host-"+m["sha256"][:12]+".jpg";asset="电子版/assets/supplement-figures/"+name
single="电子版/export/动物_2/047.html";book="电子版/export/books/动物_2.html";js="电子版/assets/kids-answer.js";old={f:(root/f).read_bytes() for f in (single,book,js)}
assert all(H(b)==expected[f]["previous_sha256"] for f,b in old.items());assert not (root/asset).exists()
esc=lambda t:html.escape(t,quote=True)
figure=('<figure class="swhy-added-fig swhy-evidence" data-new-illustration data-mechanism-reviewed data-after-paragraph="1" data-review-addition="round1-animal2-047">'+'<div class="swhy-evidence-piece"><img src="../../assets/supplement-figures/'+name+'" width="3167" height="2083" loading="lazy" alt="'+esc(m["alt"])+'"><p><strong>真实野外科学摄影。</strong> Paul Balfe（2018）；Commons原件为2021年衍生单幅裁件，本次原件完整保留。<a href="'+m["media_attribution"][0]["source_url"]+'">图像来源</a> · <a href="'+m["media_attribution"][0]["license_url"]+'">CC BY 2.0 许可</a> · <a href="'+m["source"]+'">澳大利亚博物馆</a> · <a href="'+m["sources_additional"][0]["url"]+'">野外研究</a>。</p></div><figcaption>新增科普图｜'+esc(m["caption"])+'</figcaption></figure>').encode()
def add(s):
 oldfig=[x for x in re.finditer(rb"<figure\b[^>]*>[\s\S]*?</figure>",s) if b"review-047-cuckoo-nest-museum-0187.webp" in x.group()];assert len(oldfig)==1 and figure not in s
 x=oldfig[0];return s[:x.end()]+figure+s[x.end():]
b=old[book];sec=list(re.finditer(rb'<section\b[^>]*id="a047"[^>]*>[\s\S]*?</section>',b));assert len(sec)==1;x=sec[0]
o0='"动物_2/047":["review-047-cuckoo-nest-museum-0187.webp"]'.encode();o1=('"动物_2/047":["review-047-cuckoo-nest-museum-0187.webp","'+name+'"]').encode();assert old[js].count(o0)==1
changes={single:add(old[single]),book:b[:x.start()]+add(x.group())+b[x.end():],js:old[js].replace(o0,o1,1),asset:source}
assert all(H(v)==expected[f]["sha256"] for f,v in changes.items())
for f,v in changes.items():
 q=out/f;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(v)
print("four exact signed paths reproduced; original assets unchanged")
