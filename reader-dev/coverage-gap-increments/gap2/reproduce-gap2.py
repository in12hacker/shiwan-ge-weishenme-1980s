from pathlib import Path
import argparse,json,hashlib,re,html
p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();base=a.base;src=a.source;out=a.out
H=lambda b:hashlib.sha256(b).hexdigest();G=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
items=[
{'key':'物理_1/109','file':'physics109-real-temperature-main.png','mobile':'physics109-real-temperature-main-390.png','name':'review-physics1-109-temperature-inversion-data-b59ba8cc6c30.png','sha':'b59ba8cc6c301f16452ed9252aeb8a4639c18af3c82dc0f43777ccb5bdcbe072','mobile_sha':'b8ab5e43800aa7b7b4edfe4acaf7139c058bee3449315453d69c20b13ddb750e','size':[1600,1120],'anchor':8,'alt':'真实历史近地气温剖面，2、10、60、100米温度为7.8、10.0、12.6、13.3℃，近地偏冷；白天定性示意常相反。声音趋向较冷空气层，风和噪声也影响听见程度。','lead':'原创科学数据图，非钟声实测。','caption':'夜间可能出现近地冷、上方暖的逆温；声音的传播受温度变化影响，并非每晚都会听得更清楚。','body':'NSW EPA 2014原表1的一次2010-07-19傍晚15分钟真实气温观测：距地2、10、60、100米分别7.8、10.0、12.6、13.3℃。四点连线只为读图，非连续实测；白天一栏仅定性。空气中声音在较冷空气里的速度较慢，自然声波趋向冷层；风、天气和环境噪声也影响听清程度。这不是钟声实测、天气预报或听程预测。','links':[('NSW EPA原始温度数据表1','https://www.epa.nsw.gov.au/sites/default/files/140011invstrength.pdf#page=11'),('NWS逆温科普','https://www.weather.gov/lmk/inversion'),('Siemens声音折射科学参考（仅事实）','https://medienportal.siemens-stiftung.org/en/sound-refraction-102397'),('原创图CC BY 4.0','https://creativecommons.org/licenses/by/4.0/')]},
{'key':'医学_2/030','file':'med2-030-science-composite.png','mobile':'med2-030-science-composite-390.png','name':'review-medicine2-030-nasal-mucosa-inflammation-7fd3caadfee4.png','sha':'7fd3caadfee4d41e7dc3926bfeba07b103bd77218906f3b528bc189e5d331ed0','mobile_sha':'cd9b2c5da3e84c028e24a4ed42dff306af85b7b790ec5def033c9e6dd3ec23d2','size':[1600,1120],'anchor':4,'alt':'左专业正常鼻腔解剖，右为明确非感冒病例的过敏性鼻炎炎症示意；普通感冒病毒引起免疫炎症可使鼻腔黏膜水肿、分泌物增加，空气通道变窄。','lead':'真实授权专业人体图拼版；右图仅是过敏性炎症示例，不是感冒病例。','caption':'普通感冒时，免疫炎症可使鼻黏膜水肿、分泌物增加，从而影响空气通道。','body':'两原图均为Blausen.com staff（2014）专业科学示意，完整原母保留，只等比缩小拼版和附中文，不裁、不放大。左图nasal conchae是鼻甲、nasal cavity是鼻腔、nasopharynx是鼻咽，正常结构说明空气通道；右图为过敏性鼻炎红肿例，仅帮助认识黏膜炎症的共同特征，不将过敏与感冒视为相同疾病，也非同一人前后实测或诊断。','links':[('正常解剖原图','https://commons.wikimedia.org/wiki/File:Blausen_0872_UpperRespiratorySystem.png'),('过敏性炎症示例原图','https://commons.wikimedia.org/wiki/File:Blausen_0015_AllergicRhinitis.png'),('Blausen原作者出版资料','https://doi.org/10.15347/wjm/2014.010'),('正常鼻腔生理科学参考','https://www.ncbi.nlm.nih.gov/books/NBK593205/'),('CC BY 3.0','https://creativecommons.org/licenses/by/3.0/')]},
{'key':'医学_2/038','file':'med2-038-research-mechanism-main.png','mobile':'med2-038-research-mechanism-main-390.png','name':'review-medicine2-038-dentinal-fluid-research-2b65bccc0f0d.png','sha':'2b65bccc0f0dda74e2cdb0c0950a1629e1ca268982288ada2870b083b5e35d8e','mobile_sha':'467c7a2a72ed5bfbfe1968921518f9210617d561010a8fdd5441926a687ee13f','size':[1600,1120],'anchor':9,'alt':'真实研究图上部节选：左牙本质小管内液体运动使成牙本质细胞形变；中间细胞信号，右侧牙髓感觉神经活动。冷热变化可能影响液体运动，是一种自然酸痛机制。','lead':'Ohyama 等（2022）真实科研图10上部完整机制节选。','caption':'牙本质液运动可能影响周围细胞与牙髓神经活动，是冷热刺激后酸痛的一种研究解释，而非所有牙痛的原因。','body':'当牙本质的保护层缺失、牙本质小管暴露时，冷热变化可能引起小管内液体运动，影响成牙本质细胞及牙髓感觉神经信号。原图左Dentinal tubules为牙本质小管、蓝箭表示液体运动导致膜形变，中Odontoblasts为成牙本质细胞，右Dental pulp Aδ neurons为牙髓感觉神经，箭方向只示一种情形。原研究图下部分子图例省于出版节选，完整母另存并可查原文；不示诊断或处理，不依据图判断个人症状。','links':[('原研究Fig10及完整图','https://www.frontiersin.org/journals/physiology/articles/10.3389/fphys.2022.891759/full'),('原刊DOI','https://doi.org/10.3389/fphys.2022.891759'),('CC BY 4.0','https://creativecommons.org/licenses/by/4.0/')]},
{'key':'医学_2/041','file':'med2-041-blausen-original.png','mobile':'med2-041-blausen-390.png','name':'review-medicine2-041-tooth-anatomy-natural-color-135bdf720bd4.png','sha':'135bdf720bd48f021bd1e2533a30c87df63e1bf03866ad6f5aa1f9c1b2e50c21','mobile_sha':'6b62cae9c2b63c00900f1f021d6a45a97dda29b5fcf9b0cda2acc7fb3b9b805c','size':[1500,1500],'anchor':12,'alt':'专业牙齿纵切科学示意：外层半透明牙釉质，内层淡黄牙本质，二者影响自然牙色；牙髓、牙龈、骨及牙根等结构标出。','lead':'Blausen.com staff（2014）真实专业牙结构科学图，原图未改。','caption':'牙齿天然颜色与内层牙本质及外层半透明牙釉质的光学特性有关。','body':'牙本质的天然颜色会透过半透明牙釉质，牙釉质厚度、光学特性等也影响外观。图中色彩是结构示意，不是个体牙色测量；明显变色也可能有不同原因，不能仅据图判断某个人。原英文标签：Enamel牙釉质、Dentin牙本质、Pulp牙髓、Gums牙龈、Bone牙槽骨、Root Canal根管、Nerves and blood vessels神经与血管、Crown牙冠、Root牙根。','links':[('Blausen原图与版权','https://commons.wikimedia.org/wiki/File:Blausen_0863_ToothAnatomy_02.png'),('原作者出版资料','https://doi.org/10.15347/wjm/2014.010'),('牙组织光学科学研究','https://www.sciencedirect.com/science/article/abs/pii/S0300571216300963'),('CC BY 3.0','https://creativecommons.org/licenses/by/3.0/')]}
]
changes={}
def esc(x):return html.escape(x,quote=True)
def add_after_last(b,n,fig):
 ps=list(re.finditer(rb'<p data-anchors="[^"]*">[\s\S]*?</p>',b));assert len(ps)==n,(n,len(ps));at=ps[-1].end();z=b[:at]+fig+b[at:];assert z.replace(fig,b'',1)==b;return z
