from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import hashlib,json
D=Path(__file__).parent;W,H=1600,1120
im=Image.new('RGB',(W,H),'#F5F7F9');d=ImageDraw.Draw(im)
reg='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';bold='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def t(x,y,s,n=44,c='#22394D',b=False):d.text((x,y),s,font=ImageFont.truetype(bold if b else reg,n,index=2),fill=c)
def box(x,y,w,h):d.rounded_rectangle((x,y,x+w,y+h),radius=24,fill='#FFFFFF',outline='#DDE6EA',width=2)
def fit(p,x,y,w,h):
 a=Image.open(p).convert('RGB');a.thumbnail((w,h),Image.Resampling.LANCZOS);im.paste(a,(x+(w-a.width)//2,y+(h-a.height)//2));return list(a.size)
t(56,40,'为什么鼻子有时会流血？',60,b=True)
t(59,124,'认识鼻腔内壁与黏膜中的小血管',42,'#516676')
box(48,202,748,712);box(812,202,740,712)
t(75,229,'鼻腔正常解剖',47,b=True);t(840,229,'真实鼻黏膜显微图',46,b=True)
a=D/'med2-030-upper-respiratory-original.png';b=D/'med2-029-nasal-mucosa-original.jpg'
sz=[fit(a,61,298,720,526),fit(b,825,298,714,526)]
t(76,846,'鼻腔内表面由黏膜覆盖',40,'#24658D',True)
t(840,845,'右上可见血管横断面',39,'#A45A37',True)
t(60,937,'鼻黏膜里有丰富血管；浅表小血管在干燥或受伤时可能破裂，出现鼻出血。',39,b=True)
t(60,993,'原因有多种。两图不是同一个人的组织，也不表示显微血管的具体鼻腔位置。',38,b=True)
t(60,1074,'正常解剖：Blausen 2014 CC BY3；真实显微：Josef Reischig CC BY-SA3；等比缩小，标尺原样保留。',28,'#586D7C')
p=D/'med2-029-nasal-vessels-main.png';im.save(p,optimize=True);q=D/'med2-029-nasal-vessels-main-390.png';im.resize((390,round(H*390/W)),Image.Resampling.LANCZOS).save(q)
Hh=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();print(p.name,Hh(p),q.name,Hh(q),sz)
m={'scope':'Normal nasal cavity anatomy and anonymous real nasal-mucosa microscopy, ordinary physiology and generic mechanism, no sensitive exact anatomical target, injury induction, treatment, diagnosis or tests.','sources':[{'author':'Blausen.com staff (2014)','license':'CC BY3','url':'https://commons.wikimedia.org/wiki/File:Blausen_0872_UpperRespiratorySystem.png','mother':a.name,'sha256':Hh(a),'native':list(Image.open(a).size),'display':sz[0]},{'author':'Josef Reischig / estate','license':'CC BY-SA3','url':'https://commons.wikimedia.org/wiki/File:Nasal_mucosa_-_human_(254_09).jpg','mother':b.name,'sha256':Hh(b),'native':list(Image.open(b).size),'display':sz[1]}],'scientific_reference':'https://med.stanford.edu/ohns/OHNS-healthcare/sinuscenter/resources/patient_guides/sinus-anatomy.html','changes':'Full originals proportionally downsampled, original microscopy scale retained; Chinese captions, composite CC BY-SA3. Not same person or exact site.' ,'native_sha256':Hh(p),'mobile_sha256':Hh(q)}
(D/'med2-029-nasal-vessels-manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
