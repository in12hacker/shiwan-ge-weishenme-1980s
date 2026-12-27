from pathlib import Path
import argparse,json,hashlib,re
p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('altbase',type=Path);p.add_argument('source',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
base=a.root;out=a.output;src=a.source
H=lambda b:hashlib.sha256(b).hexdigest();G=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
n='review-physics1-111-sound-speed-physical-properties-e4e6ad6cabb7.png';asset='电子版/assets/supplement-figures/'+n
b=(src/'physics111-real-data-main.png').read_bytes();assert H(b)=='e4e6ad6cabb78252b7bceccfd42d2239e9505d464083436082f3a2414e43b302'
fig=('''<figure class="swhy-added-fig swhy-evidence" data-new-illustration data-mechanism-reviewed data-after-paragraph="6" data-review-addition="gap1-physics1-111"><div class="swhy-evidence-piece"><img src="../../assets/supplement-figures/'''+n+'''" width="1600" height="1120" loading="lazy" alt="专业科学数据图：常压约20℃，与空气相比水密度约830倍，抗压缩能力约1.5万倍；密度增大单独使声速降低，抗压缩能力增大单独使声速升高。声音同一秒在空气约行343米、淡水约1480米。"><p><strong>基于真实公开物性资料的原创科学数据图，不是实验照片。</strong> 普通近似条件20℃及常压：水的体积弹性模量约2.19 GPa、密度约1000 kg/m³；50%相对湿度的空气密度约1.20 kg/m³，空气绝热体积弹性模量约0.142 MPa（由常压理想气体近似推导）。声速取决于体积弹性与密度之比的平方根，因此水难被压缩的效应胜过密度较大的作用。上图以空气为1倍的对数标尺比较相对量，下图才是线性传播距离。数值为教材及物性表的近似值，不是同一次实验测量。 <a href="https://engineering.purdue.edu/~wassgren/teaching/ME30900/NotesAndReading/CompressibleFlow_SpeedOfSound_Reading.pdf#page=4">Purdue物性和理论资料</a> · <a href="https://www.nist.gov/system/files/documents/2019/05/29/section-9-reference-tables-20190506.pdf#page=11">NIST空气密度表9.9</a> · <a href="https://openstax.org/books/college-physics-2e/pages/17-2-speed-of-sound-frequency-and-wavelength">声速教材科学参考</a> · <a href="https://creativecommons.org/licenses/by/4.0/">原创图 CC BY 4.0</a> · <a href="../../assets/supplement-figures/'''+n+'''">放大原图</a>。</p></div><figcaption>新增科普图｜声速由体积弹性与密度共同决定。水虽然更密，却远比空气难压缩，因此在水中声音传播通常更快。</figcaption></figure>''').encode()
changes={asset:(None,b)}
single='电子版/export/物理_1/111.html';book='电子版/export/books/物理_1.html';js='电子版/assets/kids-answer.js'
o=(base/single).read_bytes(); m=[m for m in re.finditer(rb'<figure\b[^>]*>[\s\S]*?</figure>',o) if b'/sound.webp' in m.group()];assert len(m)==1;x=m[0];new=o[:x.end()]+fig+o[x.end():];assert new.replace(fig,b'',1)==o;changes[single]=(o,new)
o=(base/book).read_bytes();ms=list(re.finditer(rb'<section\b[^>]*id="a111"[^>]*>[\s\S]*?</section>',o));assert len(ms)==1;x=ms[0];s=x.group();ps=list(re.finditer(rb'<p data-anchors="[^"]*">[\s\S]*?</p>',s));assert len(ps)==6;pos=ps[-1].end()+x.start();new=o[:pos]+fig+o[pos:];assert new.replace(fig,b'',1)==o;changes[book]=(o,new)
o=(base/js).read_bytes();start=o.index(b'const approvedFigures = {');end=o.index(b'};',start);key='"物理_1/111"'.encode();assert key not in o[start:end];reg= b','+key+b':["'+n.encode()+b'"]';new=o[:end]+reg+o[end:];assert new.replace(reg,b'',1)==o;changes[js]=(o,new)
altold='荷兰所研究果园中果损与毛虫密度的关系：有机管理为实心点和实线，综合管理为空心点和虚线；原始坐标及误差线保留。'
altnew='荷兰所研究果园中有无繁殖大山雀时被毛虫损坏的苹果所占百分比：有机管理为实心点和实线，综合管理为空心点和虚线；原始坐标及误差线保留。'
before=('alt="'+altold+'"').encode();after=('alt="'+altnew+'"').encode()
for f in ['电子版/export/动物_2/057.html','电子版/export/books/动物_2.html']:
 o=(a.altbase/f).read_bytes();assert o.count(before)==1;new=o.replace(before,after,1);assert new.replace(after,before,1)==o;changes[f]=(o,new)
v0=b'reader-figure-r10-20261227-caption-g';v1=b'reader-figure-gap1-20261227-h'
for f in ['index.html','电子版/index.html','电子版/data/manifest.js']:
 o=(base/f).read_bytes();assert o.count(v0)==1;new=o.replace(v0,v1,1);assert new.replace(v1,v0,1)==o;changes[f]=(o,new)
assert len(changes)==9
rows=[]
for f,(o,nw) in changes.items():
 q=out/f;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(nw);rows.append({'path':f,'previous_sha256':H(o) if o else None,'previous_git_blob':G(o) if o else None,'sha256':H(nw),'git_blob':G(nw),'size':len(nw)})
(out/'inserted-figure-111.html').write_bytes(fig);(out/'delta-receipt.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
(out/'release-scope.json').write_text(json.dumps({'scope':'One new ordinary previously uncovered scientific main image for 物理_1/111 (independent SCI PASS), 057 precise alt only; only nine paths. Existing sound.webp remains unchanged and unregistered. Existing single 111 old figure remains; previous book had none. No original content, any prior images or reading protection, pools or TTS changed. Version sync only.','master_base':'725ddcb4d9bdcadfbf0cff101f5b4f3dcc92511c','pages_base':'d3a24dae95a90c2e8eea1241b5832460e506ec3e','science_main_id':'物理_1/111','pending_coverage_delta':1,'coverage_before':1736,'denominator':1918,'native_sha256':'e4e6ad6cabb78252b7bceccfd42d2239e9505d464083436082f3a2414e43b302','mobile_sha256':'1f057cac52e02046c54613b50f0eb5aadd15fec88fde4db8ba26be65c35c55ce','version_old':v0.decode(),'version_new':v1.decode()},ensure_ascii=False,indent=2)+'\n')
print('9 paths',H((out/'delta-receipt.json').read_bytes()),H((out/'release-scope.json').read_bytes()))
