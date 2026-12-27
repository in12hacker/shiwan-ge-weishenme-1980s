from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,hashlib
D=Path(__file__).parent;W,H=1600,1120
im=Image.new('RGB',(W,H),'#F5F7F8');d=ImageDraw.Draw(im)
reg="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc";bold="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
def txt(x,y,s,n=43,c='#173348',b=False,a='lt'):d.text((x,y),s,font=ImageFont.truetype(bold if b else reg,n,index=2),fill=c,anchor=a)
def box(x,y,w,h,fill='#FFFFFF'):d.rounded_rectangle((x,y,x+w,y+h),radius=24,fill=fill,outline='#DDE6EA',width=2)
txt(58,34,'冷热变化为什么可能让牙齿酸痛？',58,b=True)
txt(60,114,'科学研究提出的一种牙本质液运动与神经信号机制',42,'#4B6370')
box(52,193,1496,614)
p=D/'med2-038-ohyama-xref280.jpeg';m=Image.open(p).convert('RGB');assert m.size==(1500,1132)
# Crop entire scientific upper mechanism including the neuron caption; no new arrow, no interpolation enlargement.
crop=(0,0,1500,617);part=m.crop(crop);part.thumbnail((1450,592),Image.Resampling.LANCZOS);im.paste(part,(75+(1450-part.width)//2,203+(592-part.height)//2))
cards=[(53,'牙本质小管','蓝箭：牙本质液运动','可使邻近细胞形变','#227DA4'),(554,'成牙本质细胞','细胞接收刺激','并传递信号','#527D36'),(1055,'牙髓感觉神经','神经产生信号','可能产生酸痛感','#B26028')]
for x,title,a,b,color in cards:
 box(x,825,490,174)
 txt(x+20,845,title,42,color,True);txt(x+20,902,a,37,'#314C5F',True);txt(x+20,946,b,37,'#314C5F')
txt(58,1014,'冷热变化可能影响牙本质液流动；这不是所有牙痛的原因，也不能据图判断个人。',36,ink if False else "#173348",True)
txt(58,1073,'真实科研图节选：Ohyama 等（2022）Fig. 10，CC BY 4.0；下部详细分子图例省于节选，完整原图见原刊。',27,'#526873')
q=D/'med2-038-research-mechanism-main.png';im.save(q,optimize=True)
mobi=D/'med2-038-research-mechanism-main-390.png';im.resize((390,round(H*390/W)),Image.Resampling.LANCZOS).save(mobi)
Hh=lambda x:hashlib.sha256(x.read_bytes()).hexdigest();print(q.name,Hh(q),mobi.name,Hh(mobi),part.size)
manifest={'scope':'New educational layout of actual licensed publication Figure10 upper mechanism; no diagnosis, testing, exposure/elicitation, treatment, or clinical instructions.','source':'Ohyama et al. 2022 Frontiers in Physiology DOI 10.3389/fphys.2022.891759 Fig10','source_url':'https://www.frontiersin.org/journals/physiology/articles/10.3389/fphys.2022.891759/full','license':'CC BY 4.0','original_mother':'med2-038-ohyama-xref280.jpeg','original_mother_sha256':Hh(p),'original_pdf_sha256':Hh(D/'med2-038-ohyama-original.pdf'),'original_native':[1500,1132],'crop_xyxy':list(crop),'display_size':list(part.size),'changes':'Crop original full-width upper mechanism, proportionally downsize only, omit detailed molecular legend in published educational excerpt, preserve full mother and original link; Chinese explanatory captions added without altering original graphical arrows.','scientific_limit':'Temperature change may induce dentinal-fluid movement, neighboring odontoblast activation/signaling and pulp sensory nerve activity; one research mechanism, not every pain cause, no individual inference. Arrow shows one example direction.','native_sha256':Hh(q),'mobile_sha256':Hh(mobi)}
(D/'med2-038-research-mechanism-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
