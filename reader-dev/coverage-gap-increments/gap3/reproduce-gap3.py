from pathlib import Path
import argparse,json,hashlib,re,html
p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();base=a.base;src=a.source;out=a.out
H=lambda b:hashlib.sha256(b).hexdigest();G=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
items=json.load(open(Path(__file__).with_name('gap3-items.json')))
changes={}
def esc(x):return html.escape(x,quote=True)
def add_after_last(b,n,fig):
 ps=list(re.finditer(rb'<p data-anchors="[^"]*">[\s\S]*?</p>',b));assert len(ps)==n,(n,len(ps));at=ps[-1].end();z=b[:at]+fig+b[at:];assert z.replace(fig,b'',1)==b;return z
books={};regs=[]
for x in items:
 k=x['key'];v,n=k.split('/');f='电子版/export/'+k+'.html';book='电子版/export/books/'+v+'.html';asset='电子版/assets/supplement-figures/'+x['name']
 single_bytes=(base/f).read_bytes();x['anchor']=single_bytes.count(b'<p data-anchors=');assert x['anchor']>0; b=(src/x['file']).read_bytes();assert H(b)==x['sha'] and H((src/x['mobile']).read_bytes())==x['mobile_sha'];changes[asset]=(None,b)
 links=' · '.join('<a href="'+esc(u)+'">'+esc(t)+'</a>' for t,u in x['links'])+' · <a href="../../assets/supplement-figures/'+x['name']+'">放大原图</a>'
 fig=(f'<figure class="swhy-added-fig swhy-evidence" data-new-illustration data-mechanism-reviewed data-after-paragraph="{x["anchor"]}" data-review-addition="gap3-{v}-{n}"><div class="swhy-evidence-piece"><img src="../../assets/supplement-figures/{x["name"]}" width="{x["size"][0]}" height="{x["size"][1]}" loading="lazy" alt="{esc(x["alt"])}"><p><strong>{esc(x["lead"])}</strong> {esc(x["body"])} {links}。</p></div><figcaption>新增科普图｜{esc(x["caption"])}</figcaption></figure>').encode()
 o=(base/f).read_bytes();changes[f]=(o,add_after_last(o,x['anchor'],fig))
 if book not in books:books[book]=[(base/book).read_bytes(),(base/book).read_bytes()]
 orig,now=books[book];ss=list(re.finditer(rb'<section\b[^>]*id="a'+n.encode()+rb'"[^>]*>[\s\S]*?</section>',now));assert len(ss)==1;section=ss[0]
 books[book][1]=now[:section.start()]+add_after_last(section.group(),x['anchor'],fig)+now[section.end():]
 regs.append(b',"'+k.encode()+b'":["'+x['name'].encode()+b'"]')
 q=out/('inserted-figure-'+v+'-'+n+'.html');q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(fig)
for f,(o,n) in books.items():
 for x in items:
  if x['key'].split('/')[0] in f:
   q=out/('inserted-figure-'+x['key'].replace('/','-')+'.html');n0=q.read_bytes();assert n.count(n0)==1
 # Revert relevant figs to exact previous volume
 rev=n
 for x in items:
  if x['key'].split('/')[0] in f:rev=rev.replace((out/('inserted-figure-'+x['key'].replace('/','-')+'.html')).read_bytes(),b'',1)
 assert rev==o;changes[f]=(o,n)
js='电子版/assets/kids-answer.js';o=(base/js).read_bytes();start=o.index(b'const approvedFigures = {');end=o.index(b'};',start)
for x in items:assert ('"'+x['key']+'"').encode() not in o[start:end]
rr=b''.join(regs);nw=o[:end]+rr+o[end:];assert nw.replace(rr,b'',1)==o;changes[js]=(o,nw)
for f in ['index.html','电子版/index.html','电子版/data/manifest.js']:
 o=(base/f).read_bytes();v0=b'reader-figure-gap2-20261227-i';v1=b'reader-figure-gap3-20261227-j';assert o.count(v0)==1;n=o.replace(v0,v1,1);assert n.replace(v1,v0,1)==o;changes[f]=(o,n)
assert len(changes)==18
rows=[]
for f,(o,n) in changes.items():
 q=out/f;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(n);rows.append({'path':f,'previous_sha256':H(o) if o else None,'previous_git_blob':G(o) if o else None,'sha256':H(n),'git_blob':G(n),'size':len(n)})
(out/'delta-receipt.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
(out/'release-manifest.json').write_text(json.dumps(items,ensure_ascii=False,indent=2)+'\n')
(out/'release-scope.json').write_text(json.dumps({'scope':'Six previously uncovered ordinary science main images. Exact independently reviewed native/390 and sources; only additions and version updates, all earlier images, prose, caption, access gates, age pool, TTS and 057 alt remain unchanged.','master_base':'195dc4f3ce3d278d12bbc9ec7d410ebbadf2fa50','pages_base':'d507c5b4cd35a976353a397a8b7fa2c61ea1a75b','pending_coverage_delta':6,'actual_coverage_before':1741,'denominator':1918,'version_old':'reader-figure-gap2-20261227-i','version_new':'reader-figure-gap3-20261227-j'},ensure_ascii=False,indent=2)+'\n')
print('18 exact paths',H((out/'delta-receipt.json').read_bytes()),H((out/'release-manifest.json').read_bytes()),H((out/'release-scope.json').read_bytes()))
