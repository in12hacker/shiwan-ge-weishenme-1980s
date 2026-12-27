from pathlib import Path
import argparse, hashlib, json, re
p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('out',type=Path);args=p.parse_args();base=args.base;out=args.out;out.mkdir(parents=True,exist_ok=True)
v0=b'reader-figure-r8-20261227-f';v1=b'reader-figure-r10-20261227-caption-g'
notes={
 '动物_1/004':'以图中的管状海绵为例，水从体壁的小孔进入，从较大的出水口流出。',
 '动物_2/057':'原研究图1比较荷兰所研究的果园中有无繁殖大山雀时的苹果受损情况，纵轴是被毛虫损坏的苹果所占百分比，不是毛虫密度；这些结果不能直接推广到所有果园。',
 '地学_1/074':'图中数据来自Tuck等（2021，《Scientific Reports》11卷5523号论文）的1∶50礁岛实验室模型（按模型研究报告的尺度表达），不是南海实地测量，也不能据此认为每座岛都会长高。'}
sources={'动物_1/004':'https://openstax.org/books/biology-2e/pages/28-1-phylum-porifera','动物_2/057':'https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0000202','地学_1/074':'https://www.nature.com/articles/s41598-021-85076-x'}
# Exact anchors in already approved ordinary modern image figures, no historic body or registry modifications.
# On 004 the old inaccurate nonregistered cover requires static correction; the same correction in its approved scientific
# figure caption is the existing loader's path to dynamic/print. The old cover remains unregistered.
targets={
 '动物_1/004':[('cover-color-0003.webp','figcaption',True),('review-animal1-004-asconoid-83b62188aa40.png','figcaption',False)],
 '动物_2/057':[('review-057-orchard-fig1-0197.webp','strong',False)],
 '地学_1/074':[('review-earth1-074-reef-island-data-0862.webp','strong',False)]}
def note(k,addlink):
 txt=' <span class="swhy-science-clarification">科学澄清：'+notes[k]
 if addlink:txt+=' <a href="'+sources[k]+'">科学参考</a>。'
 return (txt+'</span> ').encode()
def insert(b,k,whole_book=False):
 for anchor,kind,addlink in targets[k]:
  if whole_book and k=="动物_1/004" and anchor=="cover-color-0003.webp":
   assert anchor.encode() not in b;continue
  a=anchor.encode();found=[f for f in re.finditer(rb'<figure\b[^>]*>[\s\S]*?</figure>',b) if a in f.group()];assert len(found)==1,(k,anchor,len(found));f=found[0];g=f.group()
  if kind=='figcaption':
   cap=list(re.finditer(rb'<figcaption\b[^>]*>[\s\S]*?</figcaption>',g));assert len(cap)==1;pos=cap[0].end()-len(b'</figcaption>')
  else:
   # Find the unique image evidence piece by exact img src. Insertion is next to the old leading strong caption,
   # preserving every old quote and citation; loader captionParts reads this exact evidence-piece paragraph.
   m=re.search(rb'<img\b[^>]*src="[^"]*'+re.escape(a)+rb'"[^>]*>',g);assert m
   q=re.search(rb'<p>\s*<strong>[\s\S]*?</strong>',g[m.end():]);assert q;pos=m.end()+q.end()
  x=note(k,addlink);assert x not in g;g2=g[:pos]+x+g[pos:];assert g2.replace(x,b'',1)==g
  b=b[:f.start()]+g2+b[f.end():]
 return b
def revert(b,k,whole_book=False):
 for anchor,_,addlink in targets[k]:
  if whole_book and k=="动物_1/004" and anchor=="cover-color-0003.webp":continue
  x=note(k,addlink);assert b.count(x)==1;b=b.replace(x,b'',1)
 return b
changes={}
for k in targets:
 vol,n=k.split('/');single='电子版/export/'+k+'.html';book='电子版/export/books/'+vol+'.html'
 old=(base/single).read_bytes();new=insert(old,k);assert revert(new,k)==old;changes[single]=(old,new)
 ob=(base/book).read_bytes();sects=[m for m in re.finditer(rb'<section\b[^>]*id="a'+n.encode()+rb'"[^>]*>[\s\S]*?</section>',ob)];assert len(sects)==1,(k,len(sects));m=sects[0];nb=ob[:m.start()]+insert(m.group(),k,True)+ob[m.end():];assert revert(nb,k,True)==ob;changes[book]=(ob,nb)
for f in ['index.html','电子版/index.html','电子版/data/manifest.js']:
 o=(base/f).read_bytes();assert o.count(v0)==1;n=o.replace(v0,v1,1);assert n.replace(v1,v0,1)==o;changes[f]=(o,n)
assert len(changes)==9
# Registry and all media remain completely unchanged (not in change set).
js=(base/'电子版/assets/kids-answer.js').read_bytes()
for k,an in [('动物_1/004','review-animal1-004-asconoid-83b62188aa40.png'),('动物_2/057','review-057-orchard-fig1-0197.webp'),('地学_1/074','review-earth1-074-reef-island-data-0862.webp')]:
 found=re.search(rb'"'+k.encode()+rb'":\[[^\]]*\]',js);assert found and an.encode() in found.group()
assert b'cover-color-0003.webp' not in re.search(rb'"'+b'\xe5\x8a\xa8\xe7\x89\xa9_1/004'+rb'":\[[^\]]*\]',js).group()
H=lambda b:hashlib.sha256(b).hexdigest();G=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
rows=[]
for f,(o,n) in changes.items():
 q=out/f;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(n);rows.append({'path':f,'sha256':H(n),'git_blob':G(n),'size':len(n),'previous_sha256':H(o),'previous_git_blob':G(o)})
(out/'delta-receipt.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
(out/'release-scope.json').write_text(json.dumps({'master_base':'aadb4a316a6e005a8848afbdbee20d0d828a5756','pages_base':'f49a2ccf2425b617b4d37d5dc3b70238503b869f','version_before':v0.decode(),'version_after':v1.decode(),'scope':'Three existing ordinary figure captions only, added text, no images/registry/reading safety or age pool/tts modification; all nine files reverse-exact. In 004 the single-page static old cover and approved research figure both carry same clarification; book never contains the old cover, and approved figure carries the clarification. Old cover still unapproved. 057 and 074 source cited in unchanged original evidence paragraph.','notes':notes,'sources':sources,'targets':targets,'registry_sha256':H(js),'coverage_delta':0,'new_image_count':0},ensure_ascii=False,indent=2)+'\n')
print(len(rows),H((out/'delta-receipt.json').read_bytes()),H((out/'release-scope.json').read_bytes()))