books={};regs=[]
for x in items:
 k=x['key'];v,n=k.split('/');f='电子版/export/'+k+'.html';book='电子版/export/books/'+v+'.html';asset='电子版/assets/supplement-figures/'+x['name']
 b=(src/x['file']).read_bytes();assert H(b)==x['sha'] and H((src/x['mobile']).read_bytes())==x['mobile_sha'];changes[asset]=(None,b)
 links=' · '.join('<a href="'+esc(u)+'">'+esc(t)+'</a>' for t,u in x['links'])+' · <a href="../../assets/supplement-figures/'+x['name']+'">放大原图</a>'
 fig=(f'<figure class="swhy-added-fig swhy-evidence" data-new-illustration data-mechanism-reviewed data-after-paragraph="{x["anchor"]}" data-review-addition="gap2-{v}-{n}"><div class="swhy-evidence-piece"><img src="../../assets/supplement-figures/{x["name"]}" width="{x["size"][0]}" height="{x["size"][1]}" loading="lazy" alt="{esc(x["alt"])}"><p><strong>{esc(x["lead"])}</strong> {esc(x["body"])} {links}。</p></div><figcaption>新增科普图｜{esc(x["caption"])}</figcaption></figure>').encode()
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
 o=(base/f).read_bytes();v0=b'reader-figure-gap1-20261227-h';v1=b'reader-figure-gap2-20261227-i';assert o.count(v0)==1;n=o.replace(v0,v1,1);assert n.replace(v1,v0,1)==o;changes[f]=(o,n)
assert len(changes)==14
rows=[]
for f,(o,n) in changes.items():
 q=out/f;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(n);rows.append({'path':f,'previous_sha256':H(o) if o else None,'previous_git_blob':G(o) if o else None,'sha256':H(n),'git_blob':G(n),'size':len(n)})
(out/'delta-receipt.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
(out/'release-manifest.json').write_text(json.dumps(items,ensure_ascii=False,indent=2)+'\n')
(out/'release-scope.json').write_text(json.dumps({'scope':'4 previously uncovered ordinary scientific main images. Exact archived original sources and independently reviewed native/390. Only additions and version sync, no prior original article, old image/caption, access gates, age pool, TTS, or earlier 057 alt changes.','master_base':'8c960e240c7933a803094d8154a8d2785409f1f1','pages_base':'c9f59977788b8f9a483e263c61ebda54a380e251','pending_coverage_delta':4,'actual_coverage_before':1737,'denominator':1918,'version_old':'reader-figure-gap1-20261227-h','version_new':'reader-figure-gap2-20261227-i'},ensure_ascii=False,indent=2)+'\n')
print('14 exact paths',H((out/'delta-receipt.json').read_bytes()),H((out/'release-manifest.json').read_bytes()),H((out/'release-scope.json').read_bytes()))
