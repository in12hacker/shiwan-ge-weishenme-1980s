from pathlib import Path
import argparse,hashlib,json,re,html
p=argparse.ArgumentParser();p.add_argument('master_checkout',type=Path);p.add_argument('output',type=Path);args=p.parse_args()
P=Path(__file__).resolve().parent;root=args.master_checkout;out=args.output
H=lambda b:hashlib.sha256(b).hexdigest();m=json.loads((P/'manifest-animal1-004.json').read_text())[0]
rows=json.loads((P/'release-delta-receipt.json').read_text());expected={x['path']:x for x in rows}
source=(P/m['path']).read_bytes();assert H(source)==m['sha256'];assert H((P/m['mobile_path']).read_bytes())==m['mobile_sha256']
name='review-animal1-004-asconoid-'+m['sha256'][:12]+'.png';asset='电子版/assets/supplement-figures/'+name
single='电子版/export/动物_1/004.html';book='电子版/export/books/动物_1.html';js='电子版/assets/kids-answer.js';old={f:(root/f).read_bytes() for f in (single,book,js)}
assert all(H(b)==expected[f]['previous_sha256'] for f,b in old.items());assert not (root/asset).exists()
esc=lambda t:html.escape(t,quote=True)
figure=('<figure class="swhy-added-fig swhy-evidence" data-new-illustration data-mechanism-reviewed data-after-paragraph="8" data-review-addition="round1-animal1-004">'+'<div class="swhy-evidence-piece"><img src="../../assets/supplement-figures/'+name+'" width="1068" height="1232" loading="lazy" alt="'+esc(m['alt'])+'"><p><strong>真实出版科研结构示意。</strong> Webster与Thomas（2016），mBio 图1A；原图完整保留。<a href="https://doi.org/10.1128/mBio.00135-16">原研究</a> · <a href="'+m['media_attribution'][0]['source_url']+'">图像来源</a> · <a href="'+m['media_attribution'][0]['license_url']+'">CC BY 4.0 许可</a> · <a href="'+m['sources_additional'][0]['url']+'">现代生物学参考</a>。</p></div><figcaption>新增科普图｜'+esc(m['caption'])+'</figcaption></figure>').encode()
def add(s):
 oldfig=[x for x in re.finditer(rb'<figure\b[^>]*>[\s\S]*?</figure>',s) if b'review-sponge-flow-0003.webp' in x.group()];assert len(oldfig)==1 and figure not in s
 x=oldfig[0];return s[:x.end()]+figure+s[x.end():]
b=old[book];sec=list(re.finditer(rb'<section\b[^>]*id="a004"[^>]*>[\s\S]*?</section>',b));assert len(sec)==1;x=sec[0];o0='"动物_1/004":["review-sponge-flow-0003.webp"]'.encode();o1=('"动物_1/004":["review-sponge-flow-0003.webp","'+name+'"]' ).encode();assert old[js].count(o0)==1
changes={single:add(old[single]),book:b[:x.start()]+add(x.group())+b[x.end():],js:old[js].replace(o0,o1,1),asset:source}
assert all(H(v)==expected[f]['sha256'] for f,v in changes.items())
for f,v in changes.items():q=out/f;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(v)
print('four exact signed paths reproduced; original assets unchanged')
