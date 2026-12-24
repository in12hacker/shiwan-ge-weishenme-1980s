from pathlib import Path
from PIL import Image
import hashlib,json
P=Path(__file__).parent;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
R={
(1,59):('为什么头发常会脱落？',100,'正常毛囊生长周期与自然脱落','左真实人毛囊组织纵向显微图（原作者水印保留），非同根毛发连续观察，不由照片判周期阶段；右为正常毛囊生长、退行和休止及自然更新概念，不作医学判断或处置。','https://pubmed.ncbi.nlm.nih.gov/15516052/','毛囊生长周期的一般生理研究综述',[('https://pubmed.ncbi.nlm.nih.gov/25823297/','人头发毛囊周期及更新研究')],'正常头发由毛囊产生。毛囊经历生长期、退行期、休止期及旧发自然脱落等过程，之后可以再次进入生长阶段。不同毛囊的周期不完全同步，因而平时也会有部分旧发自然更新。图只讲自然生长周期，不判断个体脱发原因。','头发是从皮肤里的毛囊长出来的。毛囊生长一阵后会短缩、暂时休息，旧头发有时会自然脱落，再进入新的生长周期。不同根头发不会都在同一天更新。'),
(1,90):('鼻尖和耳朵为什么最怕冷？',145,'外露皮肤和热量交换','普通头部外露耳廓、鼻尖的散热概念，以及皮肤血流携热与自然调节的定性对比；并非实测皮温、冷感排名或特定环境安全保证，不作任何行为或干预指导。','https://openstax.org/books/anatomy-and-physiology-2e/pages/1-5-homeostasis','OpenStax：温度稳态与皮肤血流调节',[('https://pubmed.ncbi.nlm.nih.gov/36796884/','人脸皮肤温度区域差异研究摘要')],'鼻尖和外耳廓比较突出、经常外露，能够和周围空气交换热量。当外界较冷时，热量可能由温暖的皮肤散向环境；身体的血流调节也会影响局部供热。不同部位的皮温还取决于个体及环境，不能说鼻子耳朵必然比所有部位更冷。','鼻尖和耳朵常直接露在空气里。周围空气较冷时，热量可能从皮肤传出去，身体流到皮肤的血液也会改变局部的热量，于是这些部位有时更容易感觉冷。'),
(1,94):('讲话久了声音为什么会嘶哑？',153,'声带振动与持续发声后的自然变化','喉内相对的两片声带与声门较开、较合的普通解剖概念，箭示声带相对运动；右为同时间范围内两种抽象振动波形，不是真实声学记录、喉部检查或发声训练。','https://www.nidcd.nih.gov/news/multimedia/how-does-human-body-produce-voice-and-speech-text-version','NIDCD：人体正常发声的自然原理',[('https://pubmed.ncbi.nlm.nih.gov/21940145/','健康成人持续普通说话与声音变化的研究摘要')],'声音来自呼出气流与喉部声带反复振动，形成声波。日常持续发声时声带重复运动，组织及肌肉的负荷有时伴随疲劳感和振动状态改变，声音也可能暂时发生变化。个体反应不同，这不用于判断某种声音变化的具体原因。','说话时，喉咙里的两片声带不断振动，产生声音。说话很久以后，参与发声的组织有时会觉得累，振动状态可能改变，声音听起来也可能不同。'),
(1,108):('肚子饱的时候，为什么吃好东西也觉没有味道？',174,'饱腹状态与食物愉悦感','左真实同一食物外观，仅作普通概念举例，不代表个人评价；右为感觉信息和饱腹状态共同影响愉悦感的示意比较，条形无测量值，不表示味觉强度，不作饮食建议。','https://pubmed.ncbi.nlm.nih.gov/22487544/','人类食物愉悦与脑内信号整合的研究综述',[('https://pubmed.ncbi.nlm.nih.gov/9089767/','人类食物感觉特异性饱足：愉悦感与感觉强度区分')],'食物是否让人愉快不只取决于味觉和嗅觉。身体的饥饿、饱腹信号也影响大脑对食物的感受，同一食物在饱腹时可能不那么诱人。这是对食物的愉悦感可能改变，并不等于味觉本身消失或食物的成分发生改变；个体感受不完全相同。','食物还是同样的食物，但身体的状态变了。比较饿和已经吃饱的时候，大脑对同一种味道的感受有时会不一样。觉得没有之前那么香，并不表示味觉消失了。'),
(1,136):('为什么有些人脸上会长雀斑？',116,'局部表皮黑色素分布差异','左为真实匿名脸颊雀斑自然外观（597×400原生小母未放大）；右为一般表皮色素分布概念，同数示意色素细胞与局部角质细胞内较多黑色素，非诊断、斑点鉴别、美容、日晒测试或干预指导。','https://medlineplus.gov/genetics/gene/mc1r/','MedlinePlus Genetics：正常皮肤色素及遗传差异',[('https://dermnetnz.org/topics/brown-spots-and-freckles','DermNet：雀斑局部色素形成机制的一般生理部分')],'黑色素是皮肤颜色的一种来源，由色素细胞产生并传到附近表皮细胞。雀斑与局部色素较集中有关，未必意味着色素细胞数量多。遗传差异和自然日光都可能影响色素表现，图只讲正常色素分布，不用于辨别皮肤上的具体斑点。','皮肤里有一种叫黑色素的色素。它的分布不完全一样，有些人的皮肤小地方色素比较集中，就可能出现浅褐色的雀斑。遗传和自然日光也会影响色素表现。'),
(2,61):('为什么有些青少年头发会早白？',98,'新长毛发的天然色素变化','左为真实自然金色和银白发丝并存照片，仅一般发丝外观，非青少年照片或同一毛囊变化实测；右为毛球区黑色素细胞给新毛干提供色素及其差异的概念，不能用图判断任何个体早白原因，不是医学判断、干预或恢复方法。','https://medlineplus.gov/genetics/understanding/traits/haircolor/','MedlinePlus Genetics：正常发色及白发的遗传差异',[('https://pubmed.ncbi.nlm.nih.gov/15618488/','毛囊色素细胞维持与发色变化研究'),('https://pubmed.ncbi.nlm.nih.gov/18573711/','自然白发与毛球区色素研究')],'头发的色素主要由毛囊中的色素细胞在毛干形成时产生。新长出的毛干若获得较少色素，颜色可能较浅，或呈银白色。不同人的色素变化时间可能不同，遗传也参与其中；已经长出的毛干通常不会整根立即变白。图不判断个体白发原因或某种年龄是否正常。','头发长出来时，毛囊会给新毛干提供色素。有些新长出的发丝色素较少，看起来就更浅甚至发白。每个人发生这种变化的时间有差别，原来长好的发丝通常不会一下子整根变白。')
}
M={
(1,59):('asset-059-follicle.jpg','John Alan Elson','CC BY-SA 3.0','https://creativecommons.org/licenses/by-sa/3.0/','https://commons.wikimedia.org/wiki/File:Humanhairfollicle40x2.jpg','https://upload.wikimedia.org/wikipedia/commons/0/0b/Humanhairfollicle40x2.jpg','2009真实人毛囊纵向组织显微图，原作者水印完整保留，等比缩小，非周期连续观察，原件保留'),
(1,108):('../1723/asset-014-congee.jpg','Roland Tanglao','CC BY 2.0','https://creativecommons.org/licenses/by/2.0/','https://commons.wikimedia.org/wiki/File:RiceCongee.jpg','https://upload.wikimedia.org/wikipedia/commons/f/f4/RiceCongee.jpg','复用1723已核真原母，真实食物外观，等比缩小，无实测或实际个人愉悦数据，原件保留'),
(1,136):('asset-136-freckles.jpg','Rei','CC BY 2.5','https://creativecommons.org/licenses/by/2.5/','https://commons.wikimedia.org/wiki/File:FrecklesCloseup.jpg','https://upload.wikimedia.org/wikipedia/commons/8/82/FrecklesCloseup.jpg','真实脸颊自然雀斑外观，597×400 小母原比例显示、不放大、不作医学识别，原件保留'),
(2,61):('asset-061-grayhair.jpg','Kritzolina','CC BY-SA 4.0','https://creativecommons.org/licenses/by-sa/4.0/','https://commons.wikimedia.org/wiki/File:Blond_hair_going_gray_01.jpg','https://upload.wikimedia.org/wikipedia/commons/6/69/Blond_hair_going_gray_01.jpg','真实自然金色及银白发丝照片，原比例缩小，非青少年个体或连续颜色变化测量，原件保留')
}
guide=[]
for (vol,n),(title,page,t,c,u,l,e,modern,child) in R.items():
 p=P/f'medicine{vol}-{n:03}.png';m=P/f'medicine{vol}-{n:03}-390.png';media=[]
 if (vol,n) in M:
  fn,author,lic,licu,source,raw,tran=M[(vol,n)];x=P/fn
  with Image.open(x) as im:sz=im.size;im.verify()
  a=dict(path=str(Path(fn)),filename=x.name,creator=author,author=author,license=lic,license_url=licu,source=source,source_url=source,original_url=raw,transformations=tran,width=sz[0],height=sz[1],sha256=sha(x))
  if n==108:a['reuse_batch']='1723'
  media.append(a)
 r=dict(key=f'医学_{vol}/{n:03}',volume=f'医学_{vol}',id=n,title=title,author=None,page=page,metadata_status='stable-ID/title/page matched existing search and reading age metadata; archive text and author not opened or revised',scope='new ordinary physiological supplementary image only; no new original article',original_order_count=False,restored_article=(vol==1 and n==136),path=p.name,sha256=sha(p),width=1600,height=1120,role='science-main',coverage_counted=True,source=u,source_label=l,caption=c,alt=t+'；'+c,technique='真实研究或自然照片与原创普通生理概念' if media else '原创正常生理/物理概念插图，非实测',sources_additional=[dict(url=q,label=j) for q,j in e],media_attribution=media,mobile_path=m.name,mobile_sha256=sha(m),review_state='independent-review-pending')
 if (vol,n)==(1,59):r['license_scope']='整张合板遵循 CC BY-SA 3.0，真实母图署名见媒体引用。'
 if (vol,n)==(2,61):r['license_scope']='整张合板遵循 CC BY-SA 4.0，真实母图署名见媒体引用。'
 (P/f'manifest-medicine{vol}-{n:03}.json').write_text(json.dumps([r],ensure_ascii=False,indent=2)+'\n')
 guide.append(dict(volume=f'医学_{vol}',id=n,key=r['key'],title=title,child=child,guide=c,modern=modern,source=u,source_label=l,sources_additional=r['sources_additional']))
(P/'guide-suggestions-medical-natural-6.json').write_text(json.dumps(guide,ensure_ascii=False,indent=2)+'\n')
scope={'approved_stable_ids':[f'医学_{vol}/{n:03}' for vol,n in R],'no_new_article_count':True,'scope_note':'仅当前六个根明确批准的普通自然生理标题，无旧正文、历史图、诊断/治疗/操作、日晒或用声/饮食行为建议，无新稳定题；既往拒绝记录或科学解释不足的题不做。已独立检索使用正规科学源。'}
(P/'scope.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2)+'\n')
